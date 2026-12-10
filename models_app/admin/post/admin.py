from django.contrib import admin
from models_app.models.post.models import Post
from models_app.models.photo.models import Photo
from models_app.flow import PostModerationFlow

from django.db.models import Count

from django.core.exceptions import PermissionDenied
from viewflow.fsm import TransitionNotAllowed


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1

@admin.action(description="Одобрить")
def approve_posts(modeladmin, request, queryset):
    for post in queryset:
        try:
            PostModerationFlow(post).approve(by_user=request.user)
            post.save()
        except (PermissionDenied, TransitionNotAllowed):
            pass

@admin.action(description="Отклонить")
def reject_posts(modeladmin, request, queryset):
    for post in queryset:
        try:
            PostModerationFlow(post).reject(by_user=request.user)
            post.save()
        except (PermissionDenied, TransitionNotAllowed):
            pass


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    inlines = [PhotoInline]
    list_display = ("id", "user", "moderation_state", "likes_count", "created_at")
    list_filter = ("moderation_state",)
    search_fields = ("user__username", "message")
    readonly_fields = ("moderation_state", "rejected_at", "deleted_at")
    actions = [approve_posts, reject_posts]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            likes_count=Count("like", distinct=True),
            comments_count=Count("comment", distinct=True),
        )

    @admin.display(description="Комментарии", ordering="comments_count")
    def comments_count(self, obj):
        return obj.comments_count

    @admin.display(description="Лайки", ordering="likes_count")
    def likes_count(self, obj):
        return obj.likes_count

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False