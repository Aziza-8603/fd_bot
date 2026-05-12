from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json

from main.models import User, Food, Category, Order, OrderItem, Favorite


def index(request):
    return render(request, 'miniapp/index.html')


@require_http_methods(["GET"])
def get_categories(request):
    categories = Category.objects.all()
    data = [{'id': c.id, 'name': c.name} for c in categories]
    return JsonResponse({'categories': data})


@require_http_methods(["GET"])
def get_foods(request):
    category_id = request.GET.get('category_id')
    if category_id:
        foods = Food.objects.filter(category_id=category_id)
    else:
        foods = Food.objects.all()
    
    data = []
    for f in foods:
        image_url = None
        if f.image:
            image_url = f.image.url
        data.append({
            'id': f.id,
            'name': f.name,
            'price': str(f.price),
            'category': f.category.name,
            'image': image_url
        })
    
    return JsonResponse({'foods': data})


@require_http_methods(["GET"])
def get_favorites(request):
    user_id = request.GET.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'user_id required'}, status=400)
    
    try:
        user = User.objects.get(user_id=user_id)
        favorites = Favorite.objects.filter(user=user).select_related('food')
        data = []
        for f in favorites:
            image_url = None
            if f.food.image:
                image_url = f.food.image.url
            data.append({
                'id': f.food.id,
                'name': f.food.name,
                'price': str(f.food.price),
                'image': image_url
            })
        return JsonResponse({'favorites': data})
    except User.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def toggle_favorite(request):
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        food_id = data.get('food_id')
        
        user = User.objects.get(user_id=user_id)
        food = Food.objects.get(id=food_id)
        
        fav, created = Favorite.objects.get_or_create(user=user, food=food)
        if not created:
            fav.delete()
            return JsonResponse({'status': 'removed'})
        
        return JsonResponse({'status': 'added'})
    except User.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)
    except Food.DoesNotExist:
        return JsonResponse({'error': 'Food not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def get_user(request):
    user_id = request.GET.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'user_id required'}, status=400)
    
    try:
        user = User.objects.get(user_id=user_id)
        return JsonResponse({
            'id': user.id,
            'user_id': user.user_id,
            'name': user.name,
            'phone_number': user.phone_number,
            'location': user.location
        })
    except User.DoesNotExist:
        return JsonResponse({'exists': False})


@csrf_exempt
@require_http_methods(["POST"])
def register_user(request):
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        name = data.get('name')
        phone_number = data.get('phone_number')
        location = data.get('location')
        
        if not name or not phone_number or not location:
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        user, created = User.objects.update_or_create(
            user_id=user_id,
            defaults={
                'name': name,
                'phone_number': phone_number,
                'location': location
            }
        )
        
        return JsonResponse({
            'id': user.id,
            'name': user.name,
            'created': created
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def get_user_orders(request):
    user_id = request.GET.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'user_id required'}, status=400)
    
    orders = Order.objects.filter(user_id=user_id).order_by('-created_at')
    data = []
    
    for order in orders:
        items = OrderItem.objects.filter(order=order).select_related('food')
        order_data = {
            'id': order.id,
            'user_id': order.user_id,
            'created_at': order.created_at.isoformat(),
            'is_confirmed': order.is_confirmed,
            'items': [{
                'food': item.food.name,
                'quantity': item.quantity,
                'price': str(item.food.price)
            } for item in items]
        }
        data.append(order_data)
    
    return JsonResponse({'orders': data})


@csrf_exempt
@require_http_methods(["POST"])
def create_order(request):
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        items = data.get('items', [])
        
        if not items:
            return JsonResponse({'error': 'No items'}, status=400)
        
        order = Order.objects.create(user_id=user_id)
        
        for item in items:
            food = Food.objects.get(id=item['food_id'])
            OrderItem.objects.create(
                order=order,
                food=food,
                quantity=item.get('quantity', 1)
            )
        
        return JsonResponse({
            'order_id': order.id,
            'status': 'pending'
        })
    except Food.DoesNotExist:
        return JsonResponse({'error': 'Food not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)