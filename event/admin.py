from django.contrib import admin
from .models import Event, Category, Application


class ApplicationInline(admin.TabularInline):
    model = Application
    extra = 0            # 空の行追加しない


class EventAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'event_type', 'apply_type', 'created_by', 'category',
        'end_date', 'winner_count', 'lottery_done',
        'application_count',
    )

    # Inline で応募者一覧を表示
    inlines = [ApplicationInline]


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('event', 'user', 'applied_at', 'result')
    list_filter = ('event', 'result')



admin.site.register(Event, EventAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Application, ApplicationAdmin)