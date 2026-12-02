from service_objects.services import Service
from django import forms
from django.db.models import Count, Q
from models_app.models.post.models import Post


class PostsSortService(Service):
    sort = forms.CharField(required=False)
    search = forms.CharField(required=False)
    def process(self):
        search = self.cleaned_data.get("search")
        posts = self._get_posts(search)
        return self._sort(posts)

    def _sort(self, posts):
        sort = self.cleaned_data["sort"]
        if sort == "like":
            posts = posts.annotate(likes_count = Count('like')).order_by("-likes_count")
        elif sort == "comment":
            posts = posts.annotate(comments_count=Count('comment')).order_by("-comments_count")
        else:
            posts = posts.order_by("-created_at")
        return {"posts": posts}

    def _get_posts(self, search = False):
        posts = (Post
                 .objects
                 .select_related("user")
                 .prefetch_related("photos")
                 )
        if search:
            posts = posts.filter(
                Q(message__icontains=search) | Q(user__username__icontains=search)
            )
        return posts

