from django.shortcuts import render
from .models import Restaurant, Category, Food, Order, OrderItem    
from .serializers import RestaurantSerializer, CategorySerializer, FoodSerializer, OrderSerializer, OrderItemSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status


# data list views

@api_view(['GET'])
def restaurant_list(request):
    restaurants = Restaurant.objects.all()
    serializer = RestaurantSerializer(restaurants, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def food_list(request):
    foods = Food.objects.all()
    serializer = FoodSerializer(foods, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def order_list(request):
    orders = Order.objects.all()
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def order_item_list(request):
    order_items = OrderItem.objects.all()
    serializer = OrderItemSerializer(order_items, many=True)
    return Response(serializer.data)



# data creation views

@api_view(['POST'])
def create_restaurant(request):
    serializer = RestaurantSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(['POST'])
def create_category(request):
    serializer = CategorySerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(['POST'])
def create_food(request):
    serializer = FoodSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)      

@api_view(['POST'])
def create_order(request):
    serializer = OrderSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(['POST'])
def create_order_item(request):
    serializer = OrderItemSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


# Bot-specific endpoints

@api_view(['GET'])
def user_orders(request, user_id):
    """Get all orders for a specific user"""
    orders = Order.objects.filter(user_id=user_id).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def order_details(request, order_id):
    """Get detailed order information with items"""
    try:
        order = Order.objects.get(id=order_id)
        items = OrderItem.objects.filter(order=order)
        
        response_data = {
            'order': OrderSerializer(order).data,
            'items': OrderItemSerializer(items, many=True).data
        }
        return Response(response_data)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=404)

@api_view(['PATCH'])
def confirm_order(request, order_id):
    """Admin endpoint to confirm an order"""
    try:
        order = Order.objects.get(id=order_id)
        order.is_confirmed = True
        order.save()
        return Response({'status': 'Order confirmed', 'order': OrderSerializer(order).data})
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=404)


