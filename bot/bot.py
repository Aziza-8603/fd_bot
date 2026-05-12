import os
import django

# Initialize Django before importing models
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from aiogram import Bot, Dispatcher
from .config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()