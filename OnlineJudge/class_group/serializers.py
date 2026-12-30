from rest_framework import serializers

from problem.models import Problem
from utils.api import UsernameSerializer
from utils.constants import ContestRuleType

from .models import (ClassInfo,
    ClassExercise,
    ClassExerciseProblem,
    ClassMemberRole,
    ExerciseStatus,
    ClassInvitation,
    ClassPaper,
    ClassPaperQuestion,
    ClassPaperSubmission,
    PaperQuestionType,
    PAPER_QUESTION_TYPES,
    PaperCategory,
    Article,
    Exam)


class ClassListSerializer(serializers.ModelSerializer):
    created_by = UsernameSerializer()
    has_password = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    exercise_count = serializers.SerializerMethodField()
    my_role = serializers.SerializerMethodField()

    class Meta:
        model = ClassInfo
        fields = ("id", "name", "description", "visible", "has_password",
                  "created_by", "create_time", "last_update_time",
                  "member_count", "exercise_count", "my_role")

    def get_has_password(self, obj):
        return obj.has_password()

    def get_member_count(self, obj):
        return obj.members.count()

    def get_exercise_count(self, obj):
        return obj.exercises.count()

    def get_my_role(self, obj):
        user = self.context.get("user")
        if not user or not user.is_authenticated:
            return None
        member = obj.members.filter(user=user).first()
        return member.role if member else ("teacher" if obj.created_by_id == user.id else None)


class ClassDetailSerializer(ClassListSerializer):
    class Meta(ClassListSerializer.Meta):
        fields = ClassListSerializer.Meta.fields + ("join_password",)


class ClassMemberSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(source="user.id")
    username = serializers.CharField(source="user.username")
    real_name = serializers.SerializerMethodField()
    role = serializers.CharField()
    is_teacher = serializers.BooleanField()
    join_time = serializers.DateTimeField()
    can_publish_solution = serializers.SerializerMethodField()

    def get_real_name(self, obj):
        return obj.user.userprofile.real_name or ""

    def get_can_publish_solution(self, obj):
        try:
            return obj.user.userprofile.can_publish_solution
        except Exception:
            return False


class ExerciseListSerializer(serializers.ModelSerializer):
    created_by = UsernameSerializer()
    status = serializers.ReadOnlyField()
    problem_count = serializers.SerializerMethodField()

    class Meta:
        model = ClassExercise
        fields = ("id", "title", "description", "rule_type", "exercise_mode",
                  "start_time", "end_time", "visible", "real_time_rank", "status",
                  "created_by", "create_time", "last_update_time", "problem_count")

    def get_problem_count(self, obj):
        return obj.exercise_problems.count()


class ExerciseDetailSerializer(ExerciseListSerializer):
    class Meta(ExerciseListSerializer.Meta):
        fields = ExerciseListSerializer.Meta.fields + ("class_info",)


class ExerciseProblemSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="problem_id")
    _id = serializers.CharField(source="problem._id")
    title = serializers.CharField(source="problem.title")
    difficulty = serializers.CharField(source="problem.difficulty")

    class Meta:
        model = ClassExerciseProblem
        fields = ("id", "_id", "title", "difficulty", "score", "order_index")


class ProblemSelectorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Problem
        fields = ("id", "_id", "title", "difficulty", "submission_number", "accepted_number")


class CreateClassSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=64)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    join_password = serializers.CharField(required=False, allow_blank=True, allow_null=True,
                                          max_length=64, default=None)
    visible = serializers.BooleanField(required=False, default=True)


class EditClassSerializer(CreateClassSerializer):
    id = serializers.IntegerField()


class JoinClassSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    password = serializers.CharField(required=False, allow_blank=True, default="")


class AddClassMemberSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    usernames = serializers.ListField(child=serializers.CharField(max_length=32), allow_empty=False)


class EditClassMemberSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    user_id = serializers.IntegerField()
    role = serializers.ChoiceField(choices=[ClassMemberRole.TEACHER, ClassMemberRole.STUDENT])


class RemoveClassMemberSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    user_id = serializers.IntegerField()


class MemberSolutionPermissionSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    user_id = serializers.IntegerField()
    allowed = serializers.BooleanField()


class CreateExerciseSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    title = serializers.CharField(max_length=128)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    rule_type = serializers.ChoiceField(choices=[ContestRuleType.ACM, ContestRuleType.OI],
                                        default=ContestRuleType.ACM)
    exercise_mode = serializers.ChoiceField(choices=["normal", "contest"], default="normal")
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField(required=False, allow_null=True, default=None)
    visible = serializers.BooleanField(required=False, default=False)
    real_time_rank = serializers.BooleanField(required=False, default=True)


class EditExerciseSerializer(CreateExerciseSerializer):
    id = serializers.IntegerField()
    class_id = serializers.IntegerField(required=False)


class AddExerciseProblemSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    problem_id = serializers.IntegerField()
    score = serializers.IntegerField(min_value=0, max_value=1000, default=100)


class UpdateExerciseProblemsSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    problems = serializers.ListField(child=serializers.DictField(), allow_empty=True)


class RemoveExerciseProblemSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    problem_id = serializers.IntegerField()


class ClassInvitationSerializer(serializers.ModelSerializer):
    class_id = serializers.IntegerField(source="class_info.id")
    class_name = serializers.CharField(source="class_info.name")
    user_id = serializers.IntegerField(source="user.id")
    username = serializers.CharField(source="user.username")
    real_name = serializers.SerializerMethodField()
    invited_by = serializers.CharField(source="invited_by.username")
    status = serializers.CharField()

    class Meta:
        model = ClassInvitation
        fields = ("id", "class_id", "class_name", "user_id", "username", "real_name",
                  "invited_by", "status", "create_time")

    def get_real_name(self, obj):
        try:
            return obj.user.userprofile.real_name or ""
        except Exception:
            return ""


class InvitationActionSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class PaperListSerializer(serializers.ModelSerializer):
    created_by = UsernameSerializer()
    status = serializers.ReadOnlyField()
    question_count = serializers.SerializerMethodField()
    total_score = serializers.SerializerMethodField()
    category_id = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()

    class Meta:
        model = ClassPaper
        fields = ("id", "title", "description", "visible", "start_time", "end_time",
                  "duration", "status", "created_by", "create_time", "last_update_time",
                  "question_count", "total_score", "category_id", "category_name")

    def get_question_count(self, obj):
        return len(obj.questions.all())

    def get_total_score(self, obj):
        return sum(item.score for item in obj.questions.all())

    def get_category_id(self, obj):
        return obj.category_id

    def get_category_name(self, obj):
        return obj.category.name if obj.category else ""


class PaperQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassPaperQuestion
        fields = ("id", "question_type", "content", "options", "answer",
                  "score", "analysis", "order_index")


class PaperStudentQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassPaperQuestion
        fields = ("id", "question_type", "content", "options", "score", "order_index")


class PaperSubmissionSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id")
    username = serializers.CharField(source="user.username")
    real_name = serializers.SerializerMethodField()

    class Meta:
        model = ClassPaperSubmission
        fields = ("id", "user_id", "username", "real_name", "score", "create_time")

    def get_real_name(self, obj):
        try:
            return obj.user.userprofile.real_name or ""
        except Exception:
            return ""


class CreatePaperSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    title = serializers.CharField(max_length=128)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField(required=False, allow_null=True, default=None)
    duration = serializers.IntegerField(required=False, default=0, min_value=0, max_value=1440)
    visible = serializers.BooleanField(required=False, default=False)


class EditPaperSerializer(CreatePaperSerializer):
    id = serializers.IntegerField()
    class_id = serializers.IntegerField(required=False)
    exercise_id = serializers.IntegerField(required=False, allow_null=True, default=None)


class SavePaperQuestionSerializer(serializers.Serializer):
    paper_id = serializers.IntegerField()
    question_type = serializers.ChoiceField(choices=list(PAPER_QUESTION_TYPES))
    content = serializers.CharField()
    options = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    answer = serializers.JSONField(required=False)
    score = serializers.IntegerField(min_value=1, max_value=1000, default=5)
    analysis = serializers.CharField(required=False, allow_blank=True, default="")
    order_index = serializers.IntegerField(required=False, default=0)


class EditPaperQuestionSerializer(SavePaperQuestionSerializer):
    id = serializers.IntegerField()


class SubmitPaperSerializer(serializers.Serializer):
    paper_id = serializers.IntegerField()
    answers = serializers.DictField(required=False, default=dict)
    exercise_id = serializers.IntegerField(required=False, allow_null=True, default=None)
    contest_id = serializers.IntegerField(required=False, allow_null=True, default=None)


class PaperCategorySerializer(serializers.ModelSerializer):
    paper_count = serializers.SerializerMethodField()

    class Meta:
        model = PaperCategory
        fields = ("id", "name", "order_index", "create_time", "paper_count")

    def get_paper_count(self, obj):
        return obj.papers.count()


class ImportPaperSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=128)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    category_id = serializers.IntegerField(required=False, allow_null=True, default=None)
    content = serializers.CharField()


class AddExercisePaperSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    paper_id = serializers.IntegerField()


class BatchAddExerciseProblemSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    ids = serializers.CharField()


class SetExerciseBundleSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    problem_id = serializers.IntegerField()
    bundle_mode = serializers.BooleanField(default=False)
    bundles = serializers.ListField(child=serializers.DictField(), required=False, default=list)


class SubmitPackageSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()


class CreatePaperCategorySerializer(serializers.Serializer):
    name = serializers.CharField(max_length=64)
    order_index = serializers.IntegerField(required=False, default=0)


class EditPaperCategorySerializer(CreatePaperCategorySerializer):
    id = serializers.IntegerField()


class EditAdminPaperSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=128)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    category_id = serializers.IntegerField(required=False, allow_null=True, default=None)
    start_time = serializers.DateTimeField(required=False, allow_null=True)
    end_time = serializers.DateTimeField(required=False, allow_null=True)
    duration = serializers.IntegerField(required=False, default=0, min_value=0, max_value=1440)
    visible = serializers.BooleanField(required=False, default=True)


class ArticleListSerializer(serializers.ModelSerializer):
    created_by = serializers.SlugRelatedField(slug_field="username", read_only=True)
    like_count = serializers.IntegerField(read_only=True, default=0)
    favorite_count = serializers.IntegerField(read_only=True, default=0)
    comment_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Article
        fields = ("id", "title", "category", "pinned", "create_time", "created_by",
                  "like_count", "favorite_count", "comment_count",
                  "visible", "public_request_status", "public_reject_reason", "tags")


class ArticleSerializer(ArticleListSerializer):
    class Meta(ArticleListSerializer.Meta):
        fields = ArticleListSerializer.Meta.fields + ("content",)


class ExamListSerializer(serializers.ModelSerializer):
    created_by = serializers.SlugRelatedField(slug_field="username", read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = Exam
        fields = ("id", "title", "start_time", "end_time", "duration", "visible",
                  "created_by", "status", "create_time")

    def get_status(self, obj):
        from django.utils.timezone import now
        cur = now()
        if obj.start_time > cur:
            return "upcoming"
        if obj.end_time < cur:
            return "ended"
        return "ongoing"


class ExamSerializer(ExamListSerializer):
    class Meta(ExamListSerializer.Meta):
        fields = ExamListSerializer.Meta.fields + ("description",)
