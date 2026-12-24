import hashlib
import ipaddress
import os

from django.conf import settings
from django.db import transaction
from django.http import FileResponse

from account.decorators import login_required, check_contest_permission
from class_group.models import ClassInfo, ClassMember, ClassMemberRole, ClassExercise
from contest.models import ContestStatus, ContestRuleType
from judge.tasks import judge_task
from options.options import SysOptions
# from judge.dispatcher import JudgeDispatcher
from problem.models import Problem, ProblemRuleType
from utils.api import APIView, validate_serializer
from utils.cache import cache
from utils.captcha import Captcha
from utils.throttling import TokenBucket
from ..models import Submission, AIDiagnosis
from ..ai_service import analyze_submission, get_cost, get_model_config, MODEL_MAP, FEEDBACK_CHOICES
from ..serializers import (CreateSubmissionSerializer, SubmissionModelSerializer,
                           ShareSubmissionSerializer)
from ..serializers import SubmissionSafeModelSerializer, SubmissionListSerializer


def can_view_test_case(user, submission):
    if not user.is_authenticated:
        return False
    if user.is_admin_role():
        return True
    if submission.problem.created_by_id == user.id:
        return True
    if ClassInfo.objects.filter(created_by=user).exists():
        return True
    return ClassMember.objects.filter(user=user, role=ClassMemberRole.TEACHER).exists()


def read_case_content(test_case_id, name, limit=2 * 1024 * 1024):
    if not test_case_id or not name:
        return None
    try:
        path = os.path.join(settings.TEST_CASE_DIR, test_case_id, name)
        if not os.path.isfile(path):
            return None
        size = os.path.getsize(path)
        with open(path, "rb") as file:
            data = file.read(limit)
        return {
            "content": data.decode("utf-8", errors="replace"),
            "size": size,
            "truncated": size > limit,
            "name": name,
        }
    except Exception:
        return None


class SubmissionAPI(APIView):
    def throttling(self, request):
        # 使用 open_api 的请求暂不做限制
        auth_method = getattr(request, "auth_method", "")
        if auth_method == "api_key":
            return
        user_bucket = TokenBucket(key=str(request.user.id),
                                  redis_conn=cache, **SysOptions.throttling["user"])
        can_consume, wait = user_bucket.consume()
        if not can_consume:
            return "Please wait %d seconds" % (int(wait))

        # ip_bucket = TokenBucket(key=request.session["ip"],
        #                         redis_conn=cache, **SysOptions.throttling["ip"])
        # can_consume, wait = ip_bucket.consume()
        # if not can_consume:
        #     return "Captcha is required"

    @check_contest_permission(check_type="problems")
    def check_contest_permission(self, request):
        contest = self.contest
        if contest.status == ContestStatus.CONTEST_ENDED:
            return self.error("The contest have ended")
        if not request.user.is_contest_admin(contest):
            user_ip = ipaddress.ip_address(request.session.get("ip"))
            if contest.allowed_ip_ranges:
                if not any(user_ip in ipaddress.ip_network(cidr, strict=False) for cidr in contest.allowed_ip_ranges):
                    return self.error("Your IP is not allowed in this contest")

    @validate_serializer(CreateSubmissionSerializer)
    @login_required
    def post(self, request):
        data = request.data
        hide_id = False
        if data.get("contest_id"):
            error = self.check_contest_permission(request)
            if error:
                return error
            contest = self.contest
            if not contest.problem_details_permission(request.user):
                hide_id = True

        if data.get("captcha"):
            if not Captcha(request).check(data["captcha"]):
                return self.error("Invalid captcha")
        error = self.throttling(request)
        if error:
            return self.error(error)
        # 防恶意频繁提交：同一用户 60 秒内最多 10 次提交
        try:
            rate_key = "submit_rate:%s" % request.user.id
            submit_count = int(cache.get(rate_key) or 0)
            if submit_count >= 10:
                return self.error("提交过于频繁，请 1 分钟后再试")
            cache.set(rate_key, submit_count + 1, 60)
            # 系统保护：1 分钟内全局提交超过 200 次视为过载
            global_key = "submit_global_rate"
            global_count = int(cache.get(global_key) or 0)
            if global_count >= 200:
                return self.error("系统判题繁忙，请稍后再试")
            cache.set(global_key, global_count + 1, 60)
        except Exception:
            pass

        try:
            problem = Problem.objects.get(id=data["problem_id"], contest_id=data.get("contest_id"), visible=True)
        except Problem.DoesNotExist:
            return self.error("Problem not exist")
        if not (problem.test_case_score or []):
            return self.error("该题暂无测试数据，暂不可提交")
        if data["language"] not in problem.languages:
            return self.error(f"{data['language']} is not allowed in the problem")
        # 防重复提交：同一用户 + 同一题目 + 相同代码，30 秒内只允许一次
        try:
            code_hash = hashlib.md5((data.get("code") or "").encode("utf-8")).hexdigest()
            dup_key = "submit_dup:%s:%s:%s" % (request.user.id, problem.id, code_hash)
            if cache.get(dup_key):
                return self.error("请勿重复提交相同代码")
            cache.set(dup_key, 1, 30)
        except Exception:
            pass

        exercise_id = data.get("exercise_id")
        if exercise_id:
            exercise = ClassExercise.objects.filter(id=exercise_id).first()
            if not exercise:
                return self.error("Exercise does not exist")
            if exercise.exercise_mode == "contest":
                return self.error("This is a contest-mode exercise, please submit a zip package")
            if not exercise.exercise_problems.filter(problem_id=problem.id).exists():
                return self.error("Problem is not in this exercise")
            class_info = exercise.class_info
            is_member = class_info.members.filter(user_id=request.user.id).exists()
            is_class_teacher = (class_info.created_by_id == request.user.id or
                                class_info.members.filter(user_id=request.user.id,
                                                          role=ClassMemberRole.TEACHER).exists())
            if not is_member and not is_class_teacher:
                return self.error("You are not a member of this class")
        else:
            exercise_id = None
        submission = Submission.objects.create(user_id=request.user.id,
                                               username=request.user.username,
                                               language=data["language"],
                                               code=data["code"],
                                               problem_id=problem.id,
                                               ip=request.session["ip"],
                                               contest_id=data.get("contest_id"),
                                               exercise_id=exercise_id)
        # use this for debug
        # JudgeDispatcher(submission.id, problem.id).judge()
        judge_task.send(submission.id, problem.id)
        if hide_id:
            return self.success()
        else:
            return self.success({"submission_id": submission.id})

    @login_required
    def get(self, request):
        submission_id = request.GET.get("id")
        if not submission_id:
            return self.error("Parameter id doesn't exist")
        try:
            submission = Submission.objects.select_related("problem").get(id=submission_id)
        except Submission.DoesNotExist:
            return self.error("Submission doesn't exist")
        if not submission.check_user_permission(request.user):
            return self.error("No permission for this submission")

        if submission.problem.rule_type == ProblemRuleType.OI or request.user.is_admin_role():
            submission_data = SubmissionModelSerializer(submission).data
        else:
            submission_data = SubmissionSafeModelSerializer(submission).data
        # 是否有权限取消共享
        submission_data["can_unshare"] = submission.check_user_permission(request.user, check_share=False)
        submission_data["can_view_test_case"] = can_view_test_case(request.user, submission)
        return self.success(submission_data)

    @validate_serializer(ShareSubmissionSerializer)
    @login_required
    def put(self, request):
        """
        share submission
        """
        try:
            submission = Submission.objects.select_related("problem").get(id=request.data["id"])
        except Submission.DoesNotExist:
            return self.error("Submission doesn't exist")
        if not submission.check_user_permission(request.user, check_share=False):
            return self.error("No permission to share the submission")
        if submission.contest and submission.contest.status == ContestStatus.CONTEST_UNDERWAY:
            return self.error("Can not share submission now")
        submission.shared = request.data["shared"]
        submission.save(update_fields=["shared"])
        return self.success()


class SubmissionListAPI(APIView):
    def get(self, request):
        if not request.GET.get("limit"):
            return self.error("Limit is needed")
        if request.GET.get("contest_id"):
            return self.error("Parameter error")

        submissions = Submission.objects.filter(contest_id__isnull=True).select_related("problem__created_by")
        problem_id = request.GET.get("problem_id")
        myself = request.GET.get("myself")
        result = request.GET.get("result")
        username = request.GET.get("username")
        if problem_id:
            try:
                problem = Problem.objects.get(_id=problem_id, contest_id__isnull=True, visible=True)
            except Problem.DoesNotExist:
                return self.error("Problem doesn't exist")
            submissions = submissions.filter(problem=problem)
        if (myself and myself == "1") or not SysOptions.submission_list_show_all:
            submissions = submissions.filter(user_id=request.user.id)
        elif username:
            submissions = submissions.filter(username__icontains=username)
        if result:
            submissions = submissions.filter(result=result)
        data = self.paginate_data(request, submissions)
        data["results"] = SubmissionListSerializer(data["results"], many=True, user=request.user).data
        return self.success(data)


class ContestSubmissionListAPI(APIView):
    @check_contest_permission(check_type="submissions")
    def get(self, request):
        if not request.GET.get("limit"):
            return self.error("Limit is needed")

        contest = self.contest
        submissions = Submission.objects.filter(contest_id=contest.id).select_related("problem__created_by")
        problem_id = request.GET.get("problem_id")
        myself = request.GET.get("myself")
        result = request.GET.get("result")
        username = request.GET.get("username")
        if problem_id:
            try:
                problem = Problem.objects.get(_id=problem_id, contest_id=contest.id, visible=True)
            except Problem.DoesNotExist:
                return self.error("Problem doesn't exist")
            submissions = submissions.filter(problem=problem)

        if myself and myself == "1":
            submissions = submissions.filter(user_id=request.user.id)
        elif username:
            submissions = submissions.filter(username__icontains=username)
        if result:
            submissions = submissions.filter(result=result)

        # filter the test submissions submitted before contest start
        if contest.status != ContestStatus.CONTEST_NOT_START:
            submissions = submissions.filter(create_time__gte=contest.start_time)

        # 封榜的时候只能看到自己的提交
        if contest.rule_type == ContestRuleType.ACM:
            if not contest.real_time_rank and not request.user.is_contest_admin(contest):
                submissions = submissions.filter(user_id=request.user.id)

        data = self.paginate_data(request, submissions)
        data["results"] = SubmissionListSerializer(data["results"], many=True, user=request.user).data
        return self.success(data)


class SubmissionExistsAPI(APIView):
    def get(self, request):
        if not request.GET.get("problem_id"):
            return self.error("Parameter error, problem_id is required")
        return self.success(request.user.is_authenticated and
                            Submission.objects.filter(problem_id=request.GET["problem_id"],
                                                      user_id=request.user.id).exists())


class SubmissionCaseAPI(APIView):
    @login_required
    def get(self, request):
        submission = Submission.objects.select_related("problem").filter(
            id=request.GET.get("id")).first()
        if not submission:
            return self.error("Submission doesn't exist")
        if not can_view_test_case(request.user, submission):
            return self.error("No permission to view test cases")
        problem = submission.problem
        case_no = request.GET.get("test_case")
        try:
            index = int(case_no) - 1
            config = (problem.test_case_score or [])[index]
        except (TypeError, ValueError, IndexError):
            return self.error("Test case does not exist")
        kind = request.GET.get("kind", "input")
        if request.GET.get("download") == "1":
            if kind not in ("input", "output"):
                return self.error("Invalid kind")
            name = config.get("input_name" if kind == "input" else "output_name")
            path = os.path.join(settings.TEST_CASE_DIR, problem.test_case_id, name) if name else None
            if not path or not os.path.isfile(path):
                return self.error("Test case file does not exist")
            return FileResponse(open(path, "rb"), as_attachment=True,
                                filename=os.path.basename(name))
        return self.success({
            "input": read_case_content(problem.test_case_id, config.get("input_name")),
            "output": read_case_content(problem.test_case_id, config.get("output_name")),
        })


class SubmissionAIDiagnosisAPI(APIView):
    """提交详情页：AI 提示错误原因（可选模型、思考模式、自评反馈）。"""

    def _serialize_log(self, log):
        return {
            "id": log.id,
            "submission_id": log.submission_id,
            "content": log.content,
            "model": log.model,
            "thinking": log.thinking,
            "feedback": log.feedback,
            "cost": log.cost,
            "source": log.source,
            "create_time": log.create_time.isoformat(),
        }

    def _balance(self, user_id):
        from account.models import UserProfile
        profile, _ = UserProfile.objects.get_or_create(user_id=user_id, defaults={})
        return float(profile.ai_points or 0)

    @login_required
    def get(self, request):
        if not request.user.is_admin_role():
            return self.error("只有教师可以使用 AI 错误诊断")
        submission_id = request.GET.get("submission_id")
        if not submission_id:
            return self.error("submission_id is required")
        submission = Submission.objects.filter(id=submission_id).first()
        if not submission:
            return self.error("Submission doesn't exist")
        if not submission.check_user_permission(request.user):
            return self.error("No permission for this submission")
        log = AIDiagnosis.objects.filter(submission=submission, user=request.user).first()
        return self.success({
            "result": self._serialize_log(log) if log else None,
            "ai_points": self._balance(request.user.id),
            "ai_default_model": (request.user.userprofile.ai_default_model or "Pro"),
        })

    @login_required
    def post(self, request):
        if not request.user.is_admin_role():
            return self.error("只有教师可以使用 AI 错误诊断")
        submission_id = request.data.get("submission_id")
        submission = Submission.objects.select_related("problem").filter(id=submission_id).first()
        if not submission:
            return self.error("Submission doesn't exist")
        if not submission.check_user_permission(request.user):
            return self.error("No permission for this submission")
        model_name = request.data.get("model") or "Pro"
        if model_name not in MODEL_MAP:
            return self.error("不支持的 AI 模型")
        thinking = request.data.get("thinking", False)
        if isinstance(thinking, str):
            thinking = thinking.lower() in ("1", "true", "yes", "on")
        thinking = bool(thinking)
        feedback = str(request.data.get("feedback") or "").strip()
        if feedback not in FEEDBACK_CHOICES:
            feedback = ""
        if submission.result in (6, 7):
            return self.error("判题尚未完成，请稍后再试")
        from account.models import UserProfile
        profile, _ = UserProfile.objects.get_or_create(user_id=request.user.id, defaults={})
        cost = get_cost(model_name, thinking)
        balance = float(profile.ai_points or 0)
        # 优先使用配置者本人的 DeepSeek 密钥；仅系统配置了全局密钥时才检查余额
        api_key = (profile.ai_api_key or "").strip()
        effective_key = api_key or os.environ.get("AI_API_KEY", "").strip()
        if effective_key and balance < cost:
            return self.error("AI点不足：本次需要 %.1f AI点，当前剩余 %.1f AI点" % (cost, balance))
        result = analyze_submission(submission, model_name, thinking, feedback, api_key=api_key or None)
        charged = 0.0
        if result["source"] == "ai":
            charged = cost
            with transaction.atomic():
                profile = UserProfile.objects.select_for_update().get(pk=profile.pk)
                balance = float(profile.ai_points or 0)
                if balance < charged:
                    return self.error("AI点不足：本次需要 %.1f AI点，当前剩余 %.1f AI点" % (charged, balance))
                profile.ai_points = round(balance - charged, 4)
                profile.save(update_fields=["ai_points"])
        else:
            profile.refresh_from_db(fields=["ai_points"])
        log = AIDiagnosis.objects.create(
            submission=submission, user=request.user, model=result["model"],
            thinking=thinking, feedback=feedback, cost=charged,
            source=result["source"], content=result["content"])
        data = self._serialize_log(log)
        data["ai_points"] = round(float(profile.ai_points or 0), 4)
        data["cost_quoted"] = cost
        data["note"] = "本地规则分析不消耗 AI点" if result["source"] != "ai" else ""
        return self.success(data)
