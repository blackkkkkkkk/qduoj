from django.db.models import Count

from account.decorators import login_required
from class_group.models import ClassInfo, ClassMember, ClassMemberRole
from problem.models import Problem
from utils.api import APIView, validate_serializer

from ..models import ProblemSolution, SolutionLike, SolutionComment
from ..serializers import (SolutionListSerializer, SolutionDetailSerializer,
                           SolutionCommentSerializer, CreateSolutionSerializer,
                           EditSolutionSerializer, CreateSolutionCommentSerializer,
                           SolutionActionSerializer)


def is_teacher_user(user):
    if not user.is_authenticated:
        return False
    if user.is_admin_role():
        return True
    if ClassInfo.objects.filter(created_by=user).exists():
        return True
    return ClassMember.objects.filter(user=user, role=ClassMemberRole.TEACHER).exists()


def can_publish_solution(user):
    if not user.is_authenticated:
        return False
    if is_teacher_user(user):
        return True
    try:
        profile = user.userprofile
    except Exception:
        return False
    if profile.can_publish_solution:
        return True
    return (profile.accepted_number or 0) >= 300


class SolutionListAPI(APIView):
    def get(self, request):
        identifier = request.GET.get("problem_id")
        problem = None
        if identifier:
            if str(identifier).isdigit():
                problem = Problem.objects.filter(id=int(identifier), visible=True).first()
            else:
                problem = Problem.objects.filter(_id=identifier, visible=True).first()
        if not problem:
            return self.error("Problem does not exist")
        solutions = ProblemSolution.objects.filter(
            problem=problem, is_hidden=False).select_related("author", "problem")
        solutions = solutions.annotate(like_total=Count("likes")).order_by(
            "-like_total", "-create_time")
        try:
            limit = min(max(int(request.GET.get("limit", "20")), 1), 100)
            offset = max(int(request.GET.get("offset", "0")), 0)
        except ValueError:
            limit, offset = 20, 0
        return self.success({
            "results": SolutionListSerializer(solutions[offset:offset + limit], many=True).data,
            "total": solutions.count(),
        })


class SolutionAPI(APIView):
    @login_required
    @validate_serializer(CreateSolutionSerializer)
    def post(self, request):
        data = request.data
        if not can_publish_solution(request.user):
            return self.error("No permission to publish solutions")
        problem = Problem.objects.filter(id=data["problem_id"], visible=True).first()
        if not problem:
            return self.error("Problem does not exist")
        solution = ProblemSolution.objects.create(
            problem=problem,
            author=request.user,
            title=data["title"].strip(),
            content=data["content"])
        return self.success(SolutionDetailSerializer(
            solution, context={"user": request.user}).data)

    def get(self, request):
        solution = ProblemSolution.objects.filter(
            id=request.GET.get("id"), is_hidden=False).select_related("author", "problem").first()
        if not solution:
            return self.error("Solution does not exist")
        data = SolutionDetailSerializer(solution, context={"user": request.user}).data
        comments = solution.comments.select_related("user", "user__userprofile").all()
        data["comments"] = SolutionCommentSerializer(
            comments, many=True, context={"user": request.user}).data
        return self.success(data)

    @login_required
    @validate_serializer(EditSolutionSerializer)
    def put(self, request):
        data = request.data
        solution = ProblemSolution.objects.filter(id=data["id"]).first()
        if not solution:
            return self.error("Solution does not exist")
        if solution.author_id != request.user.id and not request.user.is_admin_role():
            return self.error("No permission to edit this solution")
        solution.title = data["title"].strip()
        solution.content = data["content"]
        solution.save()
        return self.success(SolutionDetailSerializer(
            solution, context={"user": request.user}).data)

    @login_required
    def delete(self, request):
        solution = ProblemSolution.objects.filter(id=request.GET.get("id")).first()
        if not solution:
            return self.error("Solution does not exist")
        if solution.author_id != request.user.id and not request.user.is_admin_role():
            return self.error("No permission to delete this solution")
        solution.delete()
        return self.success()


class SolutionLikeAPI(APIView):
    @login_required
    @validate_serializer(SolutionActionSerializer)
    def post(self, request):
        solution = ProblemSolution.objects.filter(
            id=request.data["id"], is_hidden=False).first()
        if not solution:
            return self.error("Solution does not exist")
        like = SolutionLike.objects.filter(solution=solution, user=request.user).first()
        if like:
            like.delete()
            liked = False
        else:
            SolutionLike.objects.create(solution=solution, user=request.user)
            liked = True
        return self.success({"liked": liked, "like_count": solution.likes.count()})


class SolutionCommentAPI(APIView):
    @login_required
    @validate_serializer(CreateSolutionCommentSerializer)
    def post(self, request):
        data = request.data
        solution = ProblemSolution.objects.filter(
            id=data["solution_id"], is_hidden=False).first()
        if not solution:
            return self.error("Solution does not exist")
        content = data["content"].strip()
        if not content:
            return self.error("Comment cannot be empty")
        comment = SolutionComment.objects.create(
            solution=solution, user=request.user, content=content)
        return self.success(SolutionCommentSerializer(
            comment, context={"user": request.user}).data)

    @login_required
    def delete(self, request):
        comment = SolutionComment.objects.select_related("solution").filter(
            id=request.GET.get("id")).first()
        if not comment:
            return self.error("Comment does not exist")
        if comment.user_id != request.user.id and not request.user.is_admin_role():
            return self.error("No permission to delete this comment")
        comment.delete()
        return self.success()


class SolutionPermissionAPI(APIView):
    @login_required
    def get(self, request):
        try:
            accepted = request.user.userprofile.accepted_number or 0
        except Exception:
            accepted = 0
        return self.success({
            "can_publish": can_publish_solution(request.user),
            "is_teacher": is_teacher_user(request.user),
            "accepted_number": accepted,
        })
