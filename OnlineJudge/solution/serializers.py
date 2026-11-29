from rest_framework import serializers

from utils.api import UsernameSerializer

from .models import ProblemSolution, SolutionComment


class SolutionListSerializer(serializers.ModelSerializer):
    author = UsernameSerializer()
    like_count = serializers.SerializerMethodField()
    comment_count = serializers.SerializerMethodField()
    problem_id = serializers.IntegerField(source="problem.id")
    problem__id = serializers.CharField(source="problem._id")
    problem_title = serializers.CharField(source="problem.title")

    class Meta:
        model = ProblemSolution
        fields = ("id", "title", "author", "like_count", "comment_count",
                  "create_time", "update_time", "problem_id", "problem__id", "problem_title")

    def get_like_count(self, obj):
        return obj.likes.count()

    def get_comment_count(self, obj):
        return obj.comments.count()


class SolutionDetailSerializer(SolutionListSerializer):
    liked = serializers.SerializerMethodField()
    can_manage = serializers.SerializerMethodField()

    class Meta(SolutionListSerializer.Meta):
        fields = SolutionListSerializer.Meta.fields + ("content", "liked", "can_manage")

    def get_liked(self, obj):
        user = self.context.get("user")
        return bool(user and user.is_authenticated and obj.likes.filter(user=user).exists())

    def get_can_manage(self, obj):
        user = self.context.get("user")
        return bool(user and user.is_authenticated and
                    (obj.author_id == user.id or user.is_admin_role()))


class SolutionCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username")
    real_name = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()

    class Meta:
        model = SolutionComment
        fields = ("id", "username", "real_name", "content", "create_time", "can_delete")

    def get_real_name(self, obj):
        try:
            return obj.user.userprofile.real_name or ""
        except Exception:
            return ""

    def get_can_delete(self, obj):
        user = self.context.get("user")
        return bool(user and user.is_authenticated and
                    (obj.user_id == user.id or user.is_admin_role()))


class CreateSolutionSerializer(serializers.Serializer):
    problem_id = serializers.IntegerField()
    title = serializers.CharField(max_length=128)
    content = serializers.CharField()


class EditSolutionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=128)
    content = serializers.CharField()


class CreateSolutionCommentSerializer(serializers.Serializer):
    solution_id = serializers.IntegerField()
    content = serializers.CharField(max_length=2000)


class SolutionActionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
