from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from asgiref.sync import sync_to_async
from bot.states.order_states import RegistrationStates
from bot.keyboards.reply import menu_keyboard
from main.models import User

router = Router()


@router.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    # Check if user is already registered
    user = await sync_to_async(User.objects.filter(user_id=user_id).first)()
    
    if user:
        # User already registered, show menu
        await message.answer(
            "🍕 Welcome back to Food Delivery Bot! 🍕\n\n"
            "Browse our menu, add items to your cart, and place orders!\n\n"
            "What would you like to do?",
            reply_markup=menu_keyboard
        )
    else:
        # User not registered, start registration
        await message.answer(
            "🍕 Welcome to Food Delivery Bot! 🍕\n\n"
            "Before we proceed, let's register your details.\n\n"
            "Please enter your name:"
        )
        await state.set_state(RegistrationStates.waiting_for_name)


@router.message(StateFilter(RegistrationStates.waiting_for_name))
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Thanks! Now please enter your phone number:")
    await state.set_state(RegistrationStates.waiting_for_phone)


@router.message(StateFilter(RegistrationStates.waiting_for_phone))
async def process_phone(message: Message, state: FSMContext):
    await state.update_data(phone_number=message.text)
    await message.answer("Got it! Now please enter your location:")
    await state.set_state(RegistrationStates.waiting_for_address)


@router.message(StateFilter(RegistrationStates.waiting_for_address))
async def process_address(message: Message, state: FSMContext):
    user_id = message.from_user.id
    data = await state.get_data()
    
    # Save user to database
    try:
        await sync_to_async(User.objects.create)(
            user_id=user_id,
            name=data['name'],
            phone_number=data['phone_number'],
            location=message.text
        )
        
        await state.clear()
        await message.answer(
            f"✅ Registration complete!\n\n"
            f"Name: {data['name']}\n"
            f"Phone: {data['phone_number']}\n"
            f"Location: {message.text}\n\n"
            f"Now you can browse our menu and place orders!",
            reply_markup=menu_keyboard
        )
    except Exception as e:
        await message.answer(f"❌ Error during registration: {str(e)}")
        await state.clear()


@router.message(F.text == "Register 📝")
async def register_command(message: Message, state: FSMContext):
    """Allow user to update registration details"""
    user_id = message.from_user.id
    user = await sync_to_async(User.objects.filter(user_id=user_id).first)()
    
    if user:
        await message.answer(
            f"Your current registration:\n"
            f"Name: {user.name}\n"
            f"Phone: {user.phone_number}\n"
            f"Location: {user.location}\n\n"
            f"Enter your name to update (or type 'skip' to keep current):"
        )
        await state.set_state(RegistrationStates.waiting_for_name)
    else:
        await message.answer("You haven't registered yet. Please use /start to register.")
