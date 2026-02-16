# core/management/commands/create_test_data.py
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from core.models import User
from business.models import Role, BusinessElement, AccessRoleRule, UserRole

class Command(BaseCommand):
    help = 'Создание тестовых данных для демонстрации'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')
        
        # Создание ролей
        admin_role, _ = Role.objects.get_or_create(
            name='admin',
            defaults={'description': 'Администратор системы'}
        )
        manager_role, _ = Role.objects.get_or_create(
            name='manager',
            defaults={'description': 'Менеджер'}
        )
        user_role, _ = Role.objects.get_or_create(
            name='user',
            defaults={'description': 'Обычный пользователь'}
        )
        
        # Создание элементов бизнеса
        elements = [
            {'code': 'product', 'name': 'Товары', 'type': 'product'},
            {'code': 'user', 'name': 'Пользователи', 'type': 'user'},
            {'code': 'order', 'name': 'Заказы', 'type': 'order'},
            {'code': 'role', 'name': 'Роли', 'type': 'role'},
            {'code': 'permission', 'name': 'Права доступа', 'type': 'permission'},
        ]
        
        for elem in elements:
            BusinessElement.objects.get_or_create(
                code=elem['code'],
                defaults={
                    'name': elem['name'],
                    'element_type': elem['type']
                }
            )
        
        # Создание правил доступа
        product_elem = BusinessElement.objects.get(code='product')
        user_elem = BusinessElement.objects.get(code='user')
        role_elem = BusinessElement.objects.get(code='role')
        permission_elem = BusinessElement.objects.get(code='permission')
        
        # Права для админа
        AccessRoleRule.objects.get_or_create(
            role=admin_role,
            element=product_elem,
            defaults={
                'read_own': True, 'read_all': True,
                'create': True,
                'update_own': True, 'update_all': True,
                'delete_own': True, 'delete_all': True
            }
        )
        
        AccessRoleRule.objects.get_or_create(
            role=admin_role,
            element=user_elem,
            defaults={
                'read_own': True, 'read_all': True,
                'create': True,
                'update_own': True, 'update_all': True,
                'delete_own': True, 'delete_all': True
            }
        )
        
        AccessRoleRule.objects.get_or_create(
            role=admin_role,
            element=role_elem,
            defaults={
                'read_own': True, 'read_all': True,
                'create': True,
                'update_own': True, 'update_all': True,
                'delete_own': True, 'delete_all': True
            }
        )
        
        AccessRoleRule.objects.get_or_create(
            role=admin_role,
            element=permission_elem,
            defaults={
                'read_own': True, 'read_all': True,
                'create': True,
                'update_own': True, 'update_all': True,
                'delete_own': True, 'delete_all': True
            }
        )
        
        # Права для менеджера
        AccessRoleRule.objects.get_or_create(
            role=manager_role,
            element=product_elem,
            defaults={
                'read_own': True, 'read_all': True,
                'create': True,
                'update_own': True, 'update_all': True,
                'delete_own': False, 'delete_all': False
            }
        )
        
        # Права для обычного пользователя
        AccessRoleRule.objects.get_or_create(
            role=user_role,
            element=product_elem,
            defaults={
                'read_own': True, 'read_all': False,
                'create': True,
                'update_own': True, 'update_all': False,
                'delete_own': True, 'delete_all': False
            }
        )
        
        # Создание пользователей
        admin_user, _ = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Admin',
                'last_name': 'Adminov',
                'password': make_password('admin123'),
                'is_superuser': True,
                'is_staff': True
            }
        )
        
        manager_user, _ = User.objects.get_or_create(
            email='manager@example.com',
            defaults={
                'first_name': 'Manager',
                'last_name': 'Managerov',
                'password': make_password('manager123')
            }
        )
        
        regular_user, _ = User.objects.get_or_create(
            email='user@example.com',
            defaults={
                'first_name': 'User',
                'last_name': 'Userov',
                'password': make_password('user123')
            }
        )
        
        # Назначение ролей пользователям
        UserRole.objects.get_or_create(user=admin_user, role=admin_role)
        UserRole.objects.get_or_create(user=manager_user, role=manager_role)
        UserRole.objects.get_or_create(user=regular_user, role=user_role)
        
        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))