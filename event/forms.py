from django import forms
from .models import Event

class EventCreateForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'event_type',
            'apply_type',
            'title',
            'description',
            'category',
            'event_datetime',
            'location',
            'start_date',
            'end_date',
            'thumbnail',
            'winner_count',
        ]
        
        widgets = {
            # 応募開始・終了日時を datetimepicker に
            'start_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local'
            }),
            'end_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local'
            }),
            # 開催日時も datetimepicker に
            'event_datetime': forms.DateTimeInput(attrs={
                'type': 'datetime-local'
            }),
        }
