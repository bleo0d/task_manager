from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import datetime

class TimeStamp(models.Model):
    created_at = models.DateTimeField(auto_now_add=True,verbose_name=_('Created at'))
    class Meta:
        abstract = True
class TaskStatus(models.TextChoices):
        NEW = "new", _("New")
        IN_PROGRESS = "in_progress", _("In Progress")
        PENDING = "pending", _("Pending")
        BLOCKED = "blocked", _("Blocked")
        DONE = "done", _("Done")



class Task(TimeStamp):
    title = models.CharField(max_length=100, verbose_name=_('Title'))
    description = models.TextField(verbose_name=_('Description'))
    categories = models.ManyToManyField("Category", verbose_name=_('Categories'))
    status = models.CharField(choices=TaskStatus, max_length=20, verbose_name=_('Status'))
    deadline = models.DateTimeField(verbose_name=_('Deadline'))
    class Meta:
        db_table = 'task_manager_task'
        verbose_name = _("Task")
        constraints = [
            models.UniqueConstraint(fields=['title'], name='unique_task_title'),
        ]
        ordering = ['-created_at']




    def __str__(self):
        return self.title

class SubTask(TimeStamp):
    title = models.CharField(max_length=100, verbose_name=_('Title'))
    description = models.TextField(verbose_name=_('Description'))
    task = models.ForeignKey(Task, on_delete=models.CASCADE, verbose_name=_('Task'))
    status=models.CharField(choices=TaskStatus, max_length=20, verbose_name=_('Status'))
    deadline = models.DateTimeField(verbose_name=_('Deadline'))
    class Meta:
        db_table = 'task_manager_subtask'
        ordering = ['-created_at']
        verbose_name = _("Subtask")
        constraints = [models.UniqueConstraint(fields=['title'], name='unique_subtask_title')]

    def __str__(self):
        return self.title

class CategoryManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Category(TimeStamp):
    objects = CategoryManager()
    all_objects = models.Manager()
    name = models.CharField(
        max_length=100,
        verbose_name=_('Name')
    )
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(
        null=True,
        blank=True
    )
    class Meta:
        db_table = 'task_manager_category'
        verbose_name = _("Category")
        constraints = [
            models.UniqueConstraint(
                fields=['name'],
                name='unique_category_name'
            )
        ]
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()
    def __str__(self):
        return self.name


class DeletedCategory(models.Model):
    category = models.OneToOneField(
        Category,
        on_delete=models.CASCADE,
        related_name='deleted_info'
    )
    deleted_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'task_manager_deleted_category'