from django.urls import path
from . import views
from .views import IndexView, EventDetailView, ApplyEventView, MyPageView, EventCreateView, EventEditView, EventDeleteView, EventListView, LotteryView, EventResultView

app_name = 'event'

urlpatterns = [

    path('', views.IndexView.as_view(), name='index'),

    path('event/<int:pk>/', EventDetailView.as_view(), name='detail'),

    path('event/<int:event_id>/apply/', ApplyEventView.as_view(), name='apply'),

    path('mypage/', MyPageView.as_view(), name='mypage'),

    path('create/', EventCreateView.as_view(), name='create'),

    path("<int:event_id>/edit/", EventEditView.as_view(), name="edit"),

    path("event/<int:pk>/delete/", EventDeleteView.as_view(), name="event_delete"),

    path("events/", EventListView.as_view(), name='list'),

    path("lottery/<int:event_id>/", LotteryView.as_view(), name="lottery"),

    path("event/<int:event_id>/result/", EventResultView.as_view(), name="result"),


]
