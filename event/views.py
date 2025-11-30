from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.http import HttpResponseNotAllowed

from .models import Event, Application
from .forms import EventCreateForm

import random


class IndexView(ListView):
    model = Event
    template_name ='index.html'
    context_object_name = 'events'
    ordering = ['-start_date']
    paginate_by = 4


class EventDetailView(DetailView):
    model = Event
    template_name = 'event_detail.html'
    context_object_name = 'event'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # ログインしている時、応募状況を判定
        if user.is_authenticated:
            app = Application.objects.filter(event=self.object, user=user).first()
            context['application'] = app
        return context

# 応募するためのやつ
class ApplyEventView(LoginRequiredMixin, View):
    login_url = "accounts:login"

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)

        # 応募締切チェック
        if event.end_date and event.end_date < timezone.now():
            messages.error(request, "応募期間が終了しています。")
            return redirect('event:detail', pk=event_id)

        # 二重応募防止
        Application.objects.get_or_create(event=event, user=request.user)

        messages.info(request, "応募が完了しました！")

        return redirect('event:detail', pk=event_id)
    

class MyPageView(LoginRequiredMixin, View):

    def get(self, request):

        user = request.user
        profile = request.user.profile    # Profile を取得

        if profile.user_type == "organizer":
            # 主催者が作成したイベント一覧
            created_events = Event.objects.filter(created_by=user)

            return render(
                request,
                "mypage_organizer.html",
                {"created_events": created_events,
                "now": timezone.now()}
            )

        else:
            # 参加者が応募したイベント一覧
            applied_events = Application.objects.filter(user=user)

            return render(
                request,
                "mypage_user.html",
                {"applied_events": applied_events}
            )
                

class EventCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Event
    form_class = EventCreateForm
    template_name = "event_create.html"
    success_url = reverse_lazy("event:index")  # 投稿完了後 トップへ戻る
    
    def form_valid(self, form):
        # created_by を自動セット
        form.instance.created_by = self.request.user
        messages.success(self.request, "イベントを投稿しました！")
        return super().form_valid(form)


    # 主催者だけアクセスできる
    def test_func(self):
        return self.request.user.profile.user_type == "organizer"
        

class EventEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Event
    form_class = EventCreateForm
    template_name = "event_edit.html" 
    pk_url_kwarg = "event_id"
    success_url = reverse_lazy("event:mypage")

    def form_valid(self, form):
        messages.success(self.request, "イベント内容を更新しました！")
        return super().form_valid(form)


    # 主催者本人のみ編集可能
    def test_func(self):
        event = self.get_object()
        return (
            self.request.user.profile.user_type == "organizer"
            and event.created_by == self.request.user
        )


class EventDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Event
    template_name = "event_delete.html"
    success_url = reverse_lazy("event:mypage")

    def test_func(self):
        return self.request.user == self.get_object().created_by


class EventListView(ListView):
    model = Event
    template_name = "event_list.html"
    context_object_name = "events"

    def get_queryset(self):
        queryset = Event.objects.all()

        sort = self.request.GET.get("sort", "new")  # デフォルト: 新着順

        if sort == "deadline":
            queryset = queryset.order_by("end_date")  # 締切が近い順
        else:
            queryset = queryset.order_by("-start_date")  # 新着順（デフォ）

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_sort"] = self.request.GET.get("sort", "new")
        return context
    

class LotteryView(LoginRequiredMixin, View):

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id, created_by=request.user)

        # 再抽選禁止
        if event.lottery_done:
            messages.success(request, "このイベントは既に抽選済みです。")
            return redirect("event:mypage")

        # 応募のみタイプなら抽選しない
        if event.apply_type == "entry_only":  
            return redirect("event:result", event_id=event.id)

        applications = list(Application.objects.filter(event=event))

        if not applications:
            messages.error(request, "応募者がいないため抽選できません。")
            return redirect("event:mypage")

        # winner_count が None なら 0 とみなす
        winner_count = event.winner_count or 0
        winner_count = min(winner_count, len(applications))

        # ランダム抽選
        winners = random.sample(applications, winner_count)

        # 全員落選
        Application.objects.filter(event=event).update(result="lose")

        for w in winners:
            w.result = "win"
            w.save()

        event.lottery_done = True
        event.lottery_at = timezone.now()
        event.save()

        messages.success(request, "抽選が完了しました！")
        return redirect("event:result", event_id=event.id)

    def get(self, request, event_id):
        return HttpResponseNotAllowed(["POST"])    


class EventResultView(LoginRequiredMixin, View):
    def get(self, request, event_id):
        event = get_object_or_404(Event, id=event_id, created_by=request.user)

        # 全応募者
        applicants = Application.objects.filter(event=event)

        # 抽選済みか
        if event.lottery_done:
            winners = list(applicants.filter(result="win"))
            losers = list(applicants.filter(result="lose"))
        else:
            winners = []
            losers = []

        return render(
            request,
            "event_result.html",
            {
                "event": event,
                "applicants": applicants,
                "winners": winners,
                "losers_count": len(losers),
                "winners_count": len(winners),
                "is_lottery": (event.apply_type == "lottery"),
                "lottery_done": event.lottery_done, 
            }
        )
