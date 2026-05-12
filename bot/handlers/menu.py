from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from main.models import Food, Category
from aiogram.filters import Command
from asgiref.sync import sync_to_async
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from bot.handlers.cart import user_cart
from bot.handlers.favorites import add_to_favorites, remove_from_favorites, is_favorite
from bot.keyboards.inline import categories_keyboard


router = Router()


@router.message(lambda message: message.text == "Menu 🍔")
@router.message(Command("menu"))
async def menu_handler(message: Message):
    try:
        # Get categories
        categories = await sync_to_async(list)(Category.objects.all())

        if not categories:
            await message.answer("Menu is empty.")
            return

        # Show categories
        keyboard = await categories_keyboard()
        await message.answer("🍔 Select a category:", reply_markup=keyboard)
                
    except Exception as e:
        await message.answer(f"❌ Error loading menu: {str(e)}")


@router.callback_query(F.data.startswith("category_"))
async def category_handler(callback_query: CallbackQuery):
    try:
        category_id = int(callback_query.data.split("_")[1])
        
        # Get foods in this category
        foods = await sync_to_async(list)(Food.objects.filter(category_id=category_id))

        if not foods:
            await callback_query.answer("No items in this category")
            return

        # Show foods with add to cart buttons
        for food in foods:
            try:
                # Check if already in favorites
                user_id = callback_query.from_user.id
                is_fav = await is_favorite(user_id, food.id)
                fav_text = "❤️" if is_fav else "🤍"
                
                # Create keyboard with add to cart and favorites buttons
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Add to Cart 🛒", callback_data=f"add_to_cart_{food.id}")],
                    [InlineKeyboardButton(text=f"{fav_text} Favorites", callback_data=f"toggle_fav_{food.id}")]
                ])

                photo = FSInputFile(food.image.path)
                await callback_query.message.answer_photo(
                    photo=photo,
                    caption=f"<b>{food.name}</b>\n💵 Price: ${food.price}",
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            except FileNotFoundError:
                # If image file doesn't exist, send text instead
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Add to Cart 🛒", callback_data=f"add_to_cart_{food.id}")],
                    [InlineKeyboardButton(text="🤍 Favorites", callback_data=f"toggle_fav_{food.id}")]
                ])
                await callback_query.message.answer(
                    f"<b>{food.name}</b>\n💵 Price: ${food.price}",
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            except Exception as e:
                await callback_query.message.answer(f"Error loading {food.name}: {str(e)}")

        await callback_query.answer()
                
    except Exception as e:
        await callback_query.answer(f"❌ Error loading category: {str(e)}", show_alert=True)


@router.callback_query(F.data.startswith("add_to_cart_"))
async def add_to_cart_handler(callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    
    try:
        food_id = int(callback_query.data.split("_")[-1])

        # Initialize cart for user if not exists
        if user_id not in user_cart:
            user_cart[user_id] = {}

        # Get food item
        food = await sync_to_async(Food.objects.get)(id=food_id)

        # Add to cart or increment quantity
        if food_id in user_cart[user_id]:
            user_cart[user_id][food_id] += 1
        else:
            user_cart[user_id][food_id] = 1

        await callback_query.answer(f"✅ {food.name} added to cart!")

    except Food.DoesNotExist:
        await callback_query.answer("❌ Food item not found!")
    except Exception as e:
        await callback_query.answer(f"❌ Error: {str(e)}")


@router.callback_query(F.data.startswith("toggle_fav_"))
async def toggle_favorite_handler(callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    food_id = int(callback_query.data.split("_")[-1])
    
    try:
        # Check if already favorite
        is_fav = await is_favorite(user_id, food_id)
        
        if is_fav:
            await remove_from_favorites(user_id, food_id)
            await callback_query.answer("💔 Removed from favorites!")
            # Update button text
            await callback_query.message.edit_reply_markup(
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Add to Cart 🛒", callback_data=f"add_to_cart_{food_id}")],
                    [InlineKeyboardButton(text="🤍 Favorites", callback_data=f"toggle_fav_{food_id}")]
                ])
            )
        else:
            await add_to_favorites(user_id, food_id)
            await callback_query.answer("❤️ Added to favorites!")
            # Update button text
            await callback_query.message.edit_reply_markup(
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Add to Cart 🛒", callback_data=f"add_to_cart_{food_id}")],
                    [InlineKeyboardButton(text="❤️ Favorites", callback_data=f"toggle_fav_{food_id}")]
                ])
            )
            
    except Exception as e:
        await callback_query.answer(f"Error: {str(e)}", show_alert=True)