from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧱 Стяжка", callback_data="service_стяжка"),
            InlineKeyboardButton(text="🏗 Штукатурка", callback_data="service_штукатурка"),
        ],
        [
            InlineKeyboardButton(text="🏠 Кровля", callback_data="service_кровля"),
            InlineKeyboardButton(text="💧 Гидроизоляция", callback_data="service_гидроизоляция"),
        ],
        [
            InlineKeyboardButton(text="Наши работы 📸", callback_data="portfolio"),
            InlineKeyboardButton(text="Отзывы ⭐", callback_data="reviews"),
        ],
        [
            InlineKeyboardButton(text="Акции 🔥", callback_data="promotions"),
        ],
        [
            InlineKeyboardButton(text="Рассчитать стоимость 💰", callback_data="calculate_start"),
        ],
        [
            InlineKeyboardButton(text="Оставить заявку 📝", callback_data="leave_request"),
        ],
    ])


def service_card_keyboard(service_name):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Рассчитать стоимость 💰", callback_data="calculate_start")],
        [InlineKeyboardButton(text="Заказать 📝", callback_data=f"order_{service_name}")],
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")],
    ])


def object_type_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🏢 Квартира", callback_data="object_квартира"),
            InlineKeyboardButton(text="🏠 Дом", callback_data="object_дом"),
        ],
        [
            InlineKeyboardButton(text="🏭 Коммерция", callback_data="object_коммерция"),
        ],
    ])


def calc_service_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🧱 Стяжка", callback_data="calc_service_стяжка"),
            InlineKeyboardButton(text="🏗 Штукатурка", callback_data="calc_service_штукатурка"),
        ],
        [
            InlineKeyboardButton(text="🏠 Кровля", callback_data="calc_service_кровля"),
            InlineKeyboardButton(text="💧 Гидроизоляция", callback_data="calc_service_гидроизоляция"),
        ],
    ])


def confirm_request_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_request"),
            InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_request"),
        ],
    ])


def share_phone_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Поделиться номером телефона", request_contact=True)],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def skip_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Пропустить")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def back_to_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")],
    ])
