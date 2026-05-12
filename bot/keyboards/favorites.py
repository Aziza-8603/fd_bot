from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from main.models import Favorite
from asgiref.sync import sync_to_async


async def favorites_keyboard(user_id):
    from bot.handlers.cart import user_cart
    
    keyboard = []
    try:
        user = await sync_to_async(lambda: __import__('main.models', fromlist=['User']).User.objects.get(user_id=user_id))
        favorites = await sync_to_async(list)(Favorite.objects.filter(user=user).select_related('food'))
        
        for fav in favorites:
            keyboard.append([
                InlineKeyboardButton(
                    text=f"❤️ {fav.food.name}",
                    callback_data=f"fav_order_{fav.food.id}"
                )
            ])
        
        if keyboard:
            keyboard.append([
                InlineKeyboardButton(text="🗑️ Clear All", callback_data="clear_favorites")
            ])
        
    except Exception:
        pass
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard) if keyboard else None