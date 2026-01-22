from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),
    path('activate/', views.activate_autopilot),
    path('callback/', views.callback),
]
