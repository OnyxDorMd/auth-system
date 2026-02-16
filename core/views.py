# core/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from datetime import timedelta
import jwt
from django.conf import settings
import uuid
from .models import User, Session
from .serializers import UserSerializer, LoginSerializer
import logging

logger = logging.getLogger(__name__)

class RegisterView(APIView):
    """Регистрация нового пользователя"""
    
    def post(self, request):
        try:
            data = request.data
            
            # Проверка паролей
            if data.get('password') != data.get('password_confirm'):
                return Response(
                    {'error': 'Пароли не совпадают'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Создание пользователя
            user = User.objects.create_user(
                email=data.get('email'),
                password=data.get('password'),
                first_name=data.get('first_name'),
                last_name=data.get('last_name'),
                patronymic=data.get('patronymic', '')
            )
            
            return Response(
                UserSerializer(user).data,
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

class LoginView(APIView):
    """Вход в систему"""
    
    def post(self, request):
        try:
            data = request.data
            email = data.get('email')
            password = data.get('password')
            
            # Поиск пользователя
            try:
                user = User.objects.get(email=email, is_active=True)
            except User.DoesNotExist:
                return Response(
                    {'error': 'Неверный email или пароль'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # Проверка пароля
            if not user.check_password(password):
                return Response(
                    {'error': 'Неверный email или пароль'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # Создание сессии
            session = Session.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(days=7),
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            # Создание JWT токена
            token = jwt.encode(
                {
                    'user_id': user.id,
                    'email': user.email,
                    'exp': timezone.now() + timedelta(hours=24)
                },
                settings.SECRET_KEY,
                algorithm='HS256'
            )
            
            response = Response({
                'user': UserSerializer(user).data,
                'token': token
            })
            
            # Установка cookie с сессией
            response.set_cookie(
                'sessionid',
                session.session_key,
                expires=session.expires_at,
                httponly=True,
                secure=False,  # True в production с HTTPS
                samesite='Lax'
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class LogoutView(APIView):
    """Выход из системы"""
    
    def post(self, request):
        try:
            # Удаление сессии из куки
            session_key = request.COOKIES.get('sessionid')
            if session_key:
                Session.objects.filter(session_key=session_key).delete()
            
            response = Response({'message': 'Успешный выход'})
            response.delete_cookie('sessionid')
            return response
            
        except Exception as e:
            logger.error(f"Logout error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ProfileView(APIView):
    """Управление профилем пользователя"""
    
    def get(self, request):
        """Получение профиля"""
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        return Response(UserSerializer(request.user).data)
    
    def put(self, request):
        """Обновление профиля"""
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        user = request.user
        data = request.data
        
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.patronymic = data.get('patronymic', user.patronymic)
        
        if data.get('password'):
            user.password = make_password(data['password'])
        
        user.save()
        
        return Response(UserSerializer(user).data)
    
    def delete(self, request):
        """Мягкое удаление аккаунта"""
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Мягкое удаление
        request.user.is_active = False
        request.user.save()
        
        # Удаление сессий
        Session.objects.filter(user=request.user).delete()
        
        response = Response({'message': 'Аккаунт деактивирован'})
        response.delete_cookie('sessionid')
        
        return response