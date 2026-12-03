from django.urls import path

from . import views

app_name = 'journal'

urlpatterns = [
    path('', views.entry_list, name='entry_list'),
    path('signup/', views.signup, name='signup'),
    path('entries/new/', views.entry_create, name='entry_create'),
    path('entries/<int:pk>/', views.entry_detail, name='entry_detail'),
    path('entries/<int:pk>/edit/', views.entry_update, name='entry_update'),
    path('entries/<int:pk>/delete/', views.entry_delete, name='entry_delete'),
]
