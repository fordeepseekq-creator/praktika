from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('applications/', views.applications_list_view, name='applications_list'),
    path('applications/create/', views.application_create_view, name='application_create'),
    path('applications/<int:application_id>/review/', views.add_review_view, name='add_review'),
    
    # Админка
    path('admin-panel/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin-panel/update-status/<int:application_id>/', views.admin_update_status_view, name='admin_update_status'),
]