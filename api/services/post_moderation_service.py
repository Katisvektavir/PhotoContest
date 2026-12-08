from django import forms
from django.core.exceptions import PermissionDenied
from models_app.models.user.models import CustomUser
from service_objects.services import Service
from viewflow.fsm import TransitionNotAllowed
from models_app.flow import PostModerationFlow
from models_app.models.post.models import Post


class PostModerationActionService(Service):
    post = forms.ModelChoiceField(queryset=Post.objects.all())
    user = forms.ModelChoiceField(queryset=CustomUser.objects.all())
    action = forms.ChoiceField(choices=[("approve", "approve"), ("reject", "reject")])

    def process(self):
        post = self.cleaned_data['post']
        user = self.cleaned_data['user']
        action = self.cleaned_data['action']

        flow = PostModerationFlow(post)
        transition = getattr(flow, action)

        if not transition.can_proceed():
            raise TransitionNotAllowed(
                f"Пост #{post.pk} нельзя {action} из состояния {post.moderation_state}."
            )

        transition(by_user=user)
        post.save(update_fields=["moderation_state", "rejected_at"])
        return post