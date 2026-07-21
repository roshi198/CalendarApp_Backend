from django.urls import path, include
from . import views
from .views import RoomView

urlpatterns = [
    path('room', RoomView.as_view()),
    path('json', views.json, name='json')
]
