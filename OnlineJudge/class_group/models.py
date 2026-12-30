from django.db import models
from django.db.models import JSONField
from django.db.models.signals import post_delete, pre_delete
from django.dispatch import receiver
from django.utils.timezone import now

from account.models import User
from problem.models import Problem
from utils.constants import ContestRuleType
from utils.models import RichTextField, MarkdownRichTextField


class ClassMemberRole:
    TEACHER = "teacher"
    STUDENT = "student"


class ExerciseStatus:
    NOT_START = "not_start"
    UNDERWAY = "underway"
    ENDED = "ended"


class ClassInfo(models.Model):
    name = models.TextField()
    description = RichTextField(default="")
    # null / blank 表示不需要密码即可加入
    join_password = models.TextField(null=True, blank=True)
    # 是否在"班级广场"里公开展示
    visible = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)
    last_update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "class_info"
        ordering = ("-create_time",)

    def is_teacher(self, user):
        if not user.is_authenticated:
            return False
        if user.is_super_admin() or self.created_by_id == user.id:
            return True
        return self.members.filter(user_id=user.id, role=ClassMemberRole.TEACHER).exists()

    def has_password(self):
        return bool(self.join_password)


class ClassMember(models.Model):
    class_info = models.ForeignKey(ClassInfo, related_name="members", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="class_memberships", on_delete=models.CASCADE)
    role = models.TextField(default=ClassMemberRole.STUDENT)
    join_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "class_member"
        unique_together = (("class_info", "user"),)
        ordering = ("role", "join_time")

    @property
    def is_teacher(self):
        return self.role == ClassMemberRole.TEACHER or self.class_info.created_by_id == self.user_id


class ClassExercise(models.Model):
    class_info = models.ForeignKey(ClassInfo, related_name="exercises", on_delete=models.CASCADE)
    title = models.TextField()
    description = RichTextField(default="")
    rule_type = models.TextField(default=ContestRuleType.ACM)
    # normal = 逐题提交；contest = CSP 风格比赛模式（上传压缩包）
    exercise_mode = models.TextField(default="normal")
    start_time = models.DateTimeField()
    # null 表示长期开放
    end_time = models.DateTimeField(null=True, blank=True)
    # false = 草稿，仅教师可见
    visible = models.BooleanField(default=False)
    real_time_rank = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)
    last_update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "class_exercise"
        ordering = ("-start_time", "-id")

    @property
    def status(self):
        cur = now()
        if cur < self.start_time:
            return ExerciseStatus.NOT_START
        if self.end_time and cur > self.end_time:
            return ExerciseStatus.ENDED
        return ExerciseStatus.UNDERWAY


class ClassExerciseProblem(models.Model):
    exercise = models.ForeignKey(ClassExercise, related_name="exercise_problems", on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, related_name="class_exercise_links", on_delete=models.CASCADE)
    order_index = models.IntegerField(default=0)
    score = models.IntegerField(default=100)
    # 对拍模式（捆绑测试点）：bundles 形如 [{"cases": ["1", "2"], "score": 30}]
    bundle_mode = models.BooleanField(default=False)
    bundles = JSONField(default=list)

    class Meta:
        db_table = "class_exercise_problem"
        unique_together = (("exercise", "problem"),)
        ordering = ("order_index", "id")


class ClassInvitationStatus:
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class ClassInvitation(models.Model):
    """教师发出的班级邀请，需要学生同意后才会成为班级成员。"""
    class_info = models.ForeignKey(ClassInfo, related_name="invitations", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="class_invitations", on_delete=models.CASCADE)
    invited_by = models.ForeignKey(User, related_name="sent_class_invitations", on_delete=models.CASCADE)
    status = models.TextField(default=ClassInvitationStatus.PENDING)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "class_invitation"
        unique_together = (("class_info", "user"),)
        ordering = ("-create_time",)


class PaperQuestionType:
    SINGLE = "single"        # 单选
    MULTIPLE = "multiple"    # 多选
    JUDGE = "judge"          # 判断
    FILL = "fill"            # 填空


PAPER_QUESTION_TYPES = (
    PaperQuestionType.SINGLE,
    PaperQuestionType.MULTIPLE,
    PaperQuestionType.JUDGE,
    PaperQuestionType.FILL,
)


class PaperCategory(models.Model):
    name = models.TextField()
    order_index = models.IntegerField(default=0)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "paper_category"
        ordering = ("order_index", "id")


class ClassPaper(models.Model):
    """试卷：class_info 为空表示全局试卷库（管理员后台导入），否则属于某个班级。"""
    class_info = models.ForeignKey(ClassInfo, related_name="papers", null=True, blank=True,
                                   on_delete=models.CASCADE)
    category = models.ForeignKey(PaperCategory, related_name="papers", null=True, blank=True,
                                 on_delete=models.SET_NULL)
    title = models.TextField()
    description = RichTextField(default="")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    # 答题限时（分钟），0 表示不限时
    duration = models.IntegerField(default=0)
    visible = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)
    last_update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "class_paper"
        ordering = ("-start_time", "-id")

    @property
    def status(self):
        cur = now()
        if cur < self.start_time:
            return ExerciseStatus.NOT_START
        if self.end_time and cur > self.end_time:
            return ExerciseStatus.ENDED
        return ExerciseStatus.UNDERWAY


class ClassPaperQuestion(models.Model):
    paper = models.ForeignKey(ClassPaper, related_name="questions", on_delete=models.CASCADE)
    question_type = models.TextField(default=PaperQuestionType.SINGLE)
    content = models.TextField()
    # [{"key": "A", "text": "..."}]，判断题为空列表，前端固定显示正确/错误
    options = JSONField(default=list)
    # single: "A" / multiple: ["A", "C"] / judge: true / fill: ["答案1", "答案2"]
    answer = JSONField(default=list)
    score = models.IntegerField(default=5)
    analysis = models.TextField(default="", blank=True)
    order_index = models.IntegerField(default=0)

    class Meta:
        db_table = "class_paper_question"
        ordering = ("order_index", "id")


class ClassPaperSubmission(models.Model):
    paper = models.ForeignKey(ClassPaper, related_name="submissions", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="paper_submissions", on_delete=models.CASCADE)
    answers = JSONField(default=dict)
    score = models.IntegerField(default=0)
    detail = JSONField(default=list)
    # 比赛模式：提交后锁定；教师解锁后学生可重新提交
    unlocked = models.BooleanField(default=False)
    # 比赛模式下的提交关联到比赛（用于比赛排名/提交记录过滤）
    contest = models.ForeignKey("contest.Contest", related_name="paper_submissions",
                                null=True, blank=True, on_delete=models.SET_NULL)
    # 考试模式下的提交关联到考试
    exam = models.ForeignKey("Exam", related_name="paper_submissions",
                             null=True, blank=True, on_delete=models.SET_NULL)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "class_paper_submission"
        ordering = ("-create_time",)
        indexes = [
            models.Index(fields=["paper_id", "user_id"], name="idx_cps_paper_user"),
            models.Index(fields=["contest_id"], name="idx_cps_contest"),
            models.Index(fields=["exam_id"], name="idx_cps_exam"),
        ]


class ClassExercisePaper(models.Model):
    """班级题单里挂载的试卷（全局试卷库或班级自己创建的试卷）。"""
    exercise = models.ForeignKey(ClassExercise, related_name="exercise_papers", on_delete=models.CASCADE)
    paper = models.ForeignKey(ClassPaper, related_name="exercise_links", on_delete=models.CASCADE)
    order_index = models.IntegerField(default=0)

    class Meta:
        db_table = "class_exercise_paper"
        unique_together = (("exercise", "paper"),)
        ordering = ("order_index", "id")


class ClassPackageSubmission(models.Model):
    """比赛模式下学生上传的压缩包提交（CSP 第二轮风格）。"""
    exercise = models.ForeignKey(ClassExercise, related_name="package_submissions",
                                 on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file_name = models.TextField(default="")
    # 上传的压缩包在服务器上的路径（用于教师下载与删除）
    file_path = models.TextField(default="")
    # pending = 待教师测评，grading = 测评中，finished = 已测评
    status = models.TextField(default="pending")
    # 待测评的源文件：[{"problem_id": 1, "problem__id": "Z1015", "filename": "Z1015.cpp", "language": "C++"}]
    sources = JSONField(default=list)
    # [{"problem_id": 1, "submission_id": "xxx", "filename": "Z1012.cpp", "language": "C++"}]
    submissions = JSONField(default=list)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "class_package_submission"
        ordering = ("-create_time",)


class ExerciseCenterCategory:
    OFFICIAL = "official"
    TEACHER = "teacher"


class PublicExercise(models.Model):
    """全局题单（题单中心）：管理员创建，官方/老师推荐，公开或私有。"""
    title = models.TextField()
    description = RichTextField(default="")
    category = models.TextField(default=ExerciseCenterCategory.OFFICIAL)
    visible = models.BooleanField(default=True)
    order_index = models.IntegerField(default=0)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)
    last_update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "public_exercise"
        ordering = ("order_index", "-create_time")


class PublicExerciseSection(models.Model):
    """题单内的分组（如“1.双分支”“2.多分支”）。"""
    exercise = models.ForeignKey(PublicExercise, related_name="sections",
                                 on_delete=models.CASCADE)
    name = models.TextField()
    order_index = models.IntegerField(default=0)

    class Meta:
        db_table = "public_exercise_section"
        ordering = ("order_index", "id")


class PublicExerciseProblem(models.Model):
    exercise = models.ForeignKey(PublicExercise, related_name="problems",
                                 on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    section = models.ForeignKey(PublicExerciseSection, null=True, blank=True,
                                related_name="problems", on_delete=models.SET_NULL)
    order_index = models.IntegerField(default=0)
    score = models.IntegerField(default=100)

    class Meta:
        db_table = "public_exercise_problem"
        unique_together = (("exercise", "problem"),)
        ordering = ("order_index", "id")


class BrainGameQuestion(models.Model):
    """脑强王者题库（支持单选/多选）。"""
    question_type = models.TextField(default="single")  # single / multiple
    content = models.TextField()
    options = JSONField(default=list)   # ["选项1", "选项2", ...]
    answer = JSONField(default=list)    # 单选 [0]；多选 [0, 2]
    category = models.TextField(default="")
    difficulty = models.TextField(default="简单")
    tip = models.TextField(default="")
    order_index = models.IntegerField(default=0)
    visible = models.BooleanField(default=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "brain_game_question"
        ordering = ("order_index", "id")


class BrainGameScore(models.Model):
    """脑强王者排行榜（全站统一）。"""
    # 每局唯一 ID：防止同一局成绩重复提交
    game_id = models.TextField(default="", db_index=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="brain_game_scores")
    nickname = models.TextField()
    score = models.IntegerField(default=0)
    right_count = models.IntegerField(default=0)
    wrong_count = models.IntegerField(default=0)
    rank_name = models.TextField(default="")
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "brain_game_score"
        ordering = ("-score", "create_time")
        indexes = [
            models.Index(fields=["-score"], name="idx_bgs_score"),
        ]


class Article(models.Model):
    """文章中心：公告 / 教程 / 经验分享。"""
    title = models.TextField()
    content = MarkdownRichTextField()
    category = models.TextField(default="公告")  # 公告 / 教程 / 经验分享
    # 多标签：文章可同时属于多个标签（category 保留为首标签，兼容旧逻辑）
    tags = JSONField(default=list)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE,
                                   related_name="articles")
    visible = models.BooleanField(default=True)
    pinned = models.BooleanField(default=False)
    # 学生笔记公开申请："" 未申请 / "pending" 待审核 / "approved" 已通过 / "rejected" 已拒绝
    public_request_status = models.CharField(max_length=16, default="")
    public_request_time = models.DateTimeField(null=True, blank=True)
    public_review_time = models.DateTimeField(null=True, blank=True)
    public_reject_reason = models.TextField(default="", blank=True)
    create_time = models.DateTimeField(auto_now_add=True)
    last_update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "article"
        ordering = ("-pinned", "-create_time")
        indexes = [
            models.Index(fields=["-create_time"], name="idx_article_ctime"),
            models.Index(fields=["category"], name="idx_article_cat"),
            models.Index(fields=["visible"], name="idx_article_vis"),
        ]


class ArticleImage(models.Model):
    """文章编辑器上传的图片：记录上传者及所属文章，删除文章时据此清理文件。"""
    article = models.ForeignKey(Article, null=True, blank=True, on_delete=models.CASCADE,
                                related_name="uploaded_images")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE,
                                    related_name="article_uploaded_images")
    file_path = models.CharField(max_length=255, unique=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "article_image"
        ordering = ("-create_time",)


class Exam(models.Model):
    """考试中心：限时考试（关联试卷）。"""
    title = models.TextField()
    description = RichTextField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    duration = models.IntegerField(default=0)  # 分钟；0 表示仅按起止时间
    visible = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE,
                                   related_name="exams")
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "exam"
        ordering = ("-create_time",)


class ExamPaper(models.Model):
    """考试-试卷关联。"""
    exam = models.ForeignKey(Exam, related_name="exam_papers",
                             on_delete=models.CASCADE)
    paper = models.ForeignKey(ClassPaper, related_name="exam_links",
                              on_delete=models.CASCADE)
    order_index = models.IntegerField(default=0)

    class Meta:
        db_table = "exam_paper"
        ordering = ("order_index", "id")


class ArticleLike(models.Model):
    """文章点赞。"""
    article = models.ForeignKey(Article, related_name="likes", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="article_likes")
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "article_like"
        unique_together = (("article", "user"),)


class ArticleFavorite(models.Model):
    """文章收藏。"""
    article = models.ForeignKey(Article, related_name="favorites", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="article_favorites")
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "article_favorite"
        unique_together = (("article", "user"),)


class ArticleComment(models.Model):
    """文章评论。"""
    article = models.ForeignKey(Article, related_name="comments", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="article_comments")
    content = models.TextField()
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "article_comment"
        ordering = ("create_time",)


class ArticleCategory(models.Model):
    """文章分类（可管理）。"""
    name = models.TextField(unique=True)
    order_index = models.IntegerField(default=0)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "article_category"
        ordering = ("order_index", "id")


class ClassExerciseMessage(models.Model):
    """班级题单留言/回复：留言不可修改；所有人可回复；教师可删除全部，学生只能删除自己的。"""
    exercise = models.ForeignKey(ClassExercise, related_name="messages", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="class_exercise_messages", on_delete=models.CASCADE)
    parent = models.ForeignKey("self", null=True, blank=True, related_name="replies", on_delete=models.CASCADE)
    content = models.TextField()
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "class_exercise_message"
        ordering = ("create_time", "id")


@receiver(pre_delete, sender=Article)
def archive_article_delete_state(sender, instance, **kwargs):
    from .article_images import archive_article_image_paths

    instance._article_image_cleanup_paths = archive_article_image_paths(instance)
    instance._article_image_cleanup_id = instance.pk
    review_snapshot = None
    if instance.public_request_status == "pending":
        review_snapshot = {
            "article_id": instance.pk,
            "username": instance.created_by.username,
            "title": instance.title,
        }
    instance._article_public_review_snapshot = review_snapshot


@receiver(post_delete, sender=Article)
def finalize_article_delete(sender, instance, **kwargs):
    from .article_images import cleanup_deleted_article_images
    from django.db import transaction

    paths = getattr(instance, "_article_image_cleanup_paths", [])
    article_id = getattr(instance, "_article_image_cleanup_id", None)
    review_snapshot = getattr(instance, "_article_public_review_snapshot", None)
    if not paths and not review_snapshot:
        return

    def cleanup():
        if paths:
            cleanup_deleted_article_images(paths, article_id)
        if review_snapshot:
            from account.notifications import withdraw_article_public_request
            withdraw_article_public_request(**review_snapshot)

    transaction.on_commit(cleanup)
