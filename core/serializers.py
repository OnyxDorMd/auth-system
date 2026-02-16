# core/serializers.py
from rest_framework import serializers
from .models import User
from business.models import Role, BusinessElement, AccessRoleRule, UserRole

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'patronymic', 'is_active', 'created_at']
        read_only_fields = ['id', 'is_active', 'created_at']

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

