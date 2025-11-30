from apscheduler.schedulers.background import BackgroundScheduler
from django.utils import timezone
from .models import Event

def run_lottery_auto():
    # run_lottery の処理
    print("自動抽選を実行:", timezone.now())

def start():
    scheduler = BackgroundScheduler()
    # 1時間ごとに実行
    scheduler.add_job(run_lottery_auto, 'interval', hours=1)
    scheduler.start()
