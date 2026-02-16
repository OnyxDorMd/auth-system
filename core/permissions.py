# core/permissions.py
from venv import logger
from rest_framework.permissions import BasePermission
from business.models import UserRole, AccessRoleRule, BusinessElement
from django.apps import apps

import logging

logger = logging.getLogger(__name__)

class CustomPermission(BasePermission):
    """
    Кастомная система авторизации на основе ролей и правил доступа
    """
    
    def __init__(self, element_code=None, action=None):
        self.element_code = element_code
        self.action = action
    
    def has_permission(self, request, view):
        # Если пользователь не аутентифицирован - 401
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Суперпользователь имеет все права
        if request.user.is_superuser:
            return True
        
        # Получаем код элемента и действие из view если не указаны
        element_code = self.element_code or getattr(view, 'element_code', None)
        action = self.action or getattr(view, 'action', None)
        
        if not element_code or not action:
            return True  # Если нет ограничений - разрешаем
        
        return self.check_permission(request.user, element_code, action)
    
    def has_object_permission(self, request, view, obj):
        # Проверка прав на конкретный объект
        if request.user.is_superuser:
            return True
        
        element_code = self.element_code or getattr(view, 'element_code', None)
        action = self.action or getattr(view, 'action', None)
        
        return self.check_object_permission(request.user, obj, element_code, action)
    
    def check_permission(self, user, element_code, action):
        """Проверка общих прав"""
        try:
            # Получаем все роли пользователя
            user_roles = UserRole.objects.filter(user=user).select_related('role')
            
            for user_role in user_roles:
                try:
                    # Ищем правило для роли и элемента
                    rule = AccessRoleRule.objects.get(
                        role=user_role.role,
                        element__code=element_code
                    )
                    
                    # Проверяем нужное действие
                    if action in ['create'] and rule.create:
                        return True
                    elif action in ['list', 'retrieve'] and (rule.read_own or rule.read_all):
                        return True
                    elif action in ['update', 'partial_update'] and (rule.update_own or rule.update_all):
                        return True
                    elif action in ['destroy'] and (rule.delete_own or rule.delete_all):
                        return True
                        
                except AccessRoleRule.DoesNotExist:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Permission check error: {e}")
            return False
    
    def check_object_permission(self, user, obj, element_code, action):
        """Проверка прав на конкретный объект"""
        try:
            user_roles = UserRole.objects.filter(user=user).select_related('role')
            
            for user_role in user_roles:
                try:
                    rule = AccessRoleRule.objects.get(
                        role=user_role.role,
                        element__code=element_code
                    )
                    
                    # Проверяем владельца объекта (предполагаем поле owner или created_by)
                    owner = getattr(obj, 'owner', None) or getattr(obj, 'created_by', None) or getattr(obj, 'user', None)
                    is_owner = owner and owner.id == user.id
                    
                    if action in ['retrieve']:
                        if rule.read_all or (rule.read_own and is_owner):
                            return True
                    elif action in ['update', 'partial_update']:
                        if rule.update_all or (rule.update_own and is_owner):
                            return True
                    elif action in ['destroy']:
                        if rule.delete_all or (rule.delete_own and is_owner):
                            return True
                            
                except AccessRoleRule.DoesNotExist:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Object permission check error: {e}")
            return False

def permission_required(element_code, action):
    """Декоратор для проверки разрешений"""
    def decorator(view_func):
        view_func.element_code = element_code
        view_func.action = action
        return view_func
    return decorator