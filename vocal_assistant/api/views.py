from django.shortcuts import render
from rest_framework import generics
from .serializers import RoomSerializer, ResponseSerializer
from .models import Room, Response
from django.http import JsonResponse
import json

# Create your views here.

class RoomView(generics.CreateAPIView):
    queryset = Room.objects.all
    serializer_class = RoomSerializer

class ResponseView(generics.CreateAPIView):
    queryset = Response.objects.all
    serializer_class = ResponseSerializer

def rooms_list(request):
    rooms = Room.objects.all
    return render(request, rooms/rooms_list.html, { 'rooms': rooms })

def requests_json(request):
    data = {"voice_requests": list(Room.objects.values())}
    return JsonResponse(data, safe=False)

def response_json(request):
    responses = {"responses": list(Response.objects.values())}
    return JsonResponse(responses, safe=False)