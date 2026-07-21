from django.shortcuts import render
from rest_framework import generics
from .serializers import RoomSerializer
from .models import Room
from django.http import JsonResponse
import json 

# Create your views here.

class RoomView(generics.CreateAPIView):
    queryset = Room.objects.all
    serializer_class = RoomSerializer

def rooms_list(request):
    rooms = Room.objects.all()
    return render(request, rooms/rooms_list.html, { 'rooms': rooms })

def json(request):
    data = {"voice_requests": list(Room.objects.values())}
    return JsonResponse(data, safe=False)