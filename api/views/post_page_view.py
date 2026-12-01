from django.views import View
from django.shortcuts import render
from models_app.models.user.models import CustomUser
from models_app.models.photo.models import Photo
from models_app.models.post.models import Post
from api.services.post_page_service import PostPageService

class PostPageView(View):
    def get(self, request, pk):
        service = PostPageService.execute({
        'pk': pk,
        })
        return render(request, "post_page.html", service)

