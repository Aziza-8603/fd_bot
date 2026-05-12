from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from asgiref.sync import sync_to_async
from main.models import Food, User, Favorite
from bot.handlers.cart import user_cart

router = Router()


@router.message(lambda message: message.text == "Favorites ❤️")
@router.message(Command("favorites"))
async def favorites_handler(message: Message):
    user_id = message.from_user.id
    
    try:
        user = await sync_to_async(lambda: User.objects.get(user_id=user_id))()
        favorites = await sync_to_async(list)(Favorite.objects.filter(user=user).select_related('food'))
        
        if not favorites:
            await message.answer("You have no favorites yet.\nAdd items from the menu!")
            return
        
        text = "❤️ Your Favorites:\n\n"
        for i, fav in enumerate(favorites, 1):
            food = fav.food
            text += f"{i}. {food.name} - ${food.price}\n"
        
        text += "\nTap any item to add to cart!"
        
        keyboard = []
        for fav in favorites:
            keyboard.append([
                InlineKeyboardButton(text=f"Add {fav.food.name}", callback_data=f"fav_add_{fav.food.id}")
            ])
        
        await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard))
        
    except User.DoesNotExist:
        await message.answer("Please register first! /start")
    except Exception as e:
        await message.answer(f"❌ Error: {str(e)}")


@router.callback_query(F.data.startswith("fav_add_"))
async def add_favorite_to_cart(callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    food_id = int(callback_query.data.split("_")[-1])
    
    try:
        food = await sync_to_async(lambda: Food.objects.get(id=food_id))()
        
        if user_id not in user_cart:
            user_cart[user_id] = {}
        
        user_cart[user_id][food_id] = user_cart[user_id].get(food_id, 0) + 1
        
        await callback_query.answer(f"✅ {food.name} added to cart!", show_alert=False)
        
    except Food.DoesNotExist:
        await callback_query.answer("Item not found!", show_alert=True)
    except Exception as e:
        await callback_query.answer(f"Error: {str(e)}", show_alert=True)


@router.callback_query(F.data == "remove_favorite")
async def remove_favorite_handler(callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    
    try:
        user = await sync_to_async(lambda: User.objects.get(user_id=user_id))()
        fav_id = int(callback_query.data.split("_")[-1])
        
        await sync_to_async(lambda: Favorite.objects.filter(user=user, food_id=fav_id).delete())()
        
        await callback_query.answer("❤️ Removed from favorites!")
        
    except Exception as e:
        await callback_query.answer(f"Error: {str(e)}", show_alert=True)


async def add_to_favorites(user_id, food_id):
    try:
        user = await sync_to_async(lambda: User.objects.get(user_id=user_id))()
        food = await sync_to_async(lambda: Food.objects.get(id=food_id))()
        
        await sync_to_async(lambda: Favorite.objects.get_or_create(user=user, food=food))()
        
        return True
    except Exception:
        return False


async def remove_from_favorites(user_id, food_id):
    try:
        user = await sync_to_async(lambda: User.objects.get(user_id=user_id))()
        
        await sync_to_async(lambda: Favorite.objects.filter(user=user, food_id=food_id).delete())()
        
        return True
    except Exception:
        return False


async def is_favorite(user_id, food_id):
    try:
        user = await sync_to_async(lambda: User.objects.get(user_id=user_id))()
        return await sync_to_async(lambda: Favorite.objects.filter(user=user, food_id=food_id).exists())()
    except Exception:
        return False