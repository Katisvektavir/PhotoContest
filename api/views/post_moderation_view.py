from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.contrib import messages
from viewflow.fsm import TransitionNotAllowed
from api.services.post_moderation_service import PostModerationActionService
from models_app.models.post.models import Post


class PostModerationActionView(LoginRequiredMixin, View):
    def post(self, request, pk, action):
        post = get_object_or_404(Post, pk=pk)

        service = PostModerationActionService({
            'post': post,
            'user': request.user,
            'action': action,
        })

        if not service.is_valid():
            for errs in service.errors.values():
                for err in errs:
                    messages.error(request, str(err))
            return redirect("/user#moderation")

        try:
            service.process()
            messages.success(request, f"Пост #{post.pk} — {action}.")
        except (PermissionDenied, TransitionNotAllowed) as e:
            messages.error(request, str(e))

        return redirect("/user#moderation")