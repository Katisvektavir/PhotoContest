from models_app.models.timestamped.models import TimeStampedMixin
from models_app.models.user.models import CustomUser
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from django.db import models

class PostModerationState(models.TextChoices):
    PENDING  = "PENDING",  "На модерации"
    APPROVED = "APPROVED", "Одобрен"
    REJECTED = "REJECTED", "Отклонён"
    DELETED  = "DELETED",  "Удалён пользователем"

class Post(TimeStampedMixin):
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="posts",
        related_query_name="photo",
        null=True,
        blank=False
    )

    message = models.TextField(
        null=True,
        blank=True
    )

    moderation_state = models.CharField(
        max_length=20,
        choices=PostModerationState.choices,
        default=PostModerationState.PENDING,
    )
    deleted_at = models.DateTimeField(null=True, blank=True)
    previous_state = models.CharField(max_length=20, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    @property
    def restore_deadline(self):
        anchor = self.rejected_at or self.deleted_at
        if anchor is None:
            return None
        return anchor + getattr(settings, "POST_RESTORE_WINDOW", timedelta(days=7))

    @property
    def can_be_restored(self):
        if self.moderation_state not in (
            PostModerationState.REJECTED,
            PostModerationState.DELETED,
        ):
            return False
        deadline = self.restore_deadline
        return deadline is not None and timezone.now() <= deadline