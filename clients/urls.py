from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_client, name='register_client'),
    path('directory/', views.client_directory, name='client_directory'),
    path('search/', views.search_client, name='search_client'),
    path('report/', views.client_report, name='client_report'),
    path('report/export/csv/', views.export_csv, name='export_csv'),
    path('report/export/pdf/', views.export_pdf, name='export_pdf'),
    path('client/<int:pk>/', views.client_detail, name='client_detail'),
    path('client/<int:pk>/edit/', views.client_edit, name='client_edit'),
    path('client/<int:pk>/delete/', views.client_delete, name='client_delete'),
]
