from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/categories/', views.get_categories, name='get_categories'),
    path('api/foods/', views.get_foods, name='get_foods'),
    path('api/favorites/', views.get_favorites, name='get_favorites'),
    path('api/favorites/toggle/', views.toggle_favorite, name='toggle_favorite'),
    path('api/user/', views.get_user, name='get_user'),
    path('api/user/register/', views.register_user, name='register_user'),
    path('api/orders/', views.get_user_orders, name='get_user_orders'),
    path('api/orders/create/', views.create_order, name='create_order'),
]