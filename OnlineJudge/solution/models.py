from django.db import models

from account.models import User
from problem.models import Problem


class ProblemSolution(models.Model):
    problem = models.ForeignKey(Problem, related_name="solutions", on_delete=models.CASCADE)
    author = models.ForeignKey(User, related_name="problem_solutions", on_delete=models.CASCADE)
    title = models.TextField()
    content = models.TextField()
    is_hidden = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "problem_solution"
        ordering = ("-create_time",)


class SolutionLike(models.Model):
    solution = models.ForeignKey(ProblemSolution, related_name="likes", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="solution_likes", on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "solution_like"
        unique_together = (("solution", "user"),)


class SolutionComment(models.Model):
    solution = models.ForeignKey(ProblemSolution, related_name="comments", on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name="solution_comments", on_delete=models.CASCADE)
    content = models.TextField()
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "solution_comment"
        ordering = ("create_time",)
