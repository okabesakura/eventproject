from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

# サインアップフォーム
class SignupForm(UserCreationForm):
    user_type = forms.ChoiceField(
        choices=Profile.USER_TYPES,
        label="ユーザータイプ"
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "user_type")


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True

        
    def save(self, commit=True):   # user_typeはDjangoにないから保存する
        # User を作成
        user = super().save(commit=False)

        if commit:
            user.save()

            # Profile を作成
            Profile.objects.create(
                user=user,
                user_type=self.cleaned_data["user_type"]
            )

        return user
    

