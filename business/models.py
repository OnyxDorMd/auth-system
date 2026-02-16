from django.db import models
from core.models import User

class Role(models.Model):
    """Роли пользователей"""
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'
    
    def __str__(self):
        return self.name

class UserRole(models.Model):
    """Назначение ролей пользователям"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'role')
        verbose_name = 'Роль пользователя'
        verbose_name_plural = 'Роли пользователей'

class BusinessElement(models.Model):
    """Элементы бизнес-приложения (ресурсы)"""
    ELEMENT_TYPES = [
        ('user', 'Пользователи'),
        ('product', 'Товары'),
        ('order', 'Заказы'),
        ('role', 'Роли'),
        ('permission', 'Права доступа'),
    ]
    
    name = models.CharField(max_length=100, verbose_name='Название')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    element_type = models.CharField(max_length=20, choices=ELEMENT_TYPES, verbose_name='Тип')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    class Meta:
        verbose_name = 'Элемент бизнеса'
        verbose_name_plural = 'Элементы бизнеса'
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class AccessRoleRule(models.Model):
    """Правила доступа ролей к элементам"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='access_rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE)
    
    # Права на чтение
    read_own = models.BooleanField(default=False, verbose_name='Чтение своих')
    read_all = models.BooleanField(default=False, verbose_name='Чтение всех')
    
    # Права на создание
    create = models.BooleanField(default=False, verbose_name='Создание')
    
    # Права на обновление
    update_own = models.BooleanField(default=False, verbose_name='Обновление своих')
    update_all = models.BooleanField(default=False, verbose_name='Обновление всех')
    
    # Права на удаление
    delete_own = models.BooleanField(default=False, verbose_name='Удаление своих')
    delete_all = models.BooleanField(default=False, verbose_name='Удаление всех')
    
    class Meta:
        unique_together = ('role', 'element')
        verbose_name = 'Правило доступа'
        verbose_name_plural = 'Правила доступа'
    
    def __str__(self):
        return f"{self.role.name} -> {self.element.name}"