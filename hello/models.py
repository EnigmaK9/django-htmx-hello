from django.db import models


class Todo(models.Model):
    """A single to-do item. Demonstrates the basics of Django models."""

    title = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
