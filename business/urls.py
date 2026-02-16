from django.urls import path
from . import views

urlpatterns = [
    # Публичные/защищенные endpoints
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/<int:product_id>/', views.ProductDetailView.as_view(), name='product-detail'),
    
    # Админские endpoints
    path('admin/roles/', views.RoleListView.as_view(), name='role-list'),
    path('admin/rules/', views.AccessRuleView.as_view(), name='rule-list'),
    path('admin/rules/<int:rule_id>/', views.AccessRuleView.as_view(), name='rule-detail'),
]