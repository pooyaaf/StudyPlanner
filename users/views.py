from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import UserRegisterForm, UserUpdateForm, StudyPlanForm, AssignPlanForm 
from .models import User, StudyPlan, UserStudyPlan
import json 

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'حساب کاربری برای {username} ایجاد شد! منتظر تایید ادمین باشید.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_approved or user.is_superuser:
                login(request, user)
                return redirect('home')
            else:
                messages.warning(request, 'حساب کاربری شما هنوز تایید نشده است.')
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
    return render(request, 'users/login.html')

@login_required
def profile(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'پروفایل شما با موفقیت بروزرسانی شد!')
            return redirect('profile')
    else:
        form = UserUpdateForm(instance=request.user)
    
    context = {
        'form': form,
        'user': request.user
    }
    return render(request, 'users/profile.html', context)

@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

def home(request):
    return render(request, 'users/home.html')

# Admin views
def is_admin(user):
    return user.is_superuser

@user_passes_test(is_admin)
def user_list(request):
    users = User.objects.all()
    return render(request, 'users/admin/user_list.html', {'users': users})


@user_passes_test(is_admin)
def user_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'اطلاعات کاربر {user.username} بروزرسانی شد.')
            return redirect('user_list')
    else:
        form = UserUpdateForm(instance=user)
    
    # Get assigned study plans for this user
    assigned_plans = user.user_study_plans.all()
    
    return render(request, 'users/admin/user_detail.html', {
        'form': form,
        'user': user,
        'assigned_plans': assigned_plans
    })

# New Study Plan Views
@user_passes_test(is_admin)
def study_plan_list(request):
    plans = StudyPlan.objects.all()
    return render(request, 'users/admin/study_plan_list.html', {'plans': plans})

@user_passes_test(is_admin)
def study_plan_create(request):
    if request.method == 'POST':
        form = StudyPlanForm(request.POST)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.plan_data = json.loads(request.POST.get('plan_data_json'))
            plan.save()
            messages.success(request, 'برنامه مطالعه جدید ایجاد شد.')
            return redirect('study_plan_list')
    else:
        form = StudyPlanForm()
    
    return render(request, 'users/admin/study_plan_create.html', {
        'form': form,
        'educational_levels': User.EDUCATIONAL_LEVELS,
        'field_studies': User.FIELD_STUDY_CHOICES
    })

@user_passes_test(is_admin)
def study_plan_detail(request, pk):
    plan = get_object_or_404(StudyPlan, pk=pk)
    return render(request, 'users/admin/study_plan_detail.html', {'plan': plan})

@user_passes_test(is_admin)
def assign_study_plan(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    
    if request.method == 'POST':
        form = AssignPlanForm(user, request.POST)
        if form.is_valid():
            plan = form.cleaned_data['study_plan']
            UserStudyPlan.objects.get_or_create(
                user=user,
                study_plan=plan,
                assigned_by=request.user
            )
            messages.success(request, f'برنامه مطالعه به {user.username} اختصاص داده شد.')
            return redirect('user_detail', pk=user_id)
    else:
        form = AssignPlanForm(user)
    
    return render(request, 'users/admin/assign_study_plan.html', {
        'form': form,
        'user': user
    })

@user_passes_test(is_admin)
def remove_study_plan(request, user_id, plan_id):
    user = get_object_or_404(User, pk=user_id)
    plan = get_object_or_404(StudyPlan, pk=plan_id)
    
    UserStudyPlan.objects.filter(user=user, study_plan=plan).delete()
    messages.success(request, f'برنامه مطالعه از {user.username} حذف شد.')
    return redirect('user_detail', pk=user_id)

# Student Views
@login_required
def my_study_plans(request):
    plans = request.user.study_plans.all()
    return render(request, 'users/my_study_plans.html', {'plans': plans})

@login_required
def study_plan_view(request, plan_id):
    plan = get_object_or_404(StudyPlan, pk=plan_id)
    if not request.user.study_plans.filter(pk=plan_id).exists():
        messages.error(request, 'شما به این برنامه مطالعه دسترسی ندارید.')
        return redirect('my_study_plans')
    
    return render(request, 'users/study_plan_view.html', {'plan': plan})