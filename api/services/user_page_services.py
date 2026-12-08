from service_objects.services import Service
from service_objects.fields import ModelField
from api.forms.post_form.forms import PostForm
from api.forms.photo_form.forms import PhotoForm
from models_app.models.user.models import CustomUser
from models_app.models.post.models import Post, PostModerationState
from models_app.models.photo.models import Photo
from django.db import transaction, models
from django import forms
from api.utils.images import is_valid_image


class CabinetDataService(Service):
    user = ModelField(CustomUser)

    def process(self):
        user = self.cleaned_data['user']
        base = Post.objects.filter(user=user).order_by('-created_at')
        is_moderator = user.is_staff

        if is_moderator:
            moderation_posts = (
                Post.objects
                .filter(moderation_state=PostModerationState.PENDING)
                .exclude(user=user)
                .select_related("user")
                .prefetch_related("photos")
                .order_by("created_at")
            )
        else:
            moderation_posts = base.filter(
                moderation_state__in=[
                    PostModerationState.PENDING,
                    PostModerationState.REJECTED,
                ]
            )

        return {
            'posts': base.filter(moderation_state=PostModerationState.APPROVED),
            'moderation_posts': moderation_posts,
            'deleted_posts': base.filter(moderation_state=PostModerationState.DELETED),
            'user_photos': Photo.objects.filter(user=user, is_avatar=False).order_by('-created_at'),
            'post_form': PostForm(),
            'photo_form': PhotoForm(),
            'is_moderator': user.is_staff,
        }


class CreatePostService(Service):
    user = ModelField(CustomUser)
    message = forms.CharField(max_length=2000)

    def clean(self):
        cleaned = super().clean()
        images = self.files.getlist('images') if self.files else []
        for image in images:
            if not is_valid_image(image):
                raise forms.ValidationError(
                    f"Файл «{getattr(image, 'name', '?')}» повреждён "
                    f"или не является изображением. Пост не создан."
                )
        self._images = images
        return cleaned

    @transaction.atomic
    def process(self):
        is_moderator = self.cleaned_data['user'].is_staff
        post = Post.objects.create(
            user=self.cleaned_data['user'],
            message=self.cleaned_data['message'],
            moderation_state=PostModerationState.APPROVED if is_moderator else PostModerationState.PENDING
        )
        for image in self._images:
            Photo.objects.create(
                user=self.cleaned_data['user'],
                post=post,
                image=image,
                is_avatar=False
            )
        return post

class UploadPhotoService(Service):
    user = ModelField(CustomUser)
    image = forms.ImageField()
    is_avatar = forms.BooleanField(required=False)

    def clean_image(self):
        image = self.cleaned_data['image']
        if not is_valid_image(image):
            raise forms.ValidationError(
                "Файл повреждён или загружен не полностью. Попробуйте ещё раз."
            )
        return image

    def process(self):

        photo = Photo.objects.create(
            user=self.cleaned_data['user'],
            image=self.cleaned_data['image'],
            is_avatar=self.cleaned_data['is_avatar'],
        )
        return photo