import io
import logging
import os
import re
import uuid
import zipfile
from datetime import datetime

from django.conf import settings
from django.http import FileResponse
from django.db.models import Count, Q
from django.utils.dateparse import parse_datetime
from django.core.cache import cache

logger = logging.getLogger(__name__)


def invalidate_article_cache():
    try:
        cache.delete_pattern("article_list:*")
    except Exception:  # noqa: BLE001
        pass


def invalidate_category_cache():
    try:
        cache.delete_pattern("article_categories:*")
    except Exception:  # noqa: BLE001
        pass
from django.utils.timezone import now

from account.decorators import login_required, admin_role_required
from account.notifications import notify_article_public_request
from account.models import User
from judge.tasks import judge_task
from contest.models import Contest
from problem.models import Problem
from submission.models import Submission
from utils.api import APIView, validate_serializer
from utils.constants import ContestRuleType
from utils.shortcuts import rand_str

from ..models import (ClassInfo,
                           ClassMember,
                           ClassExercise,
                           ClassExerciseProblem,
                           ClassMemberRole,
                           ExerciseStatus,
                           ClassInvitation,
                           ClassInvitationStatus,
                           ClassPaper,
                           ClassPaperQuestion,
                           ClassPaperSubmission,
                           PaperQuestionType,
                           ClassExercisePaper,
                           PaperCategory,
                           ClassPackageSubmission,
                           PublicExercise,
                           PublicExerciseProblem,
                           PublicExerciseSection,
                           BrainGameQuestion,
                           BrainGameScore,
                           Article,
                           ArticleImage,
                           Exam,
                           ArticleLike,
                           ArticleFavorite,
                           ArticleComment,
                           ArticleCategory,
                           ClassExerciseMessage)
from ..serializers import (ClassListSerializer,
                             ClassDetailSerializer,
                             ClassMemberSerializer,
                             ExerciseListSerializer,
                             ExerciseDetailSerializer,
                             ProblemSelectorSerializer,
                             ClassInvitationSerializer,
                             InvitationActionSerializer,
                             PaperListSerializer,
                             PaperQuestionSerializer,
                             PaperStudentQuestionSerializer,
                             PaperSubmissionSerializer,
                             CreatePaperSerializer,
                             EditPaperSerializer,
                             SavePaperQuestionSerializer,
                             EditPaperQuestionSerializer,
                             SubmitPaperSerializer,
                             AddExercisePaperSerializer,
                             BatchAddExerciseProblemSerializer,
                             SetExerciseBundleSerializer,
                             SubmitPackageSerializer,
                             PaperCategorySerializer,
                             CreateClassSerializer,
                             EditClassSerializer,
                             JoinClassSerializer,
                             AddClassMemberSerializer,
                             EditClassMemberSerializer,
                             RemoveClassMemberSerializer,
                             MemberSolutionPermissionSerializer,
                             CreateExerciseSerializer,
                             EditExerciseSerializer,
                             AddExerciseProblemSerializer,
                             UpdateExerciseProblemsSerializer,
                             RemoveExerciseProblemSerializer,
                             ArticleListSerializer,
                             ArticleSerializer,
                             ExamListSerializer,
                             ExamSerializer)
from ..article_utils import normalize_article_tags
from ..article_images import (
    archive_article_image_paths,
    cleanup_removed_article_images,
    cleanup_unused_image,
    link_uploaded_images_to_article,
    resolve_uploaded_image_path,
)


def to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_dt(value):
    """validate_serializer 把 request.data 换成序列化后的字符串，时间需要重新解析。"""
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    return parse_datetime(value)


def get_class(class_id):
    class_id = to_int(class_id)
    if not class_id:
        return None
    try:
        return ClassInfo.objects.select_related("created_by").get(id=class_id)
    except ClassInfo.DoesNotExist:
        return None


def get_exercise(exercise_id):
    exercise_id = to_int(exercise_id)
    if not exercise_id:
        return None
    return ClassExercise.objects.select_related("class_info", "created_by").filter(
        id=exercise_id).first()


def get_member(user, class_info):
    if not user.is_authenticated:
        return None
    return ClassMember.objects.filter(class_info=class_info, user=user).first()


def is_teacher(user, class_info):
    return class_info.is_teacher(user)


def serialize_class(class_info, user, detail=False):
    serializer_class = ClassDetailSerializer if detail else ClassListSerializer
    return serializer_class(class_info, context={"user": user}).data


class MyClassListAPI(APIView):
    @login_required
    def get(self, request):
        user = request.user
        classes = ClassInfo.objects.select_related("created_by").filter(
            Q(created_by=user) | Q(members__user=user)).distinct()
        keyword = request.GET.get("keyword")
        if keyword:
            classes = classes.filter(name__icontains=keyword)
        data = [serialize_class(item, user) for item in classes]
        data.sort(key=lambda item: (item["my_role"] != ClassMemberRole.TEACHER, item["name"]))
        return self.success(data)


class PublicClassListAPI(APIView):
    @login_required
    def get(self, request):
        user = request.user
        classes = ClassInfo.objects.select_related("created_by").filter(visible=True)
        keyword = request.GET.get("keyword")
        if keyword:
            classes = classes.filter(name__icontains=keyword)
        try:
            limit = min(max(int(request.GET.get("limit", "10")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 10, 0
        page = classes[offset:offset + limit]
        return self.success({
            "results": ClassListSerializer(page, many=True, context={"user": user}).data,
            "total": classes.count()})


class ClassAPI(APIView):
    @admin_role_required
    @validate_serializer(CreateClassSerializer)
    def post(self, request):
        data = request.data
        class_info = ClassInfo.objects.create(
            name=data["name"],
            description=data.get("description") or "",
            join_password=(data.get("join_password") or None),
            visible=data.get("visible", True),
            created_by=request.user)
        ClassMember.objects.create(class_info=class_info, user=request.user,
                                   role=ClassMemberRole.TEACHER)
        return self.success(serialize_class(class_info, request.user, detail=True))

    @login_required
    def get(self, request):
        class_id = request.GET.get("id")
        class_info = get_class(class_id)
        if not class_info:
            return self.error("Class does not exist")
        member = get_member(request.user, class_info)
        if member or class_info.is_teacher(request.user):
            data = serialize_class(class_info, request.user, detail=True)
            data["can_manage"] = class_info.is_teacher(request.user)
            data["is_member"] = True
            if not data["can_manage"]:
                data.pop("join_password", None)
            return self.success(data)
        if not class_info.visible:
            return self.error("Class does not exist")
        data = serialize_class(class_info, request.user)
        data["can_manage"] = False
        data["is_member"] = False
        return self.success(data)

    @login_required
    @validate_serializer(EditClassSerializer)
    def put(self, request):
        data = request.data
        class_info = get_class(data["id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        class_info.name = data["name"]
        class_info.description = data.get("description") or ""
        class_info.join_password = (data.get("join_password") or None)
        class_info.visible = data.get("visible", True)
        class_info.save()
        return self.success(serialize_class(class_info, request.user, detail=True))

    @login_required
    def delete(self, request):
        class_id = request.GET.get("id")
        class_info = get_class(class_id)
        if not class_info:
            return self.error("Class does not exist")
        if class_info.created_by_id != request.user.id and not request.user.is_super_admin():
            return self.error("Only the creator or super admin can delete this class")
        class_info.delete()
        return self.success()


class ClassJoinAPI(APIView):
    @login_required
    @validate_serializer(JoinClassSerializer)
    def post(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if get_member(request.user, class_info):
            return self.error("You are already a member of this class")
        if class_info.join_password and class_info.join_password != data.get("password", ""):
            return self.error("Wrong password")
        ClassMember.objects.create(class_info=class_info, user=request.user,
                                   role=ClassMemberRole.STUDENT)
        return self.success(serialize_class(class_info, request.user, detail=True))


class ClassLeaveAPI(APIView):
    @login_required
    def delete(self, request):
        class_id = request.GET.get("class_id")
        class_info = get_class(class_id)
        if not class_info:
            return self.error("Class does not exist")
        member = get_member(request.user, class_info)
        if not member:
            return self.error("You are not a member of this class")
        if member.is_teacher:
            return self.error("Teacher cannot leave the class")
        member.delete()
        return self.success()


class ClassMemberListAPI(APIView):
    @login_required
    def get(self, request):
        class_info = get_class(request.GET.get("class_id"))
        if not class_info:
            return self.error("Class does not exist")
        if not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        members = class_info.members.select_related("user", "user__userprofile").all()
        return self.success(ClassMemberSerializer(members, many=True).data)


class ClassMemberAddAPI(APIView):
    """邀请学生：只发送邀请，学生同意后才会成为班级成员。"""
    @login_required
    @validate_serializer(AddClassMemberSerializer)
    def post(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        invited, failed = [], []
        for username in data["usernames"]:
            username = username.strip()
            if not username:
                continue
            user = User.objects.filter(username=username).first()
            if not user:
                failed.append({"username": username, "reason": "User does not exist"})
                continue
            if ClassMember.objects.filter(class_info=class_info, user=user).exists():
                failed.append({"username": username, "reason": "Already a member"})
                continue
            invitation = ClassInvitation.objects.filter(class_info=class_info, user=user).first()
            if invitation:
                if invitation.status == ClassInvitationStatus.PENDING:
                    failed.append({"username": username, "reason": "Already invited"})
                    continue
                invitation.status = ClassInvitationStatus.PENDING
                invitation.invited_by = request.user
                invitation.save()
            else:
                ClassInvitation.objects.create(class_info=class_info, user=user,
                                               invited_by=request.user)
            invited.append(username)
        return self.success({"invited": invited, "failed": failed})


class ClassInvitationListAPI(APIView):
    """不带 class_id 返回我收到的待处理邀请；带 class_id（教师）返回该班已发出且待同意的邀请。"""
    @login_required
    def get(self, request):
        class_id = request.GET.get("class_id")
        if class_id:
            class_info = get_class(class_id)
            if not class_info:
                return self.error("Class does not exist")
            if not is_teacher(request.user, class_info):
                return self.error("You are not a teacher of this class")
            invitations = class_info.invitations.filter(
                status=ClassInvitationStatus.PENDING).select_related(
                "user", "user__userprofile", "invited_by", "class_info")
        else:
            invitations = ClassInvitation.objects.filter(
                user=request.user, status=ClassInvitationStatus.PENDING).select_related(
                "user", "user__userprofile", "invited_by", "class_info")
        return self.success(ClassInvitationSerializer(invitations, many=True).data)


class ClassInvitationAcceptAPI(APIView):
    @login_required
    @validate_serializer(InvitationActionSerializer)
    def post(self, request):
        invitation = ClassInvitation.objects.select_related("class_info").filter(
            id=request.data["id"], user=request.user,
            status=ClassInvitationStatus.PENDING).first()
        if not invitation:
            return self.error("Invitation does not exist or has been handled")
        class_info = invitation.class_info
        if not ClassMember.objects.filter(class_info=class_info, user=request.user).exists():
            ClassMember.objects.create(class_info=class_info, user=request.user,
                                       role=ClassMemberRole.STUDENT)
        invitation.status = ClassInvitationStatus.ACCEPTED
        invitation.save()
        return self.success({"class_id": class_info.id, "class_name": class_info.name})


class ClassInvitationRejectAPI(APIView):
    @login_required
    @validate_serializer(InvitationActionSerializer)
    def post(self, request):
        invitation = ClassInvitation.objects.filter(
            id=request.data["id"], user=request.user,
            status=ClassInvitationStatus.PENDING).first()
        if not invitation:
            return self.error("Invitation does not exist or has been handled")
        invitation.status = ClassInvitationStatus.REJECTED
        invitation.save()
        return self.success()


class ClassInvitationCancelAPI(APIView):
    """教师撤销尚未处理的邀请。"""
    @login_required
    def delete(self, request):
        invitation = ClassInvitation.objects.select_related("class_info").filter(
            id=request.GET.get("id")).first()
        if not invitation:
            return self.error("Invitation does not exist")
        if not is_teacher(request.user, invitation.class_info):
            return self.error("You are not a teacher of this class")
        invitation.delete()
        return self.success()


class ClassMemberEditAPI(APIView):
    @login_required
    @validate_serializer(EditClassMemberSerializer)
    def put(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        if class_info.created_by_id == data["user_id"]:
            return self.error("Cannot change the role of the class creator")
        member = class_info.members.filter(user_id=data["user_id"]).first()
        if not member:
            return self.error("This user is not a member of the class")
        member.role = data["role"]
        member.save()
        return self.success(ClassMemberSerializer(member).data)


class ClassMemberRemoveAPI(APIView):
    @login_required
    @validate_serializer(RemoveClassMemberSerializer)
    def delete(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        if class_info.created_by_id == data["user_id"]:
            return self.error("Cannot remove the class creator")
        member = class_info.members.filter(user_id=data["user_id"]).first()
        if not member:
            return self.error("This user is not a member of the class")
        member.delete()
        return self.success()


class ClassMemberSolutionPermissionAPI(APIView):
    @login_required
    @validate_serializer(MemberSolutionPermissionSerializer)
    def post(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        member = class_info.members.filter(user_id=data["user_id"]).first()
        if not member:
            return self.error("This user is not a member of the class")
        try:
            profile = member.user.userprofile
        except Exception:
            return self.error("User profile does not exist")
        profile.can_publish_solution = data["allowed"]
        profile.save()
        return self.success({"user_id": member.user_id,
                             "can_publish_solution": profile.can_publish_solution})


class ClassExerciseListAPI(APIView):
    @login_required
    def get(self, request):
        class_info = get_class(request.GET.get("class_id"))
        if not class_info:
            return self.error("Class does not exist")
        member = get_member(request.user, class_info)
        teacher = is_teacher(request.user, class_info)
        if not member and not teacher:
            return self.error("You are not a member of this class")
        exercises = class_info.exercises.select_related("created_by").annotate(
            problem_count=Count("exercise_problems"))
        if not teacher:
            exercises = exercises.filter(visible=True)
        keyword = request.GET.get("keyword")
        if keyword:
            exercises = exercises.filter(title__icontains=keyword)
        return self.success(ExerciseListSerializer(exercises, many=True).data)


class ClassExerciseAPI(APIView):
    @login_required
    @validate_serializer(CreateExerciseSerializer)
    def post(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        exercise = ClassExercise.objects.create(
            class_info=class_info,
            title=data["title"],
            description=data.get("description") or "",
            rule_type=data.get("rule_type", ContestRuleType.ACM),
            exercise_mode=data.get("exercise_mode", "normal"),
            start_time=parse_dt(data["start_time"]),
            end_time=parse_dt(data.get("end_time")),
            visible=data.get("visible", False),
            real_time_rank=data.get("real_time_rank", True),
            created_by=request.user)
        return self.success(ExerciseDetailSerializer(exercise).data)

    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher:
            if not get_member(request.user, class_info):
                return self.error("You are not a member of this class")
            if not exercise.visible:
                return self.error("Exercise does not exist")
        data = ExerciseDetailSerializer(exercise).data
        data["class_name"] = class_info.name
        data["class_id"] = class_info.id
        data["can_manage"] = teacher
        data["now"] = now().isoformat()

        links = list(exercise.exercise_problems.select_related("problem"))
        problem_ids = [link.problem_id for link in links]
        latest = {}
        if problem_ids:
            rows = Submission.objects.filter(user_id=request.user.id, problem_id__in=problem_ids,
                                             exercise_id=exercise.id) \
                .order_by("create_time").values("problem_id", "result")
            for row in rows:
                latest[row["problem_id"]] = row["result"]
        data["problems"] = []
        for link in links:
            problem = link.problem
            data["problems"].append({
                "id": problem.id,
                "_id": problem._id,
                "title": problem.title,
                "difficulty": problem.difficulty,
                "score": link.score,
                "order_index": link.order_index,
                "accepted_number": problem.accepted_number,
                "submission_number": problem.submission_number,
                "my_result": latest.get(problem.id),
                "bundle_mode": link.bundle_mode,
                "bundles": link.bundles or [],
                "test_case_count": len(problem.test_case_score or []),
                "time_limit": problem.time_limit,
                "memory_limit": problem.memory_limit,
            })

        paper_links = list(exercise.exercise_papers.select_related("paper", "paper__category"))
        paper_ids = [link.paper_id for link in paper_links]
        best_papers = {}
        if paper_ids:
            for row in ClassPaperSubmission.objects.filter(
                    paper_id__in=paper_ids, user=request.user).values("paper_id", "score"):
                best_papers[row["paper_id"]] = max(best_papers.get(row["paper_id"], 0), row["score"])
        data["papers"] = []
        for link in paper_links:
            paper = link.paper
            data["papers"].append({
                "id": paper.id,
                "title": paper.title,
                "category_name": paper.category.name if paper.category else "",
                "question_count": paper.questions.count(),
                "total_score": sum(item.score for item in paper.questions.all()),
                "my_best": best_papers.get(paper.id),
            })
        return self.success(data)

    @login_required
    @validate_serializer(EditExerciseSerializer)
    def put(self, request):
        data = request.data
        exercise = ClassExercise.objects.select_related("class_info").filter(id=data["id"]).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        exercise.title = data["title"]
        exercise.description = data.get("description") or ""
        exercise.rule_type = data.get("rule_type", exercise.rule_type)
        exercise.exercise_mode = data.get("exercise_mode", exercise.exercise_mode)
        exercise.start_time = parse_dt(data["start_time"])
        exercise.end_time = parse_dt(data.get("end_time"))
        exercise.visible = data.get("visible", exercise.visible)
        exercise.real_time_rank = data.get("real_time_rank", exercise.real_time_rank)
        exercise.save()
        return self.success(ExerciseDetailSerializer(exercise).data)

    @login_required
    def delete(self, request):
        exercise = get_exercise(request.GET.get("id"))
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        exercise.delete()
        return self.success()


class ClassExerciseProblemAPI(APIView):
    def get_exercise(self, request, exercise_id):
        exercise = ClassExercise.objects.select_related("class_info").filter(id=exercise_id).first()
        if not exercise:
            return None, self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return None, self.error("You are not a teacher of this class")
        return exercise, None

    @login_required
    @validate_serializer(AddExerciseProblemSerializer)
    def post(self, request):
        data = request.data
        exercise, error = self.get_exercise(request, data["exercise_id"])
        if error:
            return error
        problem = Problem.objects.filter(id=data["problem_id"], visible=True).first()
        if not problem:
            return self.error("Problem does not exist or is not public")
        if ClassExerciseProblem.objects.filter(exercise=exercise, problem=problem).exists():
            return self.error("This problem is already in the exercise")
        max_order = exercise.exercise_problems.count()
        link = ClassExerciseProblem.objects.create(
            exercise=exercise, problem=problem,
            order_index=max_order, score=data.get("score", 100))
        return self.success({"problem_id": problem.id, "order_index": link.order_index,
                             "score": link.score})

    @login_required
    @validate_serializer(UpdateExerciseProblemsSerializer)
    def put(self, request):
        data = request.data
        exercise, error = self.get_exercise(request, data["exercise_id"])
        if error:
            return error
        existing = {link.problem_id: link for link in exercise.exercise_problems.all()}
        for index, item in enumerate(data["problems"]):
            try:
                problem_id = int(item.get("problem_id"))
            except (TypeError, ValueError):
                continue
            link = existing.get(problem_id)
            if not link:
                continue
            link.order_index = index
            score = item.get("score")
            if score is not None:
                try:
                    link.score = max(0, min(1000, int(score)))
                except (TypeError, ValueError):
                    pass
            link.save()
        return self.success()

    @login_required
    @validate_serializer(RemoveExerciseProblemSerializer)
    def delete(self, request):
        data = request.data
        exercise, error = self.get_exercise(request, data["exercise_id"])
        if error:
            return error
        link = exercise.exercise_problems.filter(problem_id=data["problem_id"]).first()
        if not link:
            return self.error("This problem is not in the exercise")
        link.delete()
        return self.success()


class ProblemSelectorAPI(APIView):
    @login_required
    def get(self, request):
        problems = Problem.objects.filter(visible=True, contest_id__isnull=True)
        keyword = (request.GET.get("keyword") or "").strip()
        if keyword:
            # 模糊搜索：按空白分词，每个词都需匹配题号或标题（忽略首尾/多余空格）
            for word in keyword.split():
                problems = problems.filter(Q(title__icontains=word) | Q(_id__icontains=word))
        return self.success(self.paginate_data(request, problems, ProblemSelectorSerializer))


class ClassExerciseProblemBundleAPI(APIView):
    @login_required
    @validate_serializer(SetExerciseBundleSerializer)
    def put(self, request):
        data = request.data
        exercise = get_exercise(data["exercise_id"])
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        link = exercise.exercise_problems.filter(problem_id=data["problem_id"]).first()
        if not link:
            return self.error("Problem is not in the exercise")
        link.bundle_mode = data.get("bundle_mode", False)
        link.bundles = data.get("bundles") or []
        link.save()
        return self.success({
            "problem_id": link.problem_id,
            "bundle_mode": link.bundle_mode,
            "bundles": link.bundles,
        })


class ClassExerciseProblemBatchAPI(APIView):
    @login_required
    @validate_serializer(BatchAddExerciseProblemSerializer)
    def post(self, request):
        data = request.data
        exercise = get_exercise(data["exercise_id"])
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        tokens = [item for item in re.split(r"[,，\s]+", data["ids"].strip()) if item]
        added, failed = [], []
        for token in tokens:
            problem = Problem.objects.filter(visible=True).filter(
                Q(_id=token) | Q(id=to_int(token) or 0)).first()
            if not problem:
                failed.append({"id": token, "reason": "Problem does not exist or is not public"})
                continue
            if exercise.exercise_problems.filter(problem=problem).exists():
                failed.append({"id": token, "reason": "Already added"})
                continue
            ClassExerciseProblem.objects.create(
                exercise=exercise, problem=problem,
                order_index=exercise.exercise_problems.count(), score=100)
            added.append(problem._id)
        return self.success({"added": added, "failed": failed})


class ClassExercisePaperAPI(APIView):
    @login_required
    @validate_serializer(AddExercisePaperSerializer)
    def post(self, request):
        data = request.data
        exercise = get_exercise(data["exercise_id"])
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        paper = ClassPaper.objects.filter(id=data["paper_id"], class_info__isnull=True).first()
        if not paper:
            return self.error("Paper does not exist")
        if exercise.exercise_papers.filter(paper=paper).exists():
            return self.error("This paper is already in the exercise")
        ClassExercisePaper.objects.create(exercise=exercise, paper=paper,
                                          order_index=exercise.exercise_papers.count())
        return self.success()

    @login_required
    def delete(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("You are not a teacher of this class")
        link = exercise.exercise_papers.filter(
            paper_id=to_int(request.GET.get("paper_id"))).first()
        if not link:
            return self.error("Paper is not in the exercise")
        link.delete()
        return self.success()


class PaperCategoryListAPI(APIView):
    @login_required
    def get(self, request):
        categories = PaperCategory.objects.all()
        return self.success(PaperCategorySerializer(categories, many=True).data)


class PaperSelectorAPI(APIView):
    @login_required
    def get(self, request):
        papers = ClassPaper.objects.filter(class_info__isnull=True).select_related("category")
        keyword = request.GET.get("keyword")
        if keyword:
            papers = papers.filter(title__icontains=keyword)
        category_id = request.GET.get("category_id")
        if category_id:
            papers = papers.filter(category_id=category_id)
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        results = []
        for paper in papers[offset:offset + limit]:
            results.append({
                "id": paper.id,
                "title": paper.title,
                "category_name": paper.category.name if paper.category else "",
                "question_count": paper.questions.count(),
                "total_score": sum(item.score for item in paper.questions.all()),
            })
        return self.success({"results": results, "total": papers.count()})


def read_test_case_file(test_case_id, name, limit=8192):
    if not test_case_id or not name:
        return None
    try:
        path = os.path.join(settings.TEST_CASE_DIR, test_case_id, name)
        if not os.path.isfile(path):
            return None
        if os.path.getsize(path) > limit:
            return "(文件过大，未显示)"
        with open(path, "r", encoding="utf-8", errors="replace") as file:
            return file.read()
    except Exception:
        return None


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


def exercise_submission_queryset(exercise):
    # 只统计在该题单内提交的记录；全局题库的提交不计入题单
    return Submission.objects.filter(exercise_id=exercise.id).select_related("problem")


def member_real_names(class_info):
    names = {}
    for member in class_info.members.select_related("user__userprofile"):
        try:
            names[member.user_id] = member.user.userprofile.real_name or ""
        except Exception:
            names[member.user_id] = ""
    return names


def submission_score_for_link(submission, link):
    """题单题目分数：开启对拍模式时按捆绑组计分，组内测试点全部通过才得该组分。"""
    statistic = submission.statistic_info or {}
    if link and link.bundle_mode and link.bundles:
        info = submission.info or {}
        case_results = {}
        for item in info.get("data") or []:
            case_results[str(item.get("test_case"))] = item.get("result")
        total = 0
        for bundle in link.bundles:
            cases = [str(case) for case in (bundle.get("cases") or [])]
            if cases and all(case_results.get(case) == 0 for case in cases):
                try:
                    total += int(bundle.get("score") or 0)
                except (TypeError, ValueError):
                    pass
        return total
    return statistic.get("score", 0) or 0


class ExerciseSubmissionsAPI(APIView):
    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        submissions = exercise_submission_queryset(exercise)
        links = {link.problem_id: link for link in exercise.exercise_problems.all()}
        if not teacher or request.GET.get("myself") == "1":
            submissions = submissions.filter(user_id=request.user.id)
        result = request.GET.get("result")
        if result not in (None, ""):
            submissions = submissions.filter(result=to_int(result))
        language = request.GET.get("language")
        if language:
            submissions = submissions.filter(language=language)
        username = request.GET.get("username")
        if username and teacher:
            submissions = submissions.filter(username__icontains=username)
        submissions = submissions.order_by("-create_time")
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        names = member_real_names(class_info)
        results = []
        for item in submissions[offset:offset + limit]:
            statistic = item.statistic_info or {}
            results.append({
                "id": item.id,
                "user_id": item.user_id,
                "username": item.username,
                "real_name": names.get(item.user_id, ""),
                "problem_id": item.problem_id,
                "problem__id": item.problem._id,
                "problem_title": item.problem.title,
                "result": item.result,
                "score": submission_score_for_link(item, links.get(item.problem_id)),
                "time_cost": statistic.get("time_cost"),
                "memory_cost": statistic.get("memory_cost"),
                "language": item.language,
                "code_length": len(item.code or ""),
                "create_time": item.create_time.isoformat(),
            })
        return self.success({"results": results, "total": submissions.count()})


class ExerciseSubmissionDetailAPI(APIView):
    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        submission = exercise_submission_queryset(exercise).filter(
            id=request.GET.get("id")).first()
        if not submission:
            return self.error("Submission does not exist")
        if not teacher and submission.user_id != request.user.id:
            return self.error("No permission to view this submission")
        problem = submission.problem
        statistic = submission.statistic_info or {}
        info = submission.info or {}
        names = member_real_names(class_info)
        data = {
            "id": submission.id,
            "username": submission.username,
            "real_name": names.get(submission.user_id, ""),
            "problem_id": problem.id,
            "problem__id": problem._id,
            "problem_title": problem.title,
            "result": submission.result,
            "language": submission.language,
            "code": submission.code,
            "code_length": len(submission.code or ""),
            "statistic_info": statistic,
            "create_time": submission.create_time.isoformat(),
            "compile_error": statistic.get("err_info") or "",
            "test_cases": [],
        }
        score_map = {}
        for index, item in enumerate(problem.test_case_score or []):
            score_map[str(index + 1)] = item
        for index, item in enumerate(info.get("data") or []):
            case_no = str(item.get("test_case", index + 1))
            case_data = {
                "index": case_no,
                "result": item.get("result"),
                "cpu_time": item.get("cpu_time"),
                "real_time": item.get("real_time"),
                "memory": item.get("memory"),
                "exit_code": item.get("exit_code"),
                "signal": item.get("signal"),
                "error": item.get("error"),
            }
            config = score_map.get(case_no) or {}
            case_data["has_input"] = bool(config.get("input_name"))
            case_data["has_output"] = bool(config.get("output_name"))
            data["test_cases"].append(case_data)
        return self.success(data)


class ExerciseSubmissionCaseAPI(APIView):
    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        if not is_teacher(request.user, exercise.class_info):
            return self.error("Only teachers can view test case files")
        submission = exercise_submission_queryset(exercise).filter(
            id=request.GET.get("submission_id")).first()
        if not submission:
            return self.error("Submission does not exist")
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


class ExerciseRankAPI(APIView):
    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        if not is_teacher(request.user, class_info) and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        links = list(exercise.exercise_problems.select_related("problem"))
        members = list(class_info.members.select_related("user__userprofile"))
        paper_links = list(exercise.exercise_papers.select_related("paper"))
        paper_totals = {
            link.paper_id: sum(item.score for item in link.paper.questions.all())
            for link in paper_links
        }
        best_papers = {}
        if paper_links:
            for item in ClassPaperSubmission.objects.filter(
                    paper_id__in=[link.paper_id for link in paper_links],
                    user_id__in=[member.user_id for member in members]):
                key = (item.user_id, item.paper_id)
                current = best_papers.get(key)
                if current is None or item.score > current.score:
                    best_papers[key] = item
        submissions = exercise_submission_queryset(exercise).order_by("create_time")
        grouped = {}
        for item in submissions:
            grouped.setdefault((item.user_id, item.problem_id), []).append(item)
        rows = []
        for member in members:
            solved = 0
            total_time = 0
            total_score = 0
            problem_status = {}
            paper_status = {}
            paper_score = 0
            for link in paper_links:
                best = best_papers.get((member.user_id, link.paper_id))
                if best is not None:
                    paper_status[link.paper_id] = {
                        "score": best.score, "total_score": paper_totals[link.paper_id]}
                    paper_score += best.score
                else:
                    paper_status[link.paper_id] = {
                        "score": None, "total_score": paper_totals[link.paper_id]}
            for link in links:
                subs = grouped.get((member.user_id, link.problem_id), [])
                if exercise.rule_type == "ACM":
                    accepted = next((item for item in subs if item.result == 0), None)
                    if accepted:
                        tries = sum(1 for item in subs
                                    if item.create_time < accepted.create_time and item.result != -2)
                        minutes = max(0, int((accepted.create_time - exercise.start_time)
                                             .total_seconds() // 60))
                        solved += 1
                        total_time += minutes + tries * 20
                        problem_status[link.problem_id] = {
                            "status": "accepted", "tries": tries + 1, "time": minutes}
                    else:
                        problem_status[link.problem_id] = {
                            "status": "attempted" if subs else "none", "tries": len(subs)}
                else:
                    best = 0
                    accepted = False
                    for item in subs:
                        best = max(best, submission_score_for_link(item, link))
                        accepted = accepted or item.result == 0
                    total_score += best
                    problem_status[link.problem_id] = {
                        "status": "accepted" if accepted else ("attempted" if subs else "none"),
                        "score": best, "tries": len(subs)}
            if exercise.rule_type != "ACM":
                total_score += paper_score
            rows.append({
                "user_id": member.user_id,
                "username": member.user.username,
                "real_name": member.user.userprofile.real_name or "",
                "solved": solved,
                "total_time": total_time,
                "total_score": total_score,
                "paper_score": paper_score,
                "papers": paper_status,
                "problems": problem_status,
            })
        if exercise.rule_type == "ACM":
            rows.sort(key=lambda item: (-item["solved"], item["total_time"], item["username"]))
        else:
            rows.sort(key=lambda item: (-item["total_score"], item["username"]))
        for index, row in enumerate(rows):
            row["rank"] = index + 1
        return self.success({
            "rule_type": exercise.rule_type,
            "problems": [{"id": link.problem_id, "_id": link.problem._id,
                          "title": link.problem.title, "score": link.score} for link in links],
            "papers": [{"id": link.paper_id, "title": link.paper.title,
                        "total_score": paper_totals[link.paper_id]} for link in paper_links],
            "ranks": rows,
        })


class ExerciseProgressAPI(APIView):
    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        links = list(exercise.exercise_problems.select_related("problem"))
        members = class_info.members.select_related("user", "user__userprofile").all()
        user_ids = [member.user_id for member in members]
        problem_ids = [link.problem_id for link in links]
        solved = {}
        if user_ids and problem_ids:
            rows = Submission.objects.filter(
                user_id__in=user_ids, problem_id__in=problem_ids, result=0,
                exercise_id=exercise.id) \
                .values("user_id", "problem_id").distinct()
            for row in rows:
                solved.setdefault(row["user_id"], set()).add(row["problem_id"])
        rows = []
        for member in members:
            solved_ids = solved.get(member.user_id, set())
            rows.append({
                "user_id": member.user_id,
                "username": member.user.username,
                "real_name": member.user.userprofile.real_name,
                "role": member.role,
                "solved": [link.problem_id for link in links if link.problem_id in solved_ids],
                "solved_count": sum(1 for link in links if link.problem_id in solved_ids),
            })
        rows.sort(key=lambda item: (-item["solved_count"], item["username"]))
        return self.success({
            "problems": [{"id": link.problem_id, "_id": link.problem._id,
                          "title": link.problem.title} for link in links],
            "members": rows,
        })


def get_paper(paper_id):
    paper_id = to_int(paper_id)
    if not paper_id:
        return None
    return ClassPaper.objects.select_related("class_info", "created_by").filter(id=paper_id).first()


def normalize_answer_text(value):
    return str(value if value is not None else "").strip().casefold()


def to_bool(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "t", "yes", "正确", "对")


def answer_is_correct(question, given):
    qtype = question.question_type
    expected = question.answer
    if qtype == PaperQuestionType.SINGLE:
        return normalize_answer_text(given).upper() == normalize_answer_text(expected).upper()
    if qtype == PaperQuestionType.MULTIPLE:
        given_set = {str(item).strip().upper() for item in (given or []) if str(item).strip()}
        expected_set = {str(item).strip().upper() for item in (expected or []) if str(item).strip()}
        return bool(given_set) and given_set == expected_set
    if qtype == PaperQuestionType.JUDGE:
        if given is None or given == "" or given == []:
            return False
        return to_bool(given) == to_bool(expected)
    if qtype == PaperQuestionType.FILL:
        given_values = given if isinstance(given, list) else [given]
        expected_values = expected if isinstance(expected, list) else [expected]
        if len(given_values) != len(expected_values):
            return False
        for given_item, expected_item in zip(given_values, expected_values):
            accepted = str(expected_item).split("|")
            if not any(normalize_answer_text(given_item) == normalize_answer_text(item)
                       for item in accepted):
                return False
        return True
    return False


def grade_paper(paper, answers):
    detail, total = [], 0
    for question in paper.questions.all():
        given = answers.get(str(question.id), answers.get(question.id))
        correct = answer_is_correct(question, given)
        score = question.score if correct else 0
        total += score
        detail.append({"question_id": question.id, "score": score, "correct": correct,
                       "correct_answer": question.answer, "analysis": question.analysis})
    return total, detail


class ClassPaperListAPI(APIView):
    @login_required
    def get(self, request):
        class_info = get_class(request.GET.get("class_id"))
        if not class_info:
            return self.error("Class does not exist")
        member = get_member(request.user, class_info)
        teacher = is_teacher(request.user, class_info)
        if not member and not teacher:
            return self.error("You are not a member of this class")
        papers = class_info.papers.select_related("created_by")
        if not teacher:
            papers = papers.filter(visible=True)
        best = {}
        for row in ClassPaperSubmission.objects.filter(
                paper__in=papers, user=request.user).values("paper_id", "score"):
            best[row["paper_id"]] = max(best.get(row["paper_id"], 0), row["score"])
        data = []
        for paper in papers:
            item = PaperListSerializer(paper).data
            item["my_best"] = best.get(paper.id)
            item["submitted"] = paper.id in best
            data.append(item)
        return self.success(data)


class ClassPaperAPI(APIView):
    @login_required
    @validate_serializer(CreatePaperSerializer)
    def post(self, request):
        data = request.data
        class_info = get_class(data["class_id"])
        if not class_info:
            return self.error("Class does not exist")
        if not is_teacher(request.user, class_info):
            return self.error("You are not a teacher of this class")
        paper = ClassPaper.objects.create(
            class_info=class_info,
            title=data["title"],
            description=data.get("description") or "",
            start_time=parse_dt(data["start_time"]),
            end_time=parse_dt(data.get("end_time")),
            duration=data.get("duration") or 0,
            visible=data.get("visible", False),
            created_by=request.user)
        return self.success(PaperListSerializer(paper).data)

    @login_required
    def get(self, request):
        paper = get_paper(request.GET.get("id"))
        if not paper:
            return self.error("Paper does not exist")
        exercise = None
        contest = None
        exam = None
        if paper.class_info_id is None:
            # 全局试卷：通过班级题单或比赛访问
            exercise = get_exercise(request.GET.get("exercise_id"))
            if exercise:
                if not exercise.exercise_papers.filter(paper=paper).exists():
                    return self.error("Paper does not exist")
                class_info = exercise.class_info
                is_class_teacher = is_teacher(request.user, class_info)
                if not (get_member(request.user, class_info) or is_class_teacher):
                    return self.error("You are not a member of this class")
                teacher = False
                can_view_scores = is_class_teacher
            else:
                contest_id = request.GET.get("contest_id")
                exam_id = request.GET.get("exam_id")
                contest = None
                exam = None
                if contest_id:
                    contest = Contest.objects.filter(
                        id=contest_id, visible=True).first()
                    if not contest or not contest.contest_papers.filter(paper=paper).exists():
                        return self.error("Paper does not exist")
                elif exam_id:
                    exam = Exam.objects.filter(id=exam_id, visible=True).first()
                    if not exam or not exam.exam_papers.filter(paper=paper).exists():
                        return self.error("Paper does not exist")
                else:
                    # 自由练习：全局试卷（考试中心）无时间限制，学生可自由选择做题
                    pass
                class_info = None
                teacher = False
                can_view_scores = False
            if not paper.visible:
                return self.error("Paper does not exist")
        else:
            class_info = paper.class_info
            teacher = is_teacher(request.user, class_info)
            can_view_scores = teacher
            if not teacher:
                if not get_member(request.user, class_info):
                    return self.error("You are not a member of this class")
                if not paper.visible:
                    return self.error("Paper does not exist")
        data = PaperListSerializer(paper).data
        if class_info:
            data["class_id"] = class_info.id
            data["class_name"] = class_info.name
        else:
            data["class_id"] = None
            data["class_name"] = ""
        data["can_manage"] = teacher
        data["can_view_scores"] = can_view_scores
        if exercise:
            data["exercise_id"] = exercise.id
            data["exercise_title"] = exercise.title
        if contest:
            data["contest_id"] = contest.id
            data["contest_title"] = contest.title
        if exam:
            data["exam_id"] = exam.id
            data["exam_title"] = exam.title
        serializer_class = PaperQuestionSerializer if teacher else PaperStudentQuestionSerializer
        data["questions"] = serializer_class(paper.questions.all(), many=True).data
        submissions = ClassPaperSubmission.objects.filter(paper=paper, user=request.user)
        can_see_score = True
        if contest is not None:
            can_see_score = bool(
                request.user.is_super_admin() or
                request.user.can_mgmt_all_problem() or
                contest.created_by_id == request.user.id)
        data["can_see_score"] = can_see_score
        latest_submission = submissions.order_by("-create_time").first()
        if can_see_score:
            best_submission = submissions.order_by("-score").first()
            data["my_best"] = best_submission.score if best_submission else None
            data["my_submissions"] = submissions.count()
            if latest_submission:
                data["my_latest"] = {
                    "id": latest_submission.id,
                    "score": latest_submission.score,
                    "create_time": latest_submission.create_time.isoformat(),
                    "answers": latest_submission.answers,
                    "detail": latest_submission.detail,
                }
            data["my_records"] = [
                {"id": item.id, "score": item.score,
                 "create_time": item.create_time.isoformat()}
                for item in submissions.order_by("-create_time")[:20]
            ]
        else:
            data["my_best"] = None
            data["my_submissions"] = submissions.count()
            if latest_submission:
                data["my_latest"] = {
                    "id": latest_submission.id,
                    "create_time": latest_submission.create_time.isoformat(),
                }
            data["my_records"] = [
                {"id": item.id, "create_time": item.create_time.isoformat()}
                for item in submissions.order_by("-create_time")[:20]
            ]
        return self.success(data)

    @login_required
    @validate_serializer(EditPaperSerializer)
    def put(self, request):
        data = request.data
        paper = get_paper(data["id"])
        if not paper:
            return self.error("Paper does not exist")
        if paper.class_info_id is None:
            # 全局试卷：管理员或该题单所属班级的教师可以编辑（如设置限时）
            allowed = request.user.is_super_admin() or request.user.can_mgmt_all_problem()
            if not allowed and data.get("exercise_id"):
                exercise = get_exercise(data["exercise_id"])
                if exercise and exercise.exercise_papers.filter(paper=paper).exists():
                    allowed = is_teacher(request.user, exercise.class_info)
            if not allowed:
                return self.error("You are not a teacher of this class")
        else:
            if not is_teacher(request.user, paper.class_info):
                return self.error("You are not a teacher of this class")
        paper.title = data["title"]
        paper.description = data.get("description") or ""
        paper.start_time = parse_dt(data["start_time"])
        paper.end_time = parse_dt(data.get("end_time"))
        paper.duration = data.get("duration") or 0
        paper.visible = data.get("visible", paper.visible)
        paper.save()
        return self.success(PaperListSerializer(paper).data)

    @login_required
    def delete(self, request):
        paper = get_paper(request.GET.get("id"))
        if not paper:
            return self.error("Paper does not exist")
        if not is_teacher(request.user, paper.class_info):
            return self.error("You are not a teacher of this class")
        paper.delete()
        return self.success()


class ClassPaperQuestionAPI(APIView):
    def get_paper_and_check(self, request, paper_id):
        paper = get_paper(paper_id)
        if not paper:
            return None, self.error("Paper does not exist")
        if not is_teacher(request.user, paper.class_info):
            return None, self.error("You are not a teacher of this class")
        return paper, None

    @login_required
    @validate_serializer(SavePaperQuestionSerializer)
    def post(self, request):
        data = request.data
        paper, error = self.get_paper_and_check(request, data["paper_id"])
        if error:
            return error
        question = ClassPaperQuestion.objects.create(
            paper=paper,
            question_type=data["question_type"],
            content=data["content"],
            options=data.get("options") or [],
            answer=data.get("answer"),
            score=data.get("score", 5),
            analysis=data.get("analysis") or "",
            order_index=data.get("order_index") or paper.questions.count())
        return self.success(PaperQuestionSerializer(question).data)

    @login_required
    @validate_serializer(EditPaperQuestionSerializer)
    def put(self, request):
        data = request.data
        paper, error = self.get_paper_and_check(request, data["paper_id"])
        if error:
            return error
        question = paper.questions.filter(id=data["id"]).first()
        if not question:
            return self.error("Question does not exist")
        question.question_type = data["question_type"]
        question.content = data["content"]
        question.options = data.get("options") or []
        question.answer = data.get("answer")
        question.score = data.get("score", question.score)
        question.analysis = data.get("analysis") or ""
        question.save()
        return self.success(PaperQuestionSerializer(question).data)

    @login_required
    def delete(self, request):
        question = ClassPaperQuestion.objects.select_related("paper__class_info").filter(
            id=to_int(request.GET.get("id"))).first()
        if not question:
            return self.error("Question does not exist")
        if not is_teacher(request.user, question.paper.class_info):
            return self.error("You are not a teacher of this class")
        question.delete()
        return self.success()


class ClassPaperSubmitAPI(APIView):
    @login_required
    @validate_serializer(SubmitPaperSerializer)
    def post(self, request):
        data = request.data
        paper = get_paper(data["paper_id"])
        if not paper:
            return self.error("Paper does not exist")
        exercise = None
        contest = None
        if paper.class_info_id is None:
            exercise = get_exercise(data.get("exercise_id"))
            if exercise:
                if not exercise.exercise_papers.filter(paper=paper).exists():
                    return self.error("Paper does not exist")
                class_info = exercise.class_info
                if not (get_member(request.user, class_info) or is_teacher(request.user, class_info)):
                    return self.error("You are not a member of this class")
                if not paper.visible:
                    return self.error("Paper does not exist")
                if paper.status == ExerciseStatus.NOT_START:
                    return self.error("Paper has not started")
                if paper.status == ExerciseStatus.ENDED:
                    return self.error("Paper has ended")
            else:
                contest_id = data.get("contest_id")
                exam_id = data.get("exam_id")
                contest = None
                exam = None
                is_admin = (request.user.is_super_admin() or
                            request.user.can_mgmt_all_problem())
                if contest_id:
                    contest = Contest.objects.filter(
                        id=contest_id, visible=True).first()
                    if not contest or not contest.contest_papers.filter(paper=paper).exists():
                        return self.error("Paper does not exist")
                    if not paper.visible:
                        return self.error("Paper does not exist")
                    if not is_admin:
                        cur = now()
                        if contest.start_time and cur < contest.start_time:
                            return self.error("The contest has not started")
                        if contest.end_time and cur > contest.end_time:
                            return self.error("The contest has ended")
                        if ClassPaperSubmission.objects.filter(
                                paper=paper, user=request.user).exclude(
                                unlocked=True).exists():
                            return self.error("比赛模式只能提交一次，如需重做请联系老师解锁")
                elif exam_id:
                    exam = Exam.objects.filter(id=exam_id, visible=True).first()
                    if not exam or not exam.exam_papers.filter(paper=paper).exists():
                        return self.error("Paper does not exist")
                    if not paper.visible:
                        return self.error("Paper does not exist")
                    if not is_admin:
                        cur = now()
                        if exam.start_time and cur < exam.start_time:
                            return self.error("The exam has not started")
                        if exam.end_time and cur > exam.end_time:
                            return self.error("The exam has ended")
                        if ClassPaperSubmission.objects.filter(
                                paper=paper, user=request.user, exam=exam).exists():
                            return self.error("考试只能提交一次，如需重做请联系老师解锁")
                else:
                    # 自由练习：无上下文，直接允许提交
                    pass
        else:
            class_info = paper.class_info
            teacher = is_teacher(request.user, class_info)
            if not teacher and not get_member(request.user, class_info):
                return self.error("You are not a member of this class")
            if not teacher:
                if not paper.visible:
                    return self.error("Paper does not exist")
                if paper.status == ExerciseStatus.NOT_START:
                    return self.error("Paper has not started")
                if paper.status == ExerciseStatus.ENDED:
                    return self.error("Paper has ended")
        answers = data.get("answers") or {}
        score, detail = grade_paper(paper, answers)
        submission = ClassPaperSubmission.objects.create(
            paper=paper, user=request.user, answers=answers, score=score, detail=detail,
            contest=contest, exam=exam)
        can_see_score = True
        if contest is not None:
            can_see_score = bool(
                request.user.is_super_admin() or
                request.user.can_mgmt_all_problem() or
                contest.created_by_id == request.user.id)
        if can_see_score:
            return self.success({
                "id": submission.id,
                "score": score,
                "total_score": sum(item.score for item in paper.questions.all()),
                "detail": detail,
                "create_time": submission.create_time.isoformat(),
            })
        return self.success({
            "id": submission.id,
            "create_time": submission.create_time.isoformat(),
        })


class ClassPaperSubmissionsAPI(APIView):
    @login_required
    def get(self, request):
        paper = get_paper(request.GET.get("paper_id"))
        if not paper:
            return self.error("Paper does not exist")
        exercise = None
        if paper.class_info_id is None:
            exercise = get_exercise(request.GET.get("exercise_id"))
            if not exercise or not exercise.exercise_papers.filter(paper=paper).exists():
                return self.error("Paper does not exist")
            class_info = exercise.class_info
        else:
            class_info = paper.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher:
            if not get_member(request.user, class_info):
                return self.error("You are not a member of this class")
            mine = paper.submissions.filter(user=request.user).order_by("-create_time")
            best = paper.submissions.filter(user=request.user).order_by("-score").first()
            return self.success({
                "best": best.score if best else None,
                "total_score": sum(item.score for item in paper.questions.all()),
                "mine": [{"id": item.id, "score": item.score,
                          "create_time": item.create_time.isoformat(),
                          "detail": item.detail} for item in mine],
            })
        rows = []
        for member in class_info.members.select_related("user", "user__userprofile"):
            submissions = paper.submissions.filter(user_id=member.user_id).order_by("-create_time")
            best = submissions.order_by("-score").first()
            latest = submissions.first()
            rows.append({
                "user_id": member.user_id,
                "username": member.user.username,
                "real_name": member.user.userprofile.real_name or "",
                "role": member.role,
                "best_score": best.score if best else None,
                "submissions": submissions.count(),
                "last_time": latest.create_time.isoformat() if latest else None,
            })
        rows.sort(key=lambda item: (-(item["best_score"] or 0), item["username"]))
        return self.success({
            "total_score": sum(item.score for item in paper.questions.all()),
            "members": rows,
        })


PACKAGE_LANGUAGE_EXT = {
    ".cpp": "C++", ".cc": "C++", ".cxx": "C++",
    ".c": "C",
    ".py": "Python3",
    ".java": "Java",
    ".js": "JavaScript",
    ".go": "Golang",
}


class ClassExercisePackageAPI(APIView):
    """CSP 第二轮风格：一次上传包含所有题目源文件的压缩包。"""

    # multipart 请求由 Django 解析 POST/FILES，跳过 JSON body 解析
    request_parsers = ()

    @login_required
    def post(self, request):
        exercise = get_exercise(request.POST.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        if exercise.exercise_mode != "contest":
            return self.error("This exercise is not in contest mode")
        if not teacher:
            cur = now()
            if cur < exercise.start_time:
                return self.error("The contest has not started")
            if exercise.end_time and cur > exercise.end_time:
                return self.error("The contest has ended")
            if ClassPackageSubmission.objects.filter(
                    exercise=exercise, user=request.user).exists():
                return self.error("每人只能提交一次，已提交过不能重复提交")
        upload = request.FILES.get("file")
        if not upload:
            return self.error("Please upload a zip file")
        if upload.size > 20 * 1024 * 1024:
            return self.error("The zip file is too large")
        content = upload.read()
        package_dir = "/data/package_files"
        os.makedirs(package_dir, exist_ok=True)
        file_path = os.path.join(package_dir, uuid.uuid4().hex + ".zip")
        with open(file_path, "wb") as package_file:
            package_file.write(content)
        try:
            archive = zipfile.ZipFile(io.BytesIO(content))
        except zipfile.BadZipFile:
            return self.error("Invalid zip file")
        entries = [info for info in archive.infolist() if not info.is_dir()]
        if len(entries) > 100:
            return self.error("Too many files in the package")
        mapping = {}
        for info in entries:
            filename = os.path.basename(info.filename)
            if not filename:
                continue
            stem, ext = os.path.splitext(filename)
            language = PACKAGE_LANGUAGE_EXT.get(ext.lower())
            if not language or info.file_size > 2 * 1024 * 1024:
                continue
            try:
                code = archive.read(info).decode("utf-8", errors="replace")
            except Exception:
                continue
            mapping[stem.upper()] = (filename, language, code)

        links = list(exercise.exercise_problems.select_related("problem"))
        problem_keys = {link.problem._id.upper() for link in links}
        unmatched = [value[0] for key, value in mapping.items() if key not in problem_keys]
        pending = []
        missing = []
        for link in links:
            key = link.problem._id.upper()
            if key not in mapping:
                missing.append(link.problem._id)
                continue
            filename, language, code = mapping[key]
            pending.append((link, filename, language, code))
        if not pending:
            return self.error("No matching source files, name files like <problem id>.cpp")
        sources = []
        for link, filename, language, code in pending:
            sources.append({
                "problem_id": link.problem_id,
                "problem__id": link.problem._id,
                "title": link.problem.title,
                "filename": filename,
                "language": language,
                "code": code,
            })
        record = ClassPackageSubmission.objects.create(
            exercise=exercise, user=request.user, file_name=upload.name,
            file_path=file_path, status="pending", sources=sources)
        return self.success({
            "id": record.id,
            "status": "pending",
            "sources": [{key: value for key, value in item.items() if key != "code"}
                        for item in sources],
            "missing": missing,
            "unmatched": unmatched,
        })

    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        records = exercise.package_submissions.select_related("user")
        if not teacher:
            records = records.filter(user_id=request.user.id)
        real_names = member_real_names(class_info)
        results = []
        for record in records[:50]:
            if record.status == "pending":
                items = [{
                    "problem__id": item.get("problem__id"),
                    "title": item.get("title"),
                    "filename": item.get("filename"),
                    "language": item.get("language"),
                    "result": None,
                    "score": None,
                } for item in (record.sources or [])]
            else:
                items = []
                links = {link.problem_id: link for link in exercise.exercise_problems.all()}
                for item in record.submissions or []:
                    submission = Submission.objects.filter(id=item.get("submission_id")).first()
                    link = links.get(item.get("problem_id"))
                    items.append({
                        "problem__id": item.get("problem__id"),
                        "title": item.get("title"),
                        "filename": item.get("filename"),
                        "language": item.get("language"),
                        "result": submission.result if submission else None,
                        "score": submission_score_for_link(submission, link) if submission else None,
                        "error": item.get("error") or "",
                    })
                if record.status == "grading" and items and all(
                        item.get("error") or item["result"] not in (None, 6, 7)
                        for item in items):
                    record.status = "finished"
                    record.save(update_fields=["status"])
            results.append({
                "id": record.id,
                "username": record.user.username,
                "real_name": real_names.get(record.user_id, ""),
                "file_name": record.file_name,
                "create_time": record.create_time.isoformat(),
                "status": record.status,
                "items": items,
            })
        return self.success({"results": results, "exercise_mode": exercise.exercise_mode})

    @login_required
    def delete(self, request):
        record = ClassPackageSubmission.objects.select_related(
            "exercise", "exercise__class_info").filter(
            id=request.GET.get("id")).first()
        if not record:
            return self.error("Submission does not exist")
        if not is_teacher(request.user, record.exercise.class_info):
            return self.error("Only teachers can delete")
        submission_ids = [item.get("submission_id") for item in (record.submissions or [])
                          if item.get("submission_id")]
        if submission_ids:
            Submission.objects.filter(id__in=submission_ids).delete()
        if record.file_path and os.path.isfile(record.file_path):
            try:
                os.remove(record.file_path)
            except OSError:
                pass
        record.delete()
        return self.success()

def can_manage_exercise_center(user):
    return user.is_super_admin() or user.can_mgmt_all_problem()


def allowed_exercise_categories(user):
    """按角色返回可创建的题单类型：学生 mine；老师 teacher/mine；管理员 official/teacher/mine。"""
    if user.is_super_admin():
        return ["official", "teacher", "mine"]
    if user.is_admin():
        return ["teacher", "mine"]
    return ["mine"]


def serialize_public_exercise(exercise, user):
    return {
        "id": exercise.id,
        "title": exercise.title,
        "description": exercise.description,
        "category": exercise.category,
        "visible": exercise.visible,
        "order_index": exercise.order_index,
        "created_by": {
            "id": exercise.created_by_id,
            "username": exercise.created_by.username,
        },
        "create_time": exercise.create_time.isoformat(),
        "last_update_time": exercise.last_update_time.isoformat(),
        "problem_count": exercise.problems.count(),
        "can_edit": can_manage_exercise_center(user) or exercise.created_by_id == user.id,
    }


class ExerciseCenterListAPI(APIView):
    @login_required
    def get(self, request):
        tab = request.GET.get("tab", "official")
        keyword = request.GET.get("keyword", "").strip()
        exercises = PublicExercise.objects.select_related("created_by")
        if tab == "mine":
            exercises = exercises.filter(created_by=request.user)
        elif tab == "teacher":
            exercises = exercises.filter(category="teacher")
        else:
            exercises = exercises.filter(category="official")
        if not can_manage_exercise_center(request.user):
            exercises = exercises.filter(visible=True)
        if keyword:
            exercises = exercises.filter(title__icontains=keyword)
        exercises = exercises.order_by("order_index", "-create_time")
        data = [serialize_public_exercise(item, request.user) for item in exercises]
        return self.success({"results": data, "total": len(data)})


class ExerciseCenterAPI(APIView):
    @login_required
    def post(self, request):
        title = (request.data.get("title") or "").strip()
        if not title:
            return self.error("Title is required")
        allowed = allowed_exercise_categories(request.user)
        category = request.data.get("category")
        if category not in allowed:
            return self.error("No permission for this exercise type")
        if category not in ("official", "teacher", "mine"):
            category = allowed[0]
        exercise = PublicExercise.objects.create(
            title=title[:200],
            description=request.data.get("description") or "",
            category=category,
            visible=bool(request.data.get("visible", True)),
            created_by=request.user)
        return self.success(serialize_public_exercise(exercise, request.user))

    @login_required
    def put(self, request):
        exercise = PublicExercise.objects.filter(id=request.data.get("id")).select_related("created_by").first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        title = (request.data.get("title") or "").strip()
        if title:
            exercise.title = title[:200]
        if "description" in request.data:
            exercise.description = request.data.get("description") or ""
        category = request.data.get("category")
        if category in ("official", "teacher", "mine"):
            if category not in allowed_exercise_categories(request.user):
                return self.error("No permission for this exercise type")
            exercise.category = category
        if "visible" in request.data:
            exercise.visible = bool(request.data.get("visible"))
        exercise.save()
        return self.success(serialize_public_exercise(exercise, request.user))

    @login_required
    def delete(self, request):
        exercise = PublicExercise.objects.filter(id=request.GET.get("id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        exercise.delete()
        return self.success()


class ExerciseCenterDetailAPI(APIView):
    @login_required
    def get(self, request):
        exercise = PublicExercise.objects.select_related("created_by").filter(
            id=request.GET.get("id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not exercise.visible and not can_manage_exercise_center(request.user):
            return self.error("No permission")
        data = serialize_public_exercise(exercise, request.user)
        links = list(exercise.problems.select_related("problem"))
        problem_ids = [link.problem_id for link in links]
        accepted_ids = set(Submission.objects.filter(
            user_id=request.user.id, problem_id__in=problem_ids,
            result=0).values_list("problem_id", flat=True))
        data["sections"] = [{
            "id": section.id,
            "name": section.name,
            "order_index": section.order_index,
        } for section in exercise.sections.all()]
        data["problems"] = [{
            "id": link.problem_id,
            "_id": link.problem._id,
            "title": link.problem.title,
            "difficulty": link.problem.difficulty,
            "score": link.score,
            "order_index": link.order_index,
            "section_id": link.section_id,
            "accepted": link.problem_id in accepted_ids,
        } for link in links]
        return self.success(data)


class ExerciseCenterProblemAPI(APIView):
    @login_required
    def post(self, request):
        exercise = PublicExercise.objects.filter(id=request.data.get("exercise_id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        raw_ids = request.data.get("ids") or ""
        if isinstance(raw_ids, str):
            keys = [item.strip() for item in raw_ids.replace("，", ",").split(",") if item.strip()]
        else:
            keys = raw_ids
        problems = Problem.objects.filter(_id__in=keys)
        existing = set(exercise.problems.values_list("problem_id", flat=True))
        section = None
        section_id = request.data.get("section_id")
        if section_id:
            section = exercise.sections.filter(id=section_id).first()
        order = exercise.problems.count()
        added = 0
        for problem in problems:
            if problem.id in existing:
                continue
            PublicExerciseProblem.objects.create(
                exercise=exercise, problem=problem, section=section, order_index=order)
            order += 1
            added += 1
        return self.success({"added": added, "total": exercise.problems.count()})

    @login_required
    def delete(self, request):
        exercise = PublicExercise.objects.filter(id=request.GET.get("exercise_id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        exercise.problems.filter(problem_id=request.GET.get("problem_id")).delete()
        return self.success()

class ExerciseCenterSectionAPI(APIView):
    @login_required
    def post(self, request):
        exercise = PublicExercise.objects.filter(id=request.data.get("exercise_id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        name = (request.data.get("name") or "").strip()
        if not name:
            return self.error("Name is required")
        section = PublicExerciseSection.objects.create(
            exercise=exercise, name=name[:100], order_index=exercise.sections.count())
        return self.success({"id": section.id, "name": section.name})

    @login_required
    def put(self, request):
        section = PublicExerciseSection.objects.select_related("exercise").filter(
            id=request.data.get("id")).first()
        if not section:
            return self.error("Section does not exist")
        exercise = section.exercise
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        name = (request.data.get("name") or "").strip()
        if name:
            section.name = name[:100]
            section.save(update_fields=["name"])
        return self.success({"id": section.id, "name": section.name})

    @login_required
    def delete(self, request):
        section = PublicExerciseSection.objects.select_related("exercise").filter(
            id=request.GET.get("id")).first()
        if not section:
            return self.error("Section does not exist")
        exercise = section.exercise
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        section.delete()
        return self.success()


class ExerciseCenterProblemSectionAPI(APIView):
    @login_required
    def put(self, request):
        exercise = PublicExercise.objects.filter(id=request.data.get("exercise_id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        link = PublicExerciseProblem.objects.filter(
            exercise=exercise, problem_id=request.data.get("problem_id")).first()
        if not link:
            return self.error("Problem is not in this exercise")
        section_id = request.data.get("section_id")
        link.section = exercise.sections.filter(id=section_id).first() if section_id else None
        link.save(update_fields=["section"])
        return self.success()

class ClassExercisePackageGradeAPI(APIView):
    """教师触发测评：把待测评的压缩包提交转为正式提交并判题。"""

    @login_required
    def post(self, request):
        record = ClassPackageSubmission.objects.select_related(
            "exercise", "exercise__class_info", "user").filter(
            id=request.data.get("package_id"),
            exercise_id=request.data.get("exercise_id")).first()
        if not record:
            return self.error("Submission does not exist")
        exercise = record.exercise
        if not is_teacher(request.user, exercise.class_info):
            return self.error("Only teachers can grade")
        if record.status != "pending":
            return self.error("This submission has already been graded")
        submissions = []
        for item in record.sources or []:
            problem = Problem.objects.filter(id=item.get("problem_id")).first()
            if not problem:
                continue
            code = item.get("code") or ""
            language = item.get("language") or "C++"
            filename = item.get("filename")
            error = ""
            if language in ("C", "C++"):
                lowered = code.lower()
                if "freopen" not in lowered and "fopen" not in lowered and "fstream" not in lowered:
                    error = (f'{filename} 未使用文件输入输出，应为 '
                             f'freopen("{problem._id}.in", "r", stdin) 和 '
                             f'freopen("{problem._id}.out", "w", stdout)')
                elif (f"{problem._id}.in" not in code or
                        f"{problem._id}.out" not in code):
                    error = (f'{filename} 的输入/输出文件名必须为 '
                             f'{problem._id}.in / {problem._id}.out（检查大小写与拼写）')
            if error:
                submissions.append({
                    "problem_id": problem.id,
                    "problem__id": problem._id,
                    "title": problem.title,
                    "submission_id": None,
                    "filename": filename,
                    "language": language,
                    "error": error,
                })
                continue
            io_mode = {"io_mode": "File IO",
                       "input": f"{problem._id}.in",
                       "output": f"{problem._id}.out"}
            submission = Submission.objects.create(
                user_id=record.user_id,
                username=record.user.username,
                language=language,
                code=code,
                problem_id=problem.id,
                io_mode_override=io_mode,
                exercise_id=exercise.id)
            judge_task.send(submission.id, problem.id)
            submissions.append({
                "problem_id": problem.id,
                "problem__id": problem._id,
                "title": problem.title,
                "submission_id": submission.id,
                "filename": filename,
                "language": language,
                "error": "",
            })
        record.submissions = submissions
        record.status = "grading"
        record.save(update_fields=["submissions", "status"])
        return self.success({"id": record.id, "status": record.status})

class ClassExercisePackageDownloadAPI(APIView):
    """下载压缩包提交（教师可下载所有，学生可下载自己的）。"""

    @login_required
    def get(self, request):
        record = ClassPackageSubmission.objects.select_related(
            "exercise", "exercise__class_info").filter(
            id=request.GET.get("id")).first()
        if not record:
            return self.error("Submission does not exist")
        exercise = record.exercise
        teacher = is_teacher(request.user, exercise.class_info)
        if not teacher and record.user_id != request.user.id:
            return self.error("No permission")
        if not record.file_path or not os.path.isfile(record.file_path):
            return self.error("Package file does not exist")
        return FileResponse(open(record.file_path, "rb"), as_attachment=True,
                            filename=record.file_name or "package.zip")

class PaperSubmissionListAPI(APIView):
    """当前用户的试卷提交记录（状态页展示）。"""

    @login_required
    def get(self, request):
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        queryset = ClassPaperSubmission.objects.select_related("paper", "user")
        can_view_all = request.user.is_super_admin() or request.user.can_mgmt_all_problem()
        if not can_view_all:
            can_view_all = ClassInfo.objects.filter(
                Q(created_by_id=request.user.id) |
                Q(members__user_id=request.user.id, members__role=ClassMemberRole.TEACHER)
            ).exists()
        if not can_view_all:
            queryset = queryset.filter(user=request.user)
        username = request.GET.get("username")
        if can_view_all and username:
            queryset = queryset.filter(user__username__icontains=username)
        total = queryset.count()
        results = []
        for item in queryset.order_by("-create_time")[offset:offset + limit]:
            total_score = sum(q.score for q in item.paper.questions.all())
            try:
                real_name = item.user.userprofile.real_name or ""
            except Exception:  # noqa: BLE001
                real_name = ""
            results.append({
                "id": item.id,
                "paper_id": item.paper_id,
                "title": item.paper.title,
                "username": item.user.username,
                "real_name": real_name,
                "score": item.score,
                "total_score": total_score,
                "create_time": item.create_time.isoformat(),
            })
        return self.success({"results": results, "total": total})


class PaperSubmissionDetailAPI(APIView):
    """试卷提交详情：查看某次提交的题目、答案、得分与解析。"""

    @login_required
    def get(self, request):
        submission = ClassPaperSubmission.objects.select_related(
            "paper", "user").filter(id=request.GET.get("id")).first()
        if not submission:
            return self.error("Submission does not exist")
        paper = submission.paper
        teacher = paper.class_info_id is not None and is_teacher(
            request.user, paper.class_info)
        can_view_all = request.user.is_super_admin() or request.user.can_mgmt_all_problem()
        if not can_view_all:
            can_view_all = ClassInfo.objects.filter(
                Q(created_by_id=request.user.id) |
                Q(members__user_id=request.user.id, members__role=ClassMemberRole.TEACHER)
            ).exists()
        if submission.user_id != request.user.id and not teacher and not can_view_all:
            return self.error("No permission")
        detail_map = {}
        for item in submission.detail or []:
            detail_map[item.get("question_id")] = item
        items = []
        for question in paper.questions.all():
            info = detail_map.get(question.id, {})
            items.append({
                "id": question.id,
                "question_type": question.question_type,
                "content": question.content,
                "options": question.options or [],
                "score": question.score,
                "analysis": question.analysis or "",
                "correct": info.get("correct", False),
                "score_got": info.get("score", 0),
                "correct_answer": info.get("correct_answer"),
            })
        answers = {}
        for key, value in (submission.answers or {}).items():
            answers[str(key)] = value
        return self.success({
            "id": submission.id,
            "title": paper.title,
            "score": submission.score,
            "total_score": sum(item.score for item in paper.questions.all()),
            "create_time": submission.create_time.isoformat(),
            "answers": answers,
            "items": items,
        })


class ExercisePaperSubmissionListAPI(APIView):
    """题单内试卷提交记录（教师看全部学生，学生只看自己）。"""

    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        class_info = exercise.class_info
        teacher = is_teacher(request.user, class_info)
        if not teacher and not get_member(request.user, class_info):
            return self.error("You are not a member of this class")
        paper_ids = list(exercise.exercise_papers.values_list("paper_id", flat=True))
        queryset = ClassPaperSubmission.objects.select_related("paper", "user").filter(
            paper_id__in=paper_ids)
        if not teacher:
            queryset = queryset.filter(user=request.user)
        username = request.GET.get("username")
        if teacher and username:
            queryset = queryset.filter(user__username__icontains=username)
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        total = queryset.count()
        results = []
        for item in queryset.order_by("-create_time")[offset:offset + limit]:
            total_score = sum(q.score for q in item.paper.questions.all())
            try:
                real_name = item.user.userprofile.real_name or ""
            except Exception:  # noqa: BLE001
                real_name = ""
            results.append({
                "id": item.id,
                "paper_id": item.paper_id,
                "title": item.paper.title,
                "username": item.user.username,
                "real_name": real_name,
                "score": item.score,
                "total_score": total_score,
                "create_time": item.create_time.isoformat(),
            })
        return self.success({"results": results, "total": total})



class ClassPaperUnlockAPI(APIView):
    """教师解锁学生的试卷提交（解锁后学生可重新提交）。"""

    @login_required
    def post(self, request):
        paper = get_paper(request.data.get("paper_id"))
        if not paper:
            return self.error("Paper does not exist")
        is_admin = request.user.is_super_admin() or request.user.can_mgmt_all_problem()
        is_teacher_admin = request.user.admin_type in ("Admin", "Super Admin")
        contest = None
        contest_id = request.data.get("contest_id")
        if contest_id:
            contest = Contest.objects.filter(id=contest_id).first()
        allowed = is_admin or is_teacher_admin or (
            contest and contest.created_by_id == request.user.id) or (
            paper.class_info_id is not None and
            is_teacher(request.user, paper.class_info))
        if not allowed:
            return self.error("No permission")
        user_id = request.data.get("user_id")
        if not user_id:
            return self.error("user_id is required")
        ClassPaperSubmission.objects.filter(
            paper=paper, user_id=user_id).update(unlocked=True)
        return self.success()


class ClassPaperSubmissionListAPI(APIView):
    """教师查看某试卷的学生提交记录（含锁定状态）。"""

    @login_required
    def get(self, request):
        paper = get_paper(request.GET.get("paper_id"))
        if not paper:
            return self.error("Paper does not exist")
        is_admin = request.user.is_super_admin() or request.user.can_mgmt_all_problem()
        is_teacher_admin = request.user.admin_type in ("Admin", "Super Admin")
        contest = None
        contest_id = request.GET.get("contest_id")
        if contest_id:
            contest = Contest.objects.filter(id=contest_id).first()
        allowed = is_admin or is_teacher_admin or (
            contest and contest.created_by_id == request.user.id) or (
            paper.class_info_id is not None and
            is_teacher(request.user, paper.class_info))
        if not allowed:
            return self.error("No permission")
        queryset = ClassPaperSubmission.objects.filter(
            paper=paper).select_related("user")
        if contest_id:
            queryset = queryset.filter(contest_id=contest_id)
        rows = {}
        for item in queryset.order_by("create_time"):
            current = rows.get(item.user_id)
            if current is None:
                rows[item.user_id] = {
                    "id": item.id,
                    "user_id": item.user_id,
                    "username": item.user.username,
                    "score": item.score,
                    "unlocked": item.unlocked,
                    "create_time": item.create_time.isoformat(),
                    "count": 1,
                }
            else:
                current["count"] += 1
                if item.score > current["score"]:
                    current["score"] = item.score
                # 只要存在未解锁的提交，就视为已锁定（重新提交后会再次锁定）
                current["unlocked"] = current["unlocked"] and item.unlocked
        results = sorted(rows.values(), key=lambda row: (-row["score"], row["username"]))
        return self.success({"results": results})



class ContestPaperExportAPI(APIView):
    """导出比赛试卷成绩（CSV，按分数降序）。"""

    @login_required
    def get(self, request):
        contest = Contest.objects.filter(id=request.GET.get("contest_id")).first()
        if not contest:
            return self.error("Contest does not exist")
        is_admin = (request.user.is_super_admin() or
                    request.user.can_mgmt_all_problem() or
                    request.user.admin_type in ("Admin", "Super Admin"))
        if not is_admin and contest.created_by_id != request.user.id:
            return self.error("No permission")
        paper_links = list(contest.contest_papers.select_related("paper"))
        paper_ids = [link.paper_id for link in paper_links]
        rows = {}
        if paper_ids:
            for item in ClassPaperSubmission.objects.filter(
                    contest=contest, paper_id__in=paper_ids).select_related("user"):
                current = rows.get(item.user_id)
                if current is None:
                    current = rows[item.user_id] = {
                        "username": item.user.username, "total": 0,
                        "papers": {pid: 0 for pid in paper_ids}}
                best = current["papers"].get(item.paper_id, 0)
                if item.score > best:
                    current["total"] += item.score - best
                    current["papers"][item.paper_id] = item.score
        sorted_rows = sorted(rows.values(), key=lambda row: -row["total"])
        import csv
        from django.http import HttpResponse
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = (
            'attachment; filename="contest-%s-papers.csv"' % contest.id)
        response.write("\ufeff")
        writer = csv.writer(response)
        header = ["排名", "学生", "试卷总分"]
        header.extend([link.paper.title for link in paper_links])
        writer.writerow(header)
        for index, row in enumerate(sorted_rows, 1):
            line = [index, row["username"], row["total"]]
            line.extend([row["papers"].get(pid, 0) for pid in paper_ids])
            writer.writerow(line)
        return response


class BrainGameQuestionsAPI(APIView):
    """脑强王者题库（支持单选/多选）。"""

    def get(self, request):
        questions = BrainGameQuestion.objects.filter(visible=True)
        limit = to_int(request.GET.get("limit"))
        if limit and limit > 0:
            questions = questions[:limit]
        data = [{
            "id": item.id,
            "q": item.content,
            "o": item.options or [],
            "a": item.answer or [],
            "type": item.question_type,
            "cat": item.category,
            "d": item.difficulty,
            "tip": item.tip,
        } for item in questions]
        return self.success(data)


class BrainGameRankAPI(APIView):
    """脑强王者全站统一排行榜。"""

    def get(self, request):
        limit = to_int(request.GET.get("limit")) or 50
        scores = BrainGameScore.objects.all()[:max(1, min(limit, 100))]
        data = [{
            "id": item.id,
            "name": item.nickname,
            "score": item.score,
            "right": item.right_count,
            "wrong": item.wrong_count,
            "rank": item.rank_name,
            "date": item.create_time.isoformat(),
        } for item in scores]
        return self.success({"results": data, "total": BrainGameScore.objects.count()})


class BrainGameScoreAPI(APIView):
    """提交脑强王者成绩（写入数据库，全站共享）。"""

    def post(self, request):
        data = request.data or {}
        game_id = str(data.get("game_id") or "").strip()
        nickname = str(data.get("nickname") or "匿名王者")[:20]
        score = to_int(data.get("score")) or 0
        right_count = to_int(data.get("right")) or 0
        wrong_count = to_int(data.get("wrong")) or 0
        rank_name = str(data.get("rank") or "")[:20]
        user = request.user if request.user.is_authenticated else None
        # 每次答题只能上传一次：同一局 game_id 只允许提交一次
        if game_id:
            if BrainGameScore.objects.filter(game_id=game_id).exists():
                return self.error("该局成绩已提交，请勿重复提交")
        else:
            # 旧客户端/未带 game_id：同一用户（或昵称）5 秒内只能提交一次
            from datetime import timedelta
            from django.utils.timezone import now as _now
            recent = BrainGameScore.objects.filter(
                create_time__gte=_now() - timedelta(seconds=5))
            if user is not None:
                recent = recent.filter(user=user)
            else:
                recent = recent.filter(nickname=nickname)
            if recent.exists():
                return self.error("提交过于频繁，请稍后再试")
        item = BrainGameScore.objects.create(
            game_id=game_id or "",
            user=user, nickname=nickname, score=score,
            right_count=right_count, wrong_count=wrong_count,
            rank_name=rank_name)
        return self.success({"id": item.id, "score": item.score})


class ArticleListAPI(APIView):
    """文章中心列表。"""

    def get(self, request):
        category = request.GET.get("category") or ""
        keyword = request.GET.get("keyword") or ""
        filter_type = request.GET.get("filter") or ""
        offset = int(request.GET.get("offset") or 0)
        limit = int(request.GET.get("limit") or 10)
        use_cache = not filter_type
        cache_key = "article_list:%s:%s:%s:%s" % (category, keyword, offset, limit)
        if use_cache:
            cached = cache.get(cache_key)
            if cached is not None:
                self._fill_article_user_state(request, cached["results"])
                return self.success(cached)
        if filter_type == "my":
            if not request.user.is_authenticated:
                return self.success({"results": [], "total": 0})
            # 我的文章：自己发布的所有笔记都可见（包括未公开的）
            articles = Article.objects.filter(created_by=request.user).order_by("-create_time")
        else:
            articles = Article.objects.filter(visible=True)
            if request.user.is_authenticated:
                if filter_type == "favorited":
                    articles = articles.filter(favorites__user=request.user)
                elif filter_type == "liked":
                    articles = articles.filter(likes__user=request.user)
        if category:
            articles = articles.filter(Q(category=category) | Q(tags__contains=[category]))
        if keyword:
            articles = articles.filter(title__contains=keyword)
        from django.db.models import Count
        articles = articles.annotate(
            like_count=Count("likes", distinct=True),
            favorite_count=Count("favorites", distinct=True),
            comment_count=Count("comments", distinct=True),
        )
        total = articles.count()
        results = ArticleListSerializer(articles[offset:offset + limit], many=True).data
        data = {"results": results, "total": total}
        if use_cache:
            cache.set(cache_key, data, 60)
        self._fill_article_user_state(request, results)
        return self.success(data)

    def _fill_article_user_state(self, request, results):
        if request.user.is_authenticated:
            liked = set(ArticleLike.objects.filter(user=request.user).values_list("article_id", flat=True))
            favored = set(ArticleFavorite.objects.filter(user=request.user).values_list("article_id", flat=True))
        else:
            liked, favored = set(), set()
        for item in results:
            item["liked"] = item["id"] in liked
            item["favorited"] = item["id"] in favored


class ArticleAPI(APIView):
    """文章详情与作者删除。"""

    def get(self, request):
        article = Article.objects.filter(id=to_int(request.GET.get("id"))).first()
        if not article:
            return self.error("Article does not exist")
        is_owner = request.user.is_authenticated and article.created_by_id == request.user.id
        is_admin = request.user.is_authenticated and request.user.is_admin_role()
        if not article.visible and not (is_owner or is_admin):
            return self.error("Article does not exist")
        data = ArticleSerializer(article).data
        data["like_count"] = ArticleLike.objects.filter(article=article).count()
        data["favorite_count"] = ArticleFavorite.objects.filter(article=article).count()
        data["comment_count"] = ArticleComment.objects.filter(article=article).count()
        if request.user.is_authenticated:
            data["liked"] = ArticleLike.objects.filter(article=article, user=request.user).exists()
            data["favorited"] = ArticleFavorite.objects.filter(article=article, user=request.user).exists()
        else:
            data["liked"] = False
            data["favorited"] = False
        return self.success(data)

    @login_required
    def delete(self, request):
        article_id = to_int(request.GET.get("id"))
        article = Article.objects.filter(id=article_id).first()
        if not article:
            return self.error("Article does not exist")
        if article.created_by_id != request.user.id and not request.user.is_admin_role():
            return self.error("只能删除自己的笔记")
        article.delete()
        invalidate_article_cache()
        return self.success({"id": article_id})


class ArticleImageUploadAPI(APIView):
    """文章编辑器上传图片：所有登录用户可用，不再走管理员专用接口。"""

    request_parsers = ()

    @login_required
    def post(self, request):
        image = request.FILES.get("image")
        if not image:
            return self.error("请选择要上传的图片")
        suffix = os.path.splitext(image.name or "")[-1].lower()
        if suffix not in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"):
            return self.error("仅支持 PNG、JPG、JPEG、GIF、BMP、WEBP 格式的图片")
        if image.size <= 0:
            return self.error("图片文件为空，请重新选择")

        article = None
        article_id = to_int(request.POST.get("article_id"))
        if article_id:
            article = Article.objects.filter(id=article_id).first()
            if not article:
                return self.error("Article does not exist")
            if article.created_by_id != request.user.id and not request.user.is_admin_role():
                return self.error("只能为自己可编辑的文章上传图片")

        img_name = rand_str(10) + suffix
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        target = os.path.join(settings.UPLOAD_DIR, img_name)
        try:
            with open(target, "wb") as img_file:
                for chunk in image.chunks():
                    img_file.write(chunk)
        except OSError:
            logger.exception("Failed to save article image")
            return self.error("图片保存失败，请稍后重试")

        file_path = settings.UPLOAD_PREFIX.rstrip("/") + "/" + img_name
        try:
            ArticleImage.objects.create(
                article=article, uploaded_by=request.user, file_path=file_path)
        except Exception:
            logger.exception("Failed to record uploaded article image")
            cleanup_unused_image(file_path)
            return self.error("图片上传失败，请稍后重试")
        return self.success({"file_path": file_path, "msg": "上传成功"})


class ArticleImageDeleteAPI(APIView):
    """文章编辑器移除图片：仅允许上传者、文章作者或管理员清理。"""

    @login_required
    def post(self, request):
        file_path = str(request.data.get("file_path") or "").strip()
        if not resolve_uploaded_image_path(file_path):
            return self.error("Invalid file path")

        article_id = to_int(request.data.get("article_id"))
        article = Article.objects.filter(id=article_id).first() if article_id else None
        can_edit_article = bool(
            article and (article.created_by_id == request.user.id or request.user.is_admin_role()))
        record = ArticleImage.objects.filter(file_path=file_path).first()
        allowed = (
            request.user.is_admin_role()
            or (record and record.uploaded_by_id == request.user.id)
            or (can_edit_article and file_path in (article.content or ""))
        )
        if not allowed:
            return self.error("无权删除该图片")

        deleted, kept = cleanup_unused_image(
            file_path, exclude_article_id=article.pk if can_edit_article else None)
        if kept:
            return self.success({
                "deleted": False, "kept": True, "file_path": file_path,
                "msg": "图片仍被其他文章或题目使用，已保留",
            })
        return self.success({"deleted": deleted, "kept": False, "file_path": file_path})


class ExamListAPI(APIView):
    """考试中心列表。"""

    def get(self, request):
        from django.utils.timezone import now
        exams = Exam.objects.filter(visible=True)
        status = request.GET.get("status")
        cur = now()
        if status == "upcoming":
            exams = exams.filter(start_time__gt=cur)
        elif status == "ongoing":
            exams = exams.filter(start_time__lte=cur, end_time__gte=cur)
        elif status == "ended":
            exams = exams.filter(end_time__lt=cur)
        return self.success(self.paginate_data(request, exams, ExamListSerializer))


class ExamAPI(APIView):
    """考试详情（含试卷与我的考试记录）。"""

    def get(self, request):
        exam = Exam.objects.filter(
            id=to_int(request.GET.get("id")), visible=True).first()
        if not exam:
            return self.error("Exam does not exist")
        data = ExamSerializer(exam).data
        data["papers"] = [{
            "id": link.paper_id,
            "title": link.paper.title,
            "question_count": link.paper.questions.count(),
            "total_score": sum(q.score for q in link.paper.questions.all()),
        } for link in exam.exam_papers.select_related("paper")
            if link.paper.visible]
        data["my_submissions"] = []
        if request.user.is_authenticated:
            data["my_submissions"] = [{
                "id": item.id,
                "paper_id": item.paper_id,
                "score": item.score,
                "create_time": item.create_time.isoformat(),
            } for item in ClassPaperSubmission.objects.filter(
                exam=exam, user=request.user).order_by("-create_time")]
        return self.success(data)


class FreePapersAPI(APIView):
    """考试中心：可自由选择作答的试卷库（教师上传的试卷）。"""

    def get(self, request):
        keyword = request.GET.get("keyword") or ""
        cache_key = "free_papers:%s" % keyword
        cached = cache.get(cache_key)
        if cached is not None:
            return self.success(cached)
        from django.db.models import Count, Sum
        papers = ClassPaper.objects.filter(visible=True, class_info__isnull=True)
        if keyword:
            papers = papers.filter(title__contains=keyword)
        papers = papers.select_related("created_by").annotate(
            question_count=Count("questions", distinct=True),
            total_score=Sum("questions__score"),
        ).order_by("-create_time")[:2000]
        data = []
        for paper in papers:
            data.append({
                "id": paper.id,
                "title": paper.title,
                "description": paper.description or "",
                "question_count": paper.question_count or 0,
                "total_score": paper.total_score or 0,
                "duration": paper.duration,
                "start_time": paper.start_time.isoformat() if paper.start_time else None,
                "end_time": paper.end_time.isoformat() if paper.end_time else None,
                "created_by": paper.created_by.username if paper.created_by else "",
                "create_time": paper.create_time.isoformat(),
            })
        cache.set(cache_key, data, 60)
        return self.success(data)


class PaperRecordsAPI(APIView):
    """我的试卷考试记录（自由练习 / 考试中心）。"""

    @login_required
    def get(self, request):
        paper = get_paper(request.GET.get("paper_id"))
        if not paper:
            return self.error("Paper does not exist")
        questions = [{
            "id": question.id,
            "question_type": question.question_type,
            "content": question.content,
            "options": question.options or [],
            "answer": question.answer,
            "score": question.score,
            "analysis": question.analysis or "",
        } for question in paper.questions.all()]
        total_score = sum(item["score"] for item in questions)
        records = ClassPaperSubmission.objects.filter(
            paper=paper, user=request.user).order_by("-create_time")[:50]
        data = [{
            "id": item.id,
            "score": item.score,
            "total_score": total_score,
            "create_time": item.create_time.isoformat(),
            "answers": item.answers or {},
            "detail": item.detail or [],
        } for item in records]
        return self.success({"results": data, "questions": questions, "total": len(data)})


class ArticleLikeAPI(APIView):
    """文章点赞（切换）。"""

    @login_required
    def post(self, request):
        article = Article.objects.filter(id=to_int(request.data.get("article_id")),
                                         visible=True).first()
        if not article:
            return self.error("Article does not exist")
        like, created = ArticleLike.objects.get_or_create(article=article, user=request.user)
        if not created:
            like.delete()
            liked = False
        else:
            liked = True
        invalidate_article_cache()
        return self.success({"liked": liked,
                             "like_count": ArticleLike.objects.filter(article=article).count()})


class ArticleFavoriteAPI(APIView):
    """文章收藏（切换）。"""

    @login_required
    def post(self, request):
        article = Article.objects.filter(id=to_int(request.data.get("article_id")),
                                         visible=True).first()
        if not article:
            return self.error("Article does not exist")
        favorite, created = ArticleFavorite.objects.get_or_create(
            article=article, user=request.user)
        if not created:
            favorite.delete()
            favorited = False
        else:
            favorited = True
        invalidate_article_cache()
        return self.success({"favorited": favorited,
                             "favorite_count": ArticleFavorite.objects.filter(article=article).count()})


class ArticleCommentsAPI(APIView):
    """文章评论列表 / 发表评论。"""

    def get(self, request):
        article = Article.objects.filter(id=to_int(request.GET.get("article_id")),
                                         visible=True).first()
        if not article:
            return self.error("Article does not exist")
        comments = ArticleComment.objects.filter(article=article).select_related(
            "user").order_by("-create_time")[:200]
        data = [{
            "id": item.id,
            "username": item.user.username,
            "content": item.content,
            "create_time": item.create_time.isoformat(),
            "mine": request.user.is_authenticated and item.user_id == request.user.id,
        } for item in comments]
        return self.success({"results": data, "total": len(data)})

    @login_required
    def post(self, request):
        article = Article.objects.filter(id=to_int(request.data.get("article_id")),
                                         visible=True).first()
        if not article:
            return self.error("Article does not exist")
        content = str(request.data.get("content") or "").strip()
        if not content:
            return self.error("Comment is empty")
        comment = ArticleComment.objects.create(
            article=article, user=request.user, content=content[:2000])
        invalidate_article_cache()
        return self.success({"id": comment.id})

    @login_required
    def delete(self, request):
        comment = ArticleComment.objects.filter(id=to_int(request.GET.get("id"))).first()
        if not comment:
            return self.error("Comment does not exist")
        is_admin = (request.user.is_super_admin() or
                    request.user.admin_type in ("Admin", "Super Admin"))
        if not is_admin and comment.user_id != request.user.id:
            return self.error("No permission")
        comment.delete()
        invalidate_article_cache()
        return self.success()


class ArticleCategoryListAPI(APIView):
    """文章分类列表（公开）。"""

    def get(self, request):
        cached = cache.get("article_categories:all")
        if cached is not None:
            return self.success(cached)
        categories = ArticleCategory.objects.all()
        data = [{"id": item.id, "name": item.name} for item in categories]
        cache.set("article_categories:all", data, 60)
        return self.success(data)


class BrainGameQuestionAPI(APIView):
    """按需获取一道脑强王者题目（逐题加载，避免一次性下载全部题库）。"""

    def get(self, request):
        exclude = request.GET.get("exclude") or ""
        exclude_ids = [int(x) for x in exclude.split(",") if x.strip().isdigit()]
        qs = BrainGameQuestion.objects.filter(visible=True)
        if exclude_ids:
            qs = qs.exclude(id__in=exclude_ids)
        total = qs.count()
        if total == 0:
            return self.success({"question": None, "remaining": 0})
        item = qs.order_by("?").first()
        question = {
            "id": item.id,
            "q": item.content,
            "o": item.options or [],
            "a": item.answer or [],
            "type": item.question_type,
            "cat": item.category,
            "d": item.difficulty,
            "tip": item.tip,
        }
        return self.success({"question": question, "remaining": total})


class BrainGameStatsAPI(APIView):
    """脑强王者题库统计（首页展示用，不下载题目）。"""

    def get(self, request):
        return self.success({"total": BrainGameQuestion.objects.filter(visible=True).count()})


class ExerciseCenterOrderAPI(APIView):
    """管理员调整题单顺序（上移/下移）。"""

    @login_required
    def post(self, request):
        if not can_manage_exercise_center(request.user):
            return self.error("No permission")
        exercise = PublicExercise.objects.filter(id=request.data.get("id")).first()
        if not exercise:
            return self.error("Exercise does not exist")
        direction = request.data.get("direction")
        ids = list(PublicExercise.objects.order_by("order_index", "-create_time")
                   .values_list("id", flat=True))
        if exercise.id not in ids:
            return self.error("Exercise does not exist")
        idx = ids.index(exercise.id)
        if direction == "up" and idx > 0:
            ids[idx - 1], ids[idx] = ids[idx], ids[idx - 1]
        elif direction == "down" and idx < len(ids) - 1:
            ids[idx + 1], ids[idx] = ids[idx], ids[idx + 1]
        else:
            return self.success()
        for i, eid in enumerate(ids):
            PublicExercise.objects.filter(id=eid).update(order_index=i)
        return self.success()


class ExerciseCenterSectionOrderAPI(APIView):
    """管理员调整题单内分组顺序（上移/下移）。"""

    @login_required
    def post(self, request):
        section = PublicExerciseSection.objects.select_related("exercise").filter(
            id=request.data.get("section_id")).first()
        if not section:
            return self.error("Section does not exist")
        exercise = section.exercise
        if not (can_manage_exercise_center(request.user) or exercise.created_by_id == request.user.id):
            return self.error("No permission")
        direction = request.data.get("direction")
        ids = list(PublicExerciseSection.objects.filter(exercise=exercise)
                   .order_by("order_index", "id").values_list("id", flat=True))
        if section.id not in ids:
            return self.error("Section does not exist")
        idx = ids.index(section.id)
        if direction == "up" and idx > 0:
            ids[idx - 1], ids[idx] = ids[idx], ids[idx - 1]
        elif direction == "down" and idx < len(ids) - 1:
            ids[idx + 1], ids[idx] = ids[idx], ids[idx + 1]
        else:
            return self.success()
        for i, sid in enumerate(ids):
            PublicExerciseSection.objects.filter(id=sid).update(order_index=i)
        return self.success()


class ClassExerciseMessageAPI(APIView):
    """班级题单留言：列表 / 发布留言与回复 / 删除。留言不可修改；所有人可回复；教师可删除全部，学生仅能删除自己的。"""

    def _can_view(self, user, exercise):
        if is_teacher(user, exercise.class_info):
            return True
        if not exercise.visible:
            return False
        return get_member(user, exercise.class_info) is not None

    def _serialize(self, message, user, teacher, with_replies=False):
        data = {
            "id": message.id,
            "content": message.content,
            "username": message.user.username,
            "is_teacher": message.exercise.class_info.is_teacher(message.user),
            "is_mine": message.user_id == user.id,
            "can_manage": teacher or message.user_id == user.id,
            "parent_id": message.parent_id,
            "create_time": message.create_time.isoformat(),
        }
        if with_replies:
            data["replies"] = [
                self._serialize(reply, user, teacher)
                for reply in message.replies.all().order_by("create_time", "id")
            ]
        return data

    @login_required
    def get(self, request):
        exercise = get_exercise(request.GET.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        if not self._can_view(request.user, exercise):
            return self.error("No permission")
        teacher = is_teacher(request.user, exercise.class_info)
        qs = ClassExerciseMessage.objects.filter(exercise=exercise, parent__isnull=True).select_related(
            "user", "exercise__class_info").prefetch_related("replies__user").order_by("create_time", "id")
        data = [self._serialize(item, request.user, teacher, with_replies=True) for item in qs]
        return self.success({"results": data, "total": len(data), "can_manage_all": teacher})

    @login_required
    def post(self, request):
        exercise = get_exercise(request.data.get("exercise_id"))
        if not exercise:
            return self.error("Exercise does not exist")
        if not self._can_view(request.user, exercise):
            return self.error("No permission")
        content = str(request.data.get("content") or "").strip()
        if not content:
            return self.error("内容不能为空")
        if len(content) > 5000:
            return self.error("内容不能超过 5000 字")
        parent = None
        parent_id = request.data.get("parent_id")
        if parent_id:
            parent = ClassExerciseMessage.objects.filter(id=to_int(parent_id), exercise=exercise).first()
            if not parent:
                return self.error("被回复的留言不存在")
            if parent.parent_id:
                parent = parent.parent
        created = ClassExerciseMessage.objects.create(exercise=exercise, user=request.user, content=content, parent=parent)
        message = ClassExerciseMessage.objects.select_related("user", "exercise__class_info").get(id=created.id)
        teacher = is_teacher(request.user, exercise.class_info)
        return self.success(self._serialize(message, request.user, teacher))

    @login_required
    def put(self, request):
        return self.error("留言不可修改，只能删除")

    @login_required
    def delete(self, request):
        message = ClassExerciseMessage.objects.select_related(
            "user", "exercise__class_info").filter(id=to_int(request.GET.get("id"))).first()
        if not message:
            return self.error("留言不存在")
        exercise = message.exercise
        teacher = is_teacher(request.user, exercise.class_info)
        if not teacher and message.user_id != request.user.id:
            return self.error("无权删除他人留言")
        message.delete()
        return self.success()


class ArticlePublishAPI(APIView):
    """所有登录用户都可以发布笔记；学生发布默认仅自己可见，不能自行公开。"""

    @login_required
    def post(self, request):
        data = request.data
        title = str(data.get("title") or "").strip()
        if len(title) < 5 or len(title) > 100:
            return self.error("标题长度需为 5~100 个字")
        content = str(data.get("content") or "")
        if not content.strip():
            return self.error("内容不能为空")
        tags = normalize_article_tags(data.get("tags"), data.get("category") or "公告")
        category = tags[0]
        is_admin = request.user.is_admin_role()
        wants_public = bool(data.get("visible", True if is_admin else False))
        if is_admin:
            visible = wants_public
            pinned = bool(data.get("pinned", False))
            request_status = ""
        else:
            # 学生不能直接公开：选择公开时只创建待审核的公开申请
            visible = False
            pinned = False
            request_status = "pending" if wants_public else ""
        article = Article.objects.create(
            title=title, content=content, category=category, tags=tags,
            created_by=request.user, visible=visible, pinned=pinned,
            public_request_status=request_status,
            public_request_time=now() if request_status == "pending" else None)
        link_uploaded_images_to_article(article)
        if request_status == "pending":
            try:
                notify_article_public_request(article)
            except Exception:
                pass
        invalidate_article_cache()
        return self.success({
            "id": article.id,
            "visible": article.visible,
            "public_request_status": article.public_request_status,
        })

    @login_required
    def put(self, request):
        data = request.data
        article = Article.objects.filter(id=to_int(data.get("id"))).first()
        if not article:
            return self.error("Article does not exist")
        if article.created_by_id != request.user.id and not request.user.is_admin_role():
            return self.error("只能编辑自己的笔记")
        title = str(data.get("title") or "").strip()
        if len(title) < 5 or len(title) > 100:
            return self.error("标题长度需为 5~100 个字")
        content = str(data.get("content") or "")
        if not content.strip():
            return self.error("内容不能为空")
        old_image_paths = archive_article_image_paths(article)
        article.title = title
        article.content = content
        if "tags" in data or "category" in data:
            tags = normalize_article_tags(data.get("tags"), data.get("category") or article.category or "公告")
            article.tags = tags
            article.category = tags[0]
        # 学生编辑自己的笔记不能借机修改公开/置顶状态，公开仍需管理员审核
        if request.user.is_admin_role():
            if "pinned" in data:
                article.pinned = bool(data.get("pinned"))
            if "visible" in data:
                article.visible = bool(data.get("visible"))
        article.save()
        link_uploaded_images_to_article(article)
        cleanup_removed_article_images(old_image_paths, article)
        invalidate_article_cache()
        return self.success({
            "id": article.id,
            "visible": article.visible,
            "public_request_status": article.public_request_status,
        })


class ArticlePublicRequestAPI(APIView):
    """作者为自己的未公开笔记申请公开，需管理员审核通过。"""

    @login_required
    def post(self, request):
        article_id = to_int(request.data.get("article_id") or request.data.get("id"))
        article = Article.objects.filter(id=article_id).first()
        if not article:
            return self.error("Article does not exist")
        if article.created_by_id != request.user.id:
            return self.error("只能为自己的笔记申请公开")
        if article.visible:
            return self.error("该笔记已经公开，无需申请")
        if article.public_request_status == "pending":
            return self.error("公开申请正在审核中，请耐心等待")
        article.public_request_status = "pending"
        article.public_request_time = now()
        article.public_review_time = None
        article.public_reject_reason = ""
        article.save(update_fields=["public_request_status", "public_request_time", "public_review_time", "public_reject_reason"])
        try:
            notify_article_public_request(article)
        except Exception:
            pass
        invalidate_article_cache()
        return self.success({"id": article.id, "public_request_status": article.public_request_status})
