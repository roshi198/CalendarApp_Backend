from django.urls import path
from . import views

urlpatterns = [
    path("conversation", views.ConversationView.as_view(), name="conversation"),
    path("message", views.MessageView.as_view(), name="message"),
    path("room", views.MessageView.as_view(), name="room"),
    path("response", views.MessageView.as_view(), name="response"),
    path("events", views.EventListCreateView.as_view(), name="events"),
    path("events/<int:pk>", views.EventDetailView.as_view(), name="event-detail"),
    path("req_json", views.requests_json, name="requests-json"),
    path("res_json", views.response_json, name="responses-json"),
]