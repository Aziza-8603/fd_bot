from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Menu 🍔"), KeyboardButton(text="Cart 🛒")],
        [KeyboardButton(text="Favorites ❤️"), KeyboardButton(text="My Orders 📋")],
        [KeyboardButton(text="Checkout 🛍️"), KeyboardButton(text="Register 📝")]
    ],
    resize_keyboard=True
)