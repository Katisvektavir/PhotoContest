from service_objects.services import Service
from models_app.models.post.models import Post
from django import forms


class PostPageService(Service):
    pk = forms.IntegerField()
    def process(self):
        post = (Post.objects
                .select_related('user')
                .prefetch_related('photos')
                .get(pk=self.cleaned_data.get("pk")))
        return {
            'post' : post,
        }
