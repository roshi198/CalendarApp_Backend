from rest_framework import serializers
from .models import Room
from openai_agent import OpenAIAgent

class AIGenerator:
    def generate_ai_response(user_prompt):
        while True: 
            response = OpenAIAgent.get_response(user_prompt)
            if (response != ""):
                break
        return response

class MyBaseSerializer(serializers.ModelSerializer):
    user_prompt = serializers.CharField()
    ai_response = serializers.CharField(read_only=True)

    def create(self, validated_data):
        user_prompt = validated_data.get('user_prompt')
        validated_data['ai_response'] = AIGenerator.generate_ai_response(user_prompt)
        return super().create(validated_data)

    class Meta:
        pass


class RoomSerializer(MyBaseSerializer):
    class Meta:
        model = Room
        fields = ('id', 'user_prompt', 'ai_response', 'created_at')
        
        