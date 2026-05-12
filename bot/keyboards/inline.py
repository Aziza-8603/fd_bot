from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from main.models import Category
from asgiref.sync import sync_to_async


async def categories_keyboard():

    categories = await sync_to_async(list)(Category.objects.all())

    keyboard = []

    for category in categories:
        keyboard.append([
            InlineKeyboardButton(
                text=category.name,
                callback_data=f"category_{category.id}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)