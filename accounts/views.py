from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import FormView

from .forms import SignupForm

from django.contrib.auth.views import LogoutView, LoginView
from django.contrib import messages


class SignUpView(FormView):
    template_name = "signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("event:index")

    def form_valid(self, form):
        # User 作成
        user = form.save()

        # 作ったユーザーでログイン
        login(self.request, user)

        messages.success(self.request, "登録が完了しました！")

        return super().form_valid(form)


class CustomLoginView(LoginView):
    template_name = 'login.html'

    def form_valid(self, form):
        messages.success(self.request, "ログインしました！")
        return super().form_valid(form)
        

class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "ログアウトしました！")
        return super().dispatch(request, *args, **kwargs)