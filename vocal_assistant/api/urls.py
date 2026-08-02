from django.urls import path, include
from . import views
from .views import RoomView, ResponseView

urlpatterns = [
    path('room', RoomView.as_view()),
    path('response', ResponseView.as_view()),
    path('req_json', views.requests_json, name='json'),
    path('res_json', views.response_json, name='json')
]
