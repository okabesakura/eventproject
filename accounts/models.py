from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    USER_TYPES = [
        ('organizer', '主催者'),
        ('participant', '参加者'),
    ]

    # 1人のユーザーに1つのプロフィール
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # 主催者 or 参加者フィールド
    user_type = models.CharField(max_length=20, choices=USER_TYPES)

    def __str__(self):
        return f"{self.user.username} ({self.user_type})"
    
    # DBでのテーブル名
    class Meta:
        verbose_name = "ユーザー"
        verbose_name_plural = "ユーザー"