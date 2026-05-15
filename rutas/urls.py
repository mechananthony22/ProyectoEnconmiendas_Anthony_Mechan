from django.urls import path
from . import views

urlpatterns = [
    path('', views.ruta_lista, name='ruta_lista'),
]