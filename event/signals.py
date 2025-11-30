from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

# User 作成時に自動で Profile を作成する
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, user_type="participant")  
        # 初期値は participant（参加者）にしておく
        # 主催者登録ページを別で作るなら後で変更もOK

# User 保存時に Profile も保存する
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()
