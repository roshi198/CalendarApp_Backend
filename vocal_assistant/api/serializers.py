from rest_framework import serializers
from .models import Room, Response
from openai_agent import OpenAIAgent
import json

class AIGenerator:
    def generate_ai_response(user_prompt):
        while True: 
            response = OpenAIAgent.get_response(user_prompt)
            if (response != ""):
                break
        return response
    
    def generate_ai_extraction(user_prompt):
            while True: 
                response = OpenAIAgent.get_extraction(user_prompt)
                if (response != ""):
                    break
            return response
    

class RequestBaseSerializer(serializers.ModelSerializer):
    user_prompt = serializers.CharField()
    ai_response = serializers.CharField(read_only=True)

    def create(self, validated_data):
        user_prompt = validated_data.get('user_prompt')
        validated_data['ai_response'] = AIGenerator.generate_ai_response(user_prompt)
        return super().create(validated_data)

    class Meta:
        pass

class ResponseBaseSerializer(serializers.ModelSerializer):
    user_prompt = serializers.CharField()
    context = serializers.CharField(read_only=True)
    day = serializers.IntegerField(read_only=True)
    month = serializers.IntegerField(read_only=True)
    year = serializers.IntegerField(read_only=True)
    hours = serializers.IntegerField(read_only=True)
    minutes = serializers.IntegerField(read_only=True)

    def create(self, validated_data):
        user_prompt = validated_data.get('user_prompt')
        generated_list = json.loads(AIGenerator.generate_ai_extraction(user_prompt))
        validated_data['context'] = generated_list["event_context"]
        validated_data['day'] = generated_list["day"]
        validated_data['month'] = generated_list["month"]
        validated_data['year'] = generated_list["year"]
        validated_data['hours'] = generated_list["hours"]
        validated_data['minutes'] = generated_list["minutes"]
        return super().create(validated_data)

    class Meta:
        pass

class RoomSerializer(RequestBaseSerializer):
    class Meta:
        model = Room
        fields = ('id', 'user_prompt', 'ai_response', 'created_at')
        

class ResponseSerializer(ResponseBaseSerializer):
    class Meta:
        model = Response
        fields = ('id', 'user_prompt', 'context', 'day', 'month', 'year', 'hours', 'minutes', 'created_at')