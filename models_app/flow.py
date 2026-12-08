from django.core.exceptions import PermissionDenied
from django.utils import timezone
from viewflow.fsm import State, TransitionNotAllowed

from models_app.models.post.models import Post, PostModerationState


class PostModerationFlow:
    state = State(PostModerationState, default=PostModerationState.PENDING)

    def __init__(self, post: Post):
        self.post = post

    @state.getter()
    def _get_state(self):
        return self.post.moderation_state

    @state.setter()
    def _set_state(self, value):
        self.post.moderation_state = value

    @state.transition(
        source=PostModerationState.PENDING,
        target=PostModerationState.APPROVED,
    )
    def approve(self, by_user):
        if not by_user or not by_user.is_staff:
            raise PermissionDenied("Одобрять посты может только модератор.")
        self.post.rejected_at = None

    @state.transition(
        source=PostModerationState.PENDING,
        target=PostModerationState.REJECTED,
    )
    def reject(self, by_user):
        if not by_user or not by_user.is_staff:
            raise PermissionDenied("Отклонять посты может только модератор.")
        self.post.rejected_at = timezone.now()

    @state.transition(
        source=PostModerationState.APPROVED,
        target=PostModerationState.PENDING,
    )
    def submit_edit(self, by_user):
        if not by_user or by_user != self.post.user:
            raise PermissionDenied("Редактировать пост может только его владелец.")

    @state.transition(
        source=PostModerationState.APPROVED,
        target=PostModerationState.DELETED,
    )
    def delete_by_user(self, by_user):
        if not by_user or by_user != self.post.user:
            raise PermissionDenied("Удалить пост может только его владелец.")
        self.post.deleted_at = timezone.now()

    @state.transition(
        source=PostModerationState.REJECTED,
        target=PostModerationState.PENDING,
    )
    def restore_after_reject(self, by_user):
        self._check_restore_allowed(by_user)
        self.post.rejected_at = None

    @state.transition(
        source=PostModerationState.DELETED,
        target=PostModerationState.PENDING,
    )
    def restore_after_delete(self, by_user):
        self._check_restore_allowed(by_user)
        self.post.deleted_at = None

    def _check_restore_allowed(self, by_user):
        if not by_user or by_user != self.post.user:
            raise PermissionDenied("Восстановить пост может только его владелец.")
        deadline = self.post.restore_deadline
        if deadline is None or timezone.now() > deadline:
            raise TransitionNotAllowed("Окно восстановления истекло.")