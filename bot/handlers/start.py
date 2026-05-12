from aiogram import Router
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from bot.keyboards.reply import menu_keyboard
from bot.config import MINIAPP_URL

router = Router()


@router.message(Command("start"))
async def start_handler(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Open Mini App 🍔", url=MINIAPP_URL)]
    ])
    
    await message.answer(
        "Welcome to Food Delivery Bot! 🍔\n\n"
        "Click below to open the mini app in your browser!",
        reply_markup=keyboard
    )

