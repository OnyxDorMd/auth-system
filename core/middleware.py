# core/middleware.py
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from django.http import JsonResponse
import jwt
from django.conf import settings
from .models import User, Session
import logging

logger = logging.getLogger(__name__)

class CustomAuthenticationMiddleware(MiddlewareMixin):
    """Кастомная аутентификация через JWT или сессии"""
    
    def process_request(self, request):
        request.user = None
        
        # 1. Проверка Session ID в куках
        session_key = request.COOKIES.get('sessionid')
        if session_key:
            try:
                session = Session.objects.select_related('user').get(
                    session_key=session_key,
                    expires_at__gt=timezone.now()
                )
                request.user = session.user
                logger.info(f"User authenticated via session: {request.user.email}")
                return
            except Session.DoesNotExist:
                pass
        
        # 2. Проверка JWT в заголовке
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            try:
                payload = jwt.decode(
                    token, 
                    settings.SECRET_KEY, 
                    algorithms=['HS256']
                )
                user_id = payload.get('user_id')
                if user_id:
                    request.user = User.objects.get(id=user_id, is_active=True)
                    logger.info(f"User authenticated via JWT: {request.user.email}")
            except (jwt.InvalidTokenError, User.DoesNotExist) as e:
                logger.warning(f"JWT authentication failed: {e}")