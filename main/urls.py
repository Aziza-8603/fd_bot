from .views import (
    food_list, restaurant_list, category_list, order_list, order_item_list, 
    create_restaurant, create_category, create_food, create_order, create_order_item,
    user_orders, order_details, confirm_order
)
from django.urls import path

urlpatterns = [
    # List views
    path('restaurants/', restaurant_list, name='restaurant-list'),
    path('categories/', category_list, name='category-list'),
    path('foods/', food_list, name='food-list'),
    path('orders/', order_list, name='order-list'),
    path('order-items/', order_item_list, name='order-item-list'),  
    
    # Create views
    path('restaurants/create/', create_restaurant, name='create-restaurant'),
    path('categories/create/', create_category, name='create-category'),
    path('foods/create/', create_food, name='create-food'),
    path('orders/create/', create_order, name='create-order'),
    path('order-items/create/', create_order_item, name='create-order-item'),
    
    # Bot-specific endpoints
    path('users/<int:user_id>/orders/', user_orders, name='user-orders'),
    path('orders/<int:order_id>/', order_details, name='order-details'),
    path('orders/<int:order_id>/confirm/', confirm_order, name='confirm-order'),
]