from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator
from .forms import UserRegistrationForm, UserLoginForm, ApplicationForm, ReviewForm
from .models import Application
from django.contrib.auth.models import User

# Декоратор для админа
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and (request.user.is_superuser or request.user.username == 'Admin'):
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'Доступ запрещен. Только для администратора.')
            return redirect('index')
    return wrapper

# Главная
def index_view(request):
    return render(request, 'main/index.html')

# Регистрация с валидацией
def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('applications_list')
        else:
            # Показываем все ошибки
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    return render(request, 'main/register.html', {'form': form})

# Вход
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {username}!')
            next_url = request.POST.get('next') or request.GET.get('next') or 'index'
            return redirect(next_url)
        else:
            messages.error(request, 'Неверный логин или пароль')
            return redirect('login')
    
    return render(request, 'main/login.html')

# Выход
def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('index')

# Список заявок пользователя
@login_required
def applications_list_view(request):
    applications = Application.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'main/applications_list.html', {'applications': applications})

# Создание заявки
@login_required
def application_create_view(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Заявка успешно создана!')
            return redirect('applications_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = ApplicationForm()
    return render(request, 'main/application_form.html', {'form': form})

# Добавление отзыва (ИСПРАВЛЕНО)
@login_required
def add_review_view(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    
    if not application.can_leave_review():
        messages.error(request, 'Нельзя оставить отзыв для этой заявки')
        return redirect('applications_list')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=application)
        if form.is_valid():
            application = form.save(commit=False)
            application.review_created_at = timezone.now()
            application.save()
            messages.success(request, 'Спасибо за ваш отзыв!')
            return redirect('applications_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = ReviewForm(instance=application)
    
    return render(request, 'main/review_form.html', {'form': form, 'application': application})

# Админ панель
@login_required
@admin_required
def admin_dashboard_view(request):
    applications = Application.objects.all().order_by('-created_at')
    
    # Статистика
    total = applications.count()
    new = applications.filter(status='new').count()
    progress = applications.filter(status='in_progress').count()
    completed = applications.filter(status='completed').count()
    
    # Фильтры
    status_filter = request.GET.get('status', '')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    context = {
        'applications': applications,
        'total': total,
        'new': new,
        'progress': progress,
        'completed': completed,
        'status_filter': status_filter,
    }
    return render(request, 'main/admin_dashboard.html', context)

# Обновление статуса
@login_required
@admin_required
def admin_update_status_view(request, application_id):
    app = get_object_or_404(Application, id=application_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        app.status = status
        app.save()
        messages.success(request, f'Статус заявки #{app.id} изменен')
    return redirect('admin_dashboard')