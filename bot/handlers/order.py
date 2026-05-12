from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from asgiref.sync import sync_to_async
from main.models import Order, OrderItem, Food, User
from bot.handlers.cart import user_cart

router = Router()


@router.message(lambda message: message.text == "Checkout 🛍️")
async def create_order_from_message(message: Message):
    await checkout_handler(message)


@router.callback_query(F.data == "checkout")
async def checkout_callback(callback_query: CallbackQuery):
    await checkout_handler(callback_query.message, callback_query)


async def checkout_handler(message: Message, callback_query=None):
    user_id = message.from_user.id
    
    # Check if user is registered
    user = await sync_to_async(User.objects.filter(user_id=user_id).first)()
    
    if not user:
        response = "❌ Please register first before checkout!\n\n" \
                  "Use the 'Register 📝' button or /start command to register."
        if callback_query:
            await callback_query.message.edit_text(response)
        else:
            await message.answer(response)
        return
    
    cart = user_cart.get(user_id, {})

    if not cart:
        await message.answer("Your cart is empty! Add items before checkout. 🛒")
        return

    try:
        # Create order
        order = await sync_to_async(Order.objects.create)(user_id=user_id)

        # Get food details to calculate prices
        food_ids = list(cart.keys())
        foods = await sync_to_async(list)(Food.objects.filter(id__in=food_ids))
        food_dict = {food.id: food for food in foods}

        # Create order items
        total_price = 0
        order_text = f"✅ Order #{order.id} Created!\n\n"
        order_text += f"👤 Delivery To:\n"
        order_text += f"Name: {user.name}\n"
        order_text += f"Phone: {user.phone_number}\n"
        order_text += f"Location: {user.location}\n\n"
        order_text += f"📦 Items:\n"

        for food_id, quantity in cart.items():
            food = food_dict.get(food_id)
            if food:
                await sync_to_async(OrderItem.objects.create)(
                    order=order,
                    food=food,
                    quantity=quantity
                )
                item_total = float(food.price) * quantity
                total_price += item_total
                order_text += f"• {food.name} × {quantity} = ${item_total:.2f}\n"

        order_text += f"\n💰 Total: ${total_price:.2f}\n"
        order_text += f"⏳ Status: Pending confirmation\n"
        order_text += f"🔗 Order ID: {order.id}"

        # Clear user cart
        user_cart[user_id] = {}

        if callback_query:
            await callback_query.message.edit_text(order_text)
        else:
            await message.answer(order_text)

    except Exception as e:
        await message.answer(f"❌ Error creating order: {str(e)}")


@router.message(lambda message: message.text == "My Orders 📋")
async def my_orders_handler(message: Message):
    user_id = message.from_user.id

    try:
        orders = await sync_to_async(list)(
            Order.objects.filter(user_id=user_id).order_by('-created_at')
        )

        if not orders:
            await message.answer("You have no orders yet. 📋")
            return

        text = "📋 Your Orders:\n\n"
        for order in orders[:10]:  # Show last 10 orders
            status = "✅ Confirmed" if order.is_confirmed else "⏳ Pending"
            text += f"Order #{order.id} - {status}\n"
            text += f"  Date: {order.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"

        await message.answer(text)

    except Exception as e:
        await message.answer(f"❌ Error fetching orders: {str(e)}")