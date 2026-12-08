from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home_view, name='home'),
    
    # Products
    path('products/', views.product_list_admin_view, name='products'),
    path('products/add/', views.product_add_view, name='product_add'),
    path('products/edit/<int:product_id>/', views.product_edit_view, name='product_edit'),
    path('products/delete/<int:product_id>/', views.product_delete_view, name='product_delete'),
    
    # Categories
    path('categories/', views.category_list_admin_view, name='categories'),
    path('categories/edit/<int:category_id>/', views.category_edit_view, name='category_edit'),
    path('categories/delete/<int:category_id>/', views.category_delete_view, name='category_delete'),
    
    # Inventory
    path('inventory/', views.inventory_admin_view, name='inventory'),
    path('inventory/restock/<int:product_id>/', views.restock_product_view, name='restock_product'),
    
    # Customers
    path('customers/', views.customer_list_admin_view, name='customers'),
    
    # Orders
    path('orders/', views.order_list_admin_view, name='orders'),
    path('orders/<str:order_number>/', views.order_detail_admin_view, name='order_detail'),
    
    # Sales analytics
    path('sales/', views.sales_analytics_view, name='sales'),
]
