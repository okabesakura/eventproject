from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import CustomLogoutView, CustomLoginView

app_name = 'accounts'

urlpatterns = [

    path('signup/', views.SignUpView.as_view(), name='signup'),

    path('login/', CustomLoginView.as_view(template_name='login.html'), name='login'),

    path('logout/', CustomLogoutView.as_view(), name='logout'),
]