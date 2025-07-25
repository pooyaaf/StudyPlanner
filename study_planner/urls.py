from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users import views as user_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', user_views.home, name='home'),
    path('register/', user_views.register, name='register'),
    path('login/', user_views.user_login, name='login'),
    path('logout/', user_views.user_logout, name='logout'),
    path('profile/', user_views.profile, name='profile'),
    path('users/', user_views.user_list, name='user_list'),
    path('users/<int:pk>/', user_views.user_detail, name='user_detail'),
    path('study-plans/create/', user_views.study_plan_create, name='create_study_plan'),
    path('study-plans/', user_views.study_plan_list, name='study_plan_list'),
    path('users/<int:user_id>/assign-plan/', user_views.assign_study_plan, name='assign_study_plan'),
    path('my-plans/', user_views.my_study_plans, name='my_study_plans'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)