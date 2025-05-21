from django.contrib import admin
from .models import Question, Phase


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "short_title", "has_flag")
    search_fields = ("title", "content")
    list_filter = ("has_flag",)

    def short_title(self, obj):
        return obj.title[:40]

    short_title.short_description = "Title"


@admin.register(Phase)
class PhaseAdmin(admin.ModelAdmin):
    list_display = ("number",)
    filter_horizontal = ("questions",)
