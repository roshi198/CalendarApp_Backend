from rest_framework import serializers
from .models import Room, Response
from openai_agent import OpenAIAgent
import json

class AIGenerator:


    def generate_ai_response(user_prompt, context, confirm):
        while True: 
            response = OpenAIAgent.get_response(user_prompt, context, confirm)
            if (response != ""):
                break
        return response
    
    def generate_ai_extraction(user_prompt, context):
            while True: 
                response = OpenAIAgent.get_extraction(user_prompt, context)
                if (response != ""):
                    break
            return response
    

class RequestBaseSerializer(serializers.ModelSerializer):
    user_prompt = serializers.CharField()
    get_conversation = serializers.CharField()
    get_confirm = serializers.BooleanField()
    ai_response = serializers.CharField(read_only=True)
    day = serializers.CharField(read_only=True)
    month = serializers.CharField(read_only=True)
    year = serializers.CharField(read_only=True)
    need_context = serializers.BooleanField(read_only=True)
    need_confirm = serializers.BooleanField(read_only=True)
    event_context = serializers.CharField(read_only=True)

    def create(self, validated_data):
        user_prompt = validated_data.get('user_prompt')
        get_conversation = validated_data.get('get_conversation')
        get_confirm = validated_data.get('get_confirm')
        generated_list = json.loads(AIGenerator.generate_ai_response(user_prompt, get_conversation, get_confirm))

        validated_data['ai_response'] = generated_list["response"]
        validated_data['need_context'] = generated_list["need_context"]
        validated_data['need_confirm'] = generated_list["need_confirm"]
        validated_data['event_context'] = generated_list["event_context"]
        validated_data['day'] = generated_list["day"]
        validated_data['month'] = generated_list["month"]
        validated_data['year'] = generated_list["year"]
        
        return super().create(validated_data)

    class Meta:
        pass

class ResponseBaseSerializer(serializers.ModelSerializer):
    user_prompt = serializers.CharField()
    get_conversation = serializers.CharField()
    context = serializers.IntegerField(read_only=True)
    day = serializers.IntegerField(read_only=True)
    month = serializers.IntegerField(read_only=True)
    year = serializers.IntegerField(read_only=True)
    hours = serializers.IntegerField(read_only=True)
    minutes = serializers.IntegerField(read_only=True)

    def create(self, validated_data):
        user_prompt = validated_data.get('user_prompt')
        get_conversation = validated_data.get('get_conversation')
        generated_list = json.loads(AIGenerator.generate_ai_extraction(user_prompt, get_conversation))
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
        fields = ('id', 'user_prompt', 'get_conversation', 'day', 'month', 'year', 'get_confirm', 'ai_response', "need_context", "need_confirm", 'event_context', 'created_at')
        

class ResponseSerializer(ResponseBaseSerializer):
    class Meta:
        model = Response
        fields = ('id', 'user_prompt', 'context', 'day', 'month', 'year', 'hours', 'minutes', 'created_at')