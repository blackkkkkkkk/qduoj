import io

import xlsxwriter
from django.http import HttpResponse
from django.utils.timezone import now
from django.core.cache import cache

from problem.models import Problem
from utils.api import APIView, validate_serializer
from utils.constants import CacheKey, CONTEST_PASSWORD_SESSION_KEY
from utils.shortcuts import datetime2str, check_is_id
from account.models import AdminType, User
from account.decorators import login_required, check_contest_permission, check_contest_password

from utils.constants import ContestRuleType, ContestStatus
from class_group.models import ClassPaperSubmission
from ..models import ContestAnnouncement, Contest, OIContestRank, ACMContestRank
from ..serializers import ContestAnnouncementSerializer
from ..serializers import ContestSerializer, ContestPasswordVerifySerializer
from ..serializers import OIContestRankSerializer, ACMContestRankSerializer


class ContestAnnouncementListAPI(APIView):
    @check_contest_permission(check_type="announcements")
    def get(self, request):
        contest_id = request.GET.get("contest_id")
        if not contest_id:
            return self.error("Invalid parameter, contest_id is required")
        data = ContestAnnouncement.objects.select_related("created_by").filter(contest_id=contest_id, visible=True)
        max_id = request.GET.get("max_id")
        if max_id:
            data = data.filter(id__gt=max_id)
        return self.success(ContestAnnouncementSerializer(data, many=True).data)


class ContestAPI(APIView):
    def get(self, request):
        id = request.GET.get("id")
        if not id or not check_is_id(id):
            return self.error("Invalid parameter, id is required")
        try:
            contest = Contest.objects.get(id=id, visible=True)
        except Contest.DoesNotExist:
            return self.error("Contest does not exist")
        data = ContestSerializer(contest).data
        data["now"] = datetime2str(now())
        data["papers"] = [
            {
                "id": link.paper_id,
                "title": link.paper.title,
                "question_count": link.paper.questions.count(),
                "total_score": sum(item.score for item in link.paper.questions.all()),
            }
            for link in contest.contest_papers.select_related("paper")
            if link.paper.visible
        ]
        return self.success(data)


class ContestListAPI(APIView):
    def get(self, request):
        contests = Contest.objects.select_related("created_by").filter(visible=True)
        keyword = request.GET.get("keyword")
        rule_type = request.GET.get("rule_type")
        status = request.GET.get("status")
        if keyword:
            contests = contests.filter(title__contains=keyword)
        if rule_type:
            contests = contests.filter(rule_type=rule_type)
        if status:
            cur = now()
            if status == ContestStatus.CONTEST_NOT_START:
                contests = contests.filter(start_time__gt=cur)
            elif status == ContestStatus.CONTEST_ENDED:
                contests = contests.filter(end_time__lt=cur)
            else:
                contests = contests.filter(start_time__lte=cur, end_time__gte=cur)
        return self.success(self.paginate_data(request, contests, ContestSerializer))


class ContestPasswordVerifyAPI(APIView):
    @validate_serializer(ContestPasswordVerifySerializer)
    @login_required
    def post(self, request):
        data = request.data
        try:
            contest = Contest.objects.get(id=data["contest_id"], visible=True, password__isnull=False)
        except Contest.DoesNotExist:
            return self.error("Contest does not exist")
        if not check_contest_password(data["password"], contest.password):
            return self.error("Wrong password or password expired")

        # password verify OK.
        if CONTEST_PASSWORD_SESSION_KEY not in request.session:
            request.session[CONTEST_PASSWORD_SESSION_KEY] = {}
        request.session[CONTEST_PASSWORD_SESSION_KEY][contest.id] = data["password"]
        # https://docs.djangoproject.com/en/dev/topics/http/sessions/#when-sessions-are-saved
        request.session.modified = True
        return self.success(True)


class ContestAccessAPI(APIView):
    @login_required
    def get(self, request):
        contest_id = request.GET.get("contest_id")
        if not contest_id:
            return self.error()
        try:
            contest = Contest.objects.get(id=contest_id, visible=True, password__isnull=False)
        except Contest.DoesNotExist:
            return self.error("Contest does not exist")
        session_pass = request.session.get(CONTEST_PASSWORD_SESSION_KEY, {}).get(contest.id)
        return self.success({"access": check_contest_password(session_pass, contest.password)})


class ContestRankAPI(APIView):
    def get_rank(self):
        if self.contest.rule_type == ContestRuleType.ACM:
            return ACMContestRank.objects.filter(contest=self.contest,
                                                 user__admin_type=AdminType.REGULAR_USER,
                                                 user__is_disabled=False).\
                select_related("user").order_by("-accepted_number", "total_time")
        else:
            return OIContestRank.objects.filter(contest=self.contest,
                                                user__admin_type=AdminType.REGULAR_USER,
                                                user__is_disabled=False). \
                select_related("user").order_by("-total_score")

    def column_string(self, n):
        string = ""
        while n > 0:
            n, remainder = divmod(n - 1, 26)
            string = chr(65 + remainder) + string
        return string

    @check_contest_permission(check_type="ranks")
    def get(self, request):
        download_csv = request.GET.get("download_csv")
        force_refresh = request.GET.get("force_refresh")
        is_contest_admin = request.user.is_authenticated and request.user.is_contest_admin(self.contest)
        if self.contest.rule_type == ContestRuleType.OI:
            serializer = OIContestRankSerializer
        else:
            serializer = ACMContestRankSerializer

        # 比赛试卷成绩（每学生每试卷取最高分）
        paper_scores = {}
        for row in ClassPaperSubmission.objects.filter(contest=self.contest):
            key = (row.user_id, row.paper_id)
            if row.score > paper_scores.get(key, -1):
                paper_scores[key] = row.score
        per_user_papers = {}
        for (user_id, paper_id), score in paper_scores.items():
            entry = per_user_papers.setdefault(user_id, {"total": 0, "papers": {}})
            entry["total"] += score
            entry["papers"][str(paper_id)] = score

        if force_refresh == "1" and is_contest_admin:
            qs = self.get_rank()
        else:
            cache_key = f"{CacheKey.contest_rank_cache}:{self.contest.id}"
            qs = cache.get(cache_key)
            if not qs:
                qs = self.get_rank()
                cache.set(cache_key, qs)

        if download_csv:
            data = serializer(qs, many=True, is_contest_admin=is_contest_admin).data
            for item in data:
                item["paper_score"] = per_user_papers.get(
                    item["user"]["id"], {}).get("total", 0)
            existing_ids = {item["user"]["id"] for item in data}
            for user_id, entry in per_user_papers.items():
                if user_id in existing_ids:
                    continue
                user = User.objects.filter(id=user_id).first()
                if not user or user.admin_type != AdminType.REGULAR_USER or user.is_disabled:
                    continue
                try:
                    real_name = user.userprofile.real_name or ""
                except Exception:  # noqa: BLE001
                    real_name = ""
                data.append({
                    "user": {"id": user.id, "username": user.username,
                             "real_name": real_name},
                    "accepted_number": 0, "submission_number": 0,
                    "total_time": 0, "total_score": entry["total"],
                    "paper_score": entry["total"], "submission_info": {},
                })
            if self.contest.rule_type == ContestRuleType.OI:
                data = sorted(data, key=lambda x: -(x["total_score"] + x["paper_score"]))
            contest_problems = Problem.objects.filter(contest=self.contest, visible=True).order_by("_id")
            problem_ids = [item.id for item in contest_problems]

            f = io.BytesIO()
            workbook = xlsxwriter.Workbook(f)
            worksheet = workbook.add_worksheet()
            worksheet.write("A1", "User ID")
            worksheet.write("B1", "Username")
            worksheet.write("C1", "Real Name")
            if self.contest.rule_type == ContestRuleType.OI:
                worksheet.write("D1", "总成绩")
                worksheet.write("E1", "试卷分")
                for item in range(contest_problems.count()):
                    worksheet.write(self.column_string(6 + item) + "1", f"{contest_problems[item].title}")
                for index, item in enumerate(data):
                    worksheet.write_string(index + 1, 0, str(item["user"]["id"]))
                    worksheet.write_string(index + 1, 1, item["user"]["username"])
                    worksheet.write_string(index + 1, 2, item["user"]["real_name"] or "")
                    paper_score = item.get("paper_score", 0)
                    worksheet.write_string(index + 1, 3, str(item["total_score"] + paper_score))
                    worksheet.write_string(index + 1, 4, str(paper_score))
                    for k, v in item["submission_info"].items():
                        worksheet.write_string(index + 1, 5 + problem_ids.index(int(k)), str(v))
            else:
                worksheet.write("D1", "AC")
                worksheet.write("E1", "Total Submission")
                worksheet.write("F1", "Total Time")
                worksheet.write("G1", "试卷分")
                for item in range(contest_problems.count()):
                    worksheet.write(self.column_string(8 + item) + "1", f"{contest_problems[item].title}")

                for index, item in enumerate(data):
                    worksheet.write_string(index + 1, 0, str(item["user"]["id"]))
                    worksheet.write_string(index + 1, 1, item["user"]["username"])
                    worksheet.write_string(index + 1, 2, item["user"]["real_name"] or "")
                    worksheet.write_string(index + 1, 3, str(item["accepted_number"]))
                    worksheet.write_string(index + 1, 4, str(item["submission_number"]))
                    worksheet.write_string(index + 1, 5, str(item["total_time"]))
                    worksheet.write_string(index + 1, 6, str(item.get("paper_score", 0)))
                    for k, v in item["submission_info"].items():
                        worksheet.write_string(index + 1, 7 + problem_ids.index(int(k)), str(v["is_ac"]))

            workbook.close()
            f.seek(0)
            response = HttpResponse(f.read())
            response["Content-Disposition"] = f"attachment; filename=content-{self.contest.id}-rank.xlsx"
            response["Content-Type"] = "application/xlsx"
            return response

        page_qs = self.paginate_data(request, qs)
        page_qs["results"] = serializer(page_qs["results"], many=True, is_contest_admin=is_contest_admin).data
        for item in page_qs["results"]:
            item["paper_score"] = per_user_papers.get(
                item["user"]["id"], {}).get("total", 0)
            if self.contest.rule_type == ContestRuleType.OI:
                item["total_score"] = item["total_score"] + item["paper_score"]
        # 只交了试卷、没有题目提交的学生也加入排名（OI/ACM 通用）
        existing_ids = {item["user"]["id"] for item in page_qs["results"]}
        for user_id, entry in per_user_papers.items():
            if user_id in existing_ids:
                continue
            user = User.objects.filter(id=user_id).first()
            if not user or user.admin_type != AdminType.REGULAR_USER or user.is_disabled:
                continue
            try:
                real_name = user.userprofile.real_name or ""
            except Exception:  # noqa: BLE001
                real_name = ""
            page_qs["results"].append({
                "user": {"id": user.id, "username": user.username,
                         "real_name": real_name},
                "accepted_number": 0,
                "submission_number": 0,
                "total_time": 0,
                "total_score": entry["total"],
                "paper_score": entry["total"],
                "submission_info": {},
                "rank": 0,
            })
        if self.contest.rule_type == ContestRuleType.OI:
            page_qs["results"].sort(key=lambda x: -x["total_score"])
        for index, item in enumerate(page_qs["results"], 1):
            item["rank"] = index
        return self.success(page_qs)
