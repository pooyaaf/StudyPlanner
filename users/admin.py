from django.contrib import admin
from .models import User, StudyPlan, UserStudyPlan

class StudyPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'educational_level', 'field_study', 'test_institute')
    list_filter = ('educational_level', 'field_study')
    search_fields = ('name', 'test_institute')

class UserStudyPlanAdmin(admin.ModelAdmin):
    list_display = ('user', 'study_plan', 'assigned_date')
    list_filter = ('study_plan__educational_level',)
    search_fields = ('user__username', 'study_plan__name')

admin.site.register(User)
admin.site.register(StudyPlan, StudyPlanAdmin)
admin.site.register(UserStudyPlan, UserStudyPlanAdmin)