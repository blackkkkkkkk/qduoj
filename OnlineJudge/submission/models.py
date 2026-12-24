from django.db import models

from utils.constants import ContestStatus
from utils.models import JSONField
from problem.models import Problem
from contest.models import Contest

from utils.shortcuts import rand_str


class JudgeStatus:
    COMPILE_ERROR = -2
    WRONG_ANSWER = -1
    ACCEPTED = 0
    CPU_TIME_LIMIT_EXCEEDED = 1
    REAL_TIME_LIMIT_EXCEEDED = 2
    MEMORY_LIMIT_EXCEEDED = 3
    RUNTIME_ERROR = 4
    SYSTEM_ERROR = 5
    PENDING = 6
    JUDGING = 7
    PARTIALLY_ACCEPTED = 8


class Submission(models.Model):
    id = models.TextField(default=rand_str, primary_key=True, db_index=True)
    contest = models.ForeignKey(Contest, null=True, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)
    user_id = models.IntegerField(db_index=True)
    username = models.TextField()
    code = models.TextField()
    result = models.IntegerField(db_index=True, default=JudgeStatus.PENDING)
    # 从JudgeServer返回的判题详情
    info = JSONField(default=dict)
    language = models.TextField()
    shared = models.BooleanField(default=False)
    # 存储该提交所用时间和内存值，方便提交列表显示
    # {time_cost: "", memory_cost: "", err_info: "", score: 0}
    statistic_info = JSONField(default=dict)
    ip = models.TextField(null=True)
    # 比赛模式（CSP 文件 IO）：覆盖题目默认 io_mode，例如 Z1012.in / Z1012.out
    io_mode_override = JSONField(null=True, default=None)
    # 来自哪个班级题单（只有题单内提交才计入题单状态；全局提交为 None）
    exercise_id = models.IntegerField(null=True, db_index=True)
    # 本题首次通过时奖励的金币
    coin_reward = models.IntegerField(default=0)

    def check_user_permission(self, user, check_share=True):
        if self.user_id == user.id or user.is_super_admin() or user.can_mgmt_all_problem() or self.problem.created_by_id == user.id:
            return True

        if check_share:
            if self.contest and self.contest.status != ContestStatus.CONTEST_ENDED:
                return False
            if self.problem.share_submission or self.shared:
                return True
        return False

    class Meta:
        db_table = "submission"
        ordering = ("-create_time",)

    def __str__(self):
        return self.id


class AIDiagnosis(models.Model):
    """提交详情页的 AI 错误诊断记录。"""
    submission = models.ForeignKey(Submission, related_name="ai_diagnoses", on_delete=models.CASCADE)
    user = models.ForeignKey("account.User", related_name="ai_diagnoses", on_delete=models.CASCADE)
    model = models.CharField(max_length=64, default="Pro")
    thinking = models.BooleanField(default=False)
    feedback = models.CharField(max_length=32, default="", blank=True)
    cost = models.FloatField(default=0)
    source = models.CharField(max_length=16, default="local")
    content = models.TextField(default="")
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "submission_ai_diagnosis"
        ordering = ("-create_time", "-id")
