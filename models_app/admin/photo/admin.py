from django.contrib import admin
from models_app.models.photo.models import Photo


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "post", "name", "is_avatar", "created_at")
    list_filter = ("is_avatar", "created_at")
    search_fields = ("user__username", "name")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False