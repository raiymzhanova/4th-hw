from django.db import models
from django.conf import settings

class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE
    )
    bio = models.TextField(max_length=500, blank=True, null=True, verbose_name="О себе")
    location = models.CharField(max_length=30, blank=True, null=True, verbose_name="Местоположение")
    avatar = models.ImageField(upload_to='avatars/', default='default_avatar.jpg', verbose_name="Аватар")

    def __str__(self):
        return f'Профиль пользователя {self.user.username}'