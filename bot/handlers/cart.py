from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from asgiref.sync import sync_to_async
from main.models import Food

router = Router()

# Store user carts in memory: {user_id: {food_id: quantity}}
user_cart = {}


@router.message(lambda message: message.text == "Cart 🛒")
async def show_cart(message: Message):
    user_id = message.from_user.id
    cart = user_cart.get(user_id, {})

    if not cart:
        await message.answer("Your cart is empty. 🛒")
        return

    try:
        # Get food items with their details
        food_items = await sync_to_async(list)(Food.objects.filter(id__in=cart.keys()))
        food_dict = {food.id: food for food in food_items}

        text = "📦 Your Cart:\n\n"
        total_price = 0

        for food_id, quantity in cart.items():
            food = food_dict.get(food_id)
            if food:
                item_total = float(food.price) * quantity
                total_price += item_total
                text += f"• {food.name}\n  Qty: {quantity} × ${food.price} = ${item_total:.2f}\n\n"

        text += f"💰 Total: ${total_price:.2f}"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Checkout 🛍️", callback_data="checkout")],
            [InlineKeyboardButton(text="Continue Shopping 🍔", callback_data="continue_shopping")]
        ])

        await message.answer(text, reply_markup=keyboard)
    except Exception as e:
        await message.answer(f"❌ Error loading cart: {str(e)}")


@router.callback_query(F.data == "continue_shopping")
async def continue_shopping_callback(callback_query: CallbackQuery):
    await callback_query.answer("🍔 Returning to menu...")
    await callback_query.message.edit_text("📋 Select an option from the menu below.")


@router.callback_query(F.data.startswith("add_to_cart_"))
async def add_to_cart_callback(callback_query: CallbackQuery):
    try:
        food_id = int(callback_query.data.split("_")[3])
        user_id = callback_query.from_user.id

        # Get food details
        food = await sync_to_async(lambda: Food.objects.get(id=food_id))()

        # Initialize user cart if not exists
        if user_id not in user_cart:
            user_cart[user_id] = {}

        # Add or increment quantity
        if food_id in user_cart[user_id]:
            user_cart[user_id][food_id] += 1
        else:
            user_cart[user_id][food_id] = 1

        await callback_query.answer(f"✅ Added {food.name} to cart!", show_alert=False)
    except Exception as e:
        await callback_query.answer(f"❌ Error adding to cart: {str(e)}", show_alert=True)