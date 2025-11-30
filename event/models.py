from django.db import models
from django.conf import settings
from django.utils import timezone

# カテゴリーモデル
class Category(models.Model):
    name = models.CharField(verbose_name="カテゴリー", max_length=50)

    def __str__(self):
        return self.name

# イベントモデル
class Event(models.Model):

    # イベント or キャンペーン
    TYPE_CHOICES = [
        ('event', 'イベント'),
        ('campaign', 'キャンペーン'),
    ]

    # 応募 or 抽選
    APPLY_TYPE_CHOICES = [
        ('entry_only', '応募のみ'),
        ('lottery', '抽選あり'),
    ]

    # イベント or キャンペーンフィールド
    event_type = models.CharField(verbose_name="タイプ", max_length=20, choices=TYPE_CHOICES)
    # 応募 or 抽選フィールド　(デフォルトは応募)
    apply_type = models.CharField(verbose_name="方式", max_length=20, choices=APPLY_TYPE_CHOICES, default='entry_only')
    # タイトルフィールド
    title = models.CharField(verbose_name="タイトル", max_length=100)
    # 説明フィールド
    description = models.TextField(verbose_name="詳細")
    # カテゴリーフィールド
    category = models.ForeignKey(Category, verbose_name="カテゴリー", on_delete=models.SET_NULL, null=True)
    # 応募開始・終了日時フィールド
    start_date = models.DateTimeField(verbose_name="応募開始日時")
    end_date = models.DateTimeField(verbose_name="応募終了日時")
    # イベント開催日時フィールド
    event_datetime =  models.DateTimeField(verbose_name="開催日時", null=True, blank=True)
    # 開催場所フィールド
    location = models.CharField(verbose_name="開催場所", max_length=70, null=True, blank=True)
    # 主催者フィールド
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="主催者", on_delete=models.CASCADE)
    # サムネ画像フィールド
    thumbnail = models.ImageField(verbose_name="サムネ画像", upload_to='thumbnails/', null=True, blank=True)

    # 抽選の場合だけ使用
    winner_count = models.PositiveIntegerField(verbose_name = "当選人数", null=True, blank=True)
    # 抽選済みかどうか
    lottery_done = models.BooleanField(verbose_name = "抽選済み", default=False)
    # 現在時刻
    lottery_at = models.DateTimeField(null=True, blank=True)


    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # 応募のみのイベントは当選人数を使わない
        if self.apply_type == 'entry_only':
            self.winner_count = None

        super().save(*args, **kwargs)    
    
    # 応募人数表示
    def application_count(self):
        return self.application_set.count()
    
    application_count.short_description = "応募数"


    @property
    def is_expired(self):
        """応募終了日時を過ぎているか判定"""
        return self.end_date and timezone.now() > self.end_date


# 応募モデル(応募した人を記録する)
class Application(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)
    # 抽選結果
    result = models.CharField(max_length=10, choices=[('pending', '未抽選'), ('win', '当選'), ('lose', '落選'),], default='pending')

    # イベントへの二重応募防止
    class Meta:
        unique_together = ('event', 'user')

    def __str__(self):
        return f"{self.user} - {self.event}"