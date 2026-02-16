# business/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from core.permissions import CustomPermission, permission_required
from core.models import User
from .models import Role, BusinessElement, AccessRoleRule, UserRole
from .serializers import (
    RoleSerializer, BusinessElementSerializer, 
    AccessRoleRuleSerializer, UserRoleSerializer
)
import logging

logger = logging.getLogger(__name__)

# Mock объекты для демонстрации
MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Товар 1', 'price': 100, 'owner_id': 1},
    {'id': 2, 'name': 'Товар 2', 'price': 200, 'owner_id': 2},
    {'id': 3, 'name': 'Товар 3', 'price': 300, 'owner_id': 1},
]

class ProductListView(APIView):
    """Демонстрационный список товаров"""
    element_code = 'product'
    action = 'list'
    
    def get(self, request):
        # Проверка аутентификации
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Проверка прав через кастомную систему
        permission = CustomPermission('product', 'list')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Фильтрация товаров в зависимости от прав
        try:
            user_roles = UserRole.objects.filter(user=request.user)
            can_view_all = False
            
            for user_role in user_roles:
                rule = AccessRoleRule.objects.get(
                    role=user_role.role,
                    element__code='product'
                )
                if rule.read_all:
                    can_view_all = True
                    break
            
            if can_view_all:
                products = MOCK_PRODUCTS
            else:
                # Только свои товары
                products = [p for p in MOCK_PRODUCTS if p['owner_id'] == request.user.id]
            
            return Response(products)
            
        except Exception as e:
            logger.error(f"Product list error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ProductDetailView(APIView):
    """Детальная информация о товаре"""
    element_code = 'product'
    action = 'retrieve'
    
    def get(self, request, product_id):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Поиск товара
        product = next((p for p in MOCK_PRODUCTS if p['id'] == product_id), None)
        if not product:
            return Response(
                {'error': 'Товар не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Проверка прав на объект
        permission = CustomPermission('product', 'retrieve')
        if not permission.has_object_permission(request, self, product):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return Response(product)

# Админские views для управления правами
class RoleListView(APIView):
    """Управление ролями (только для админов)"""
    element_code = 'role'
    action = 'list'
    
    def get(self, request):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('role', 'list')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        roles = Role.objects.all()
        return Response(RoleSerializer(roles, many=True).data)
    
    def post(self, request):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('role', 'create')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RoleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AccessRuleView(APIView):
    """Управление правилами доступа"""
    element_code = 'permission'
    action = 'list'
    
    def get(self, request):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('permission', 'list')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        rules = AccessRoleRule.objects.all()
        return Response(AccessRoleRuleSerializer(rules, many=True).data)
    
    def post(self, request):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('permission', 'create')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = AccessRoleRuleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, rule_id):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('permission', 'update')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            rule = AccessRoleRule.objects.get(id=rule_id)
        except AccessRoleRule.DoesNotExist:
            return Response(
                {'error': 'Правило не найдено'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = AccessRoleRuleSerializer(rule, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, rule_id):
        if not request.user:
            return Response(
                {'error': 'Не авторизован'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        permission = CustomPermission('permission', 'delete')
        if not permission.has_permission(request, self):
            return Response(
                {'error': 'Доступ запрещен'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            rule = AccessRoleRule.objects.get(id=rule_id)
            rule.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except AccessRoleRule.DoesNotExist:
            return Response(
                {'error': 'Правило не найдено'},
                status=status.HTTP_404_NOT_FOUND
            )