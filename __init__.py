from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards import (
    main_menu_keyboard,
    service_card_keyboard,
    object_type_keyboard,
    calc_service_keyboard,
    share_phone_keyboard,
    confirm_request_keyboard,
    skip_keyboard,
    back_to_menu_keyboard,
)
from database import add_user, add_lead, get_user_id_by_telegram_id
from config import MANAGER_CHAT_ID

router = Router()


# ─── FSM States ───────────────────────────────────────────────
class CalculatorStates(StatesGroup):
    waiting_for_service = State()
    waiting_for_object_type = State()
    waiting_for_area = State()
    waiting_for_deadline = State()


class LeadFormStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_address = State()
    waiting_for_comment = State()
    confirm_lead = State()


# ─── Service Data ─────────────────────────────────────────────
SERVICES = {
    "стяжка": {
        "emoji": "🧱",
        "description": (
            "Идеально ровные полы для вашего комфорта! "
            "Мы предлагаем высококачественную стяжку пола с использованием "
            "современных технологий и материалов. Гарантируем долговечность и прочность."
        ),
        "advantages": [
            "✅ Высокая прочность и долговечность",
            "✅ Идеально ровная поверхность",
            "✅ Быстрое высыхание",
            "✅ Экологически чистые материалы",
        ],
        "price_per_sqm": 250,
    },
    "штукатурка": {
        "emoji": "🏗",
        "description": (
            "Гладкие стены — основа любого ремонта! "
            "Наши мастера выполнят штукатурные работы любой сложности, "
            "обеспечивая идеальную подготовку поверхностей под покраску или обои."
        ),
        "advantages": [
            "✅ Идеально гладкие стены",
            "✅ Устойчивость к трещинам",
            "✅ Быстрое выполнение работ",
            "✅ Использование качественных смесей",
        ],
        "price_per_sqm": 200,
    },
    "кровля": {
        "emoji": "🏠",
        "description": (
            "Надёжная крыша над головой — залог уюта и безопасности! "
            "Мы специализируемся на монтаже и ремонте кровельных систем, "
            "используя только проверенные материалы, устойчивые к любым погодным условиям."
        ),
        "advantages": [
            "✅ Долговечность и герметичность",
            "✅ Устойчивость к атмосферным осадкам",
            "✅ Энергоэффективность",
            "✅ Широкий выбор материалов",
        ],
        "price_per_sqm": 400,
    },
    "гидроизоляция": {
        "emoji": "💧",
        "description": (
            "Защитите ваш дом от влаги и разрушения! "
            "Профессиональная гидроизоляция фундаментов, подвалов, бассейнов "
            "и других конструкций. Предотвращаем проникновение воды и продлеваем срок службы зданий."
        ),
        "advantages": [
            "✅ Полная защита от влаги",
            "✅ Предотвращение плесени и грибка",
            "✅ Увеличение срока службы конструкций",
            "✅ Применение современных гидроизоляционных материалов",
        ],
        "price_per_sqm": 300,
    },
}

CALCULATOR_PRICES = {
    "стяжка":        {"квартира": 250, "дом": 280, "коммерция": 300},
    "штукатурка":    {"квартира": 200, "дом": 220, "коммерция": 250},
    "кровля":        {"квартира": 400, "дом": 450, "коммерция": 500},
    "гидроизоляция": {"квартира": 300, "дом": 330, "коммерция": 350},
}


# ─── /start ───────────────────────────────────────────────────
@router.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    add_user(
        message.from_user.id,
        message.from_user.first_name,
        message.from_user.last_name,
        message.from_user.username,
    )

    text = (
        f"Привет, {message.from_user.full_name}! 👋\n\n"
        "Я бот компании <b>Terzi Одесса</b> — вашего надёжного партнёра "
        "в строительных и ремонтных работах.\n\n"
        "🧱 Стяжка  ·  🏗 Штукатурка  ·  🏠 Кровля  ·  💧 Гидроизоляция\n\n"
        "🔥 <b>Скидка 10 % при заказе до конца месяца!</b>\n\n"
        "Выберите интересующую услугу или действие:"
    )
    await message.answer(text, reply_markup=main_menu_keyboard())


# ─── Back to main menu ───────────────────────────────────────
@router.callback_query(F.data == "main_menu")
async def back_to_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Выберите интересующую услугу или действие:",
        reply_markup=main_menu_keyboard(),
    )
    await callback.answer()


# ─── Service cards ────────────────────────────────────────────
@router.callback_query(F.data.startswith("service_"))
async def show_service_card(callback: CallbackQuery):
    service_key = callback.data.replace("service_", "")
    service_info = SERVICES.get(service_key)

    if service_info:
        emoji = service_info["emoji"]
        advantages = "\n".join(service_info["advantages"])
        text = (
            f"{emoji} <b>{service_key.capitalize()}</b>\n\n"
            f"{service_info['description']}\n\n"
            f"<b>Наши преимущества:</b>\n{advantages}\n\n"
            f"💰 <b>Стоимость:</b> от {service_info['price_per_sqm']} грн/м²\n\n"
            "🔥 <i>Скидка 10 % при заказе до конца месяца!</i>"
        )
        await callback.message.edit_text(
            text,
            reply_markup=service_card_keyboard(service_key),
        )
    else:
        await callback.message.edit_text(
            "Извините, информация по этой услуге не найдена.",
            reply_markup=back_to_menu_keyboard(),
        )
    await callback.answer()


# ─── Portfolio ────────────────────────────────────────────────
@router.callback_query(F.data == "portfolio")
async def show_portfolio(callback: CallbackQuery):
    text = (
        "📸 <b>Наши работы</b>\n\n"
        "За 5+ лет работы мы выполнили более 500 объектов в Одессе и области:\n\n"
        "🧱 Стяжка — квартиры в ЖК «Таировские сады», «Приморский квартал»\n"
        "🏗 Штукатурка — частные дома в Совиньоне, Фонтанке\n"
        "🏠 Кровля — коттеджи, таунхаусы, коммерческие здания\n"
        "💧 Гидроизоляция — подвалы, фундаменты, бассейны\n\n"
        "📞 Свяжитесь с нами, и мы покажем фото работ по вашему типу объекта!"
    )
    await callback.message.edit_text(text, reply_markup=back_to_menu_keyboard())
    await callback.answer()


# ─── Reviews ──────────────────────────────────────────────────
@router.callback_query(F.data == "reviews")
async def show_reviews(callback: CallbackQuery):
    text = (
        "⭐ <b>Отзывы клиентов</b> ⭐\n\n"
        "💬 <i>«Terzi Одесса выполнили стяжку быстро и качественно. "
        "Очень доволен результатом! Рекомендую.»</i>\n"
        "— Игорь С., ЖК Таировские сады\n\n"
        "💬 <i>«Штукатурка стен сделана идеально, мастера — "
        "профессионалы своего дела. Сроки соблюдены.»</i>\n"
        "— Елена П., частный дом, Совиньон\n\n"
        "💬 <i>«Спасибо за новую крышу! Теперь не страшен "
        "никакой дождь. Работали аккуратно и быстро.»</i>\n"
        "— Сергей К., Фонтанка\n\n"
        "💬 <i>«Гидроизоляция подвала — отличная работа. "
        "Уже год — ни капли влаги.»</i>\n"
        "— Андрей М., Одесса"
    )
    await callback.message.edit_text(text, reply_markup=back_to_menu_keyboard())
    await callback.answer()


# ─── Promotions ───────────────────────────────────────────────
@router.callback_query(F.data == "promotions")
async def show_promotions(callback: CallbackQuery):
    text = (
        "🔥 <b>Акции Terzi Одесса</b> 🔥\n\n"
        "🎁 <b>Скидка 10 %</b> на все виды работ при заказе до конца месяца!\n\n"
        "🎁 <b>Бесплатный выезд замерщика</b> — рассчитаем стоимость прямо на объекте.\n\n"
        "🎁 <b>Скидка 15 %</b> при заказе двух и более услуг одновременно!\n\n"
        "⏳ Количество мест ограничено — успейте оставить заявку!"
    )
    await callback.message.edit_text(text, reply_markup=back_to_menu_keyboard())
    await callback.answer()


# ─── Calculator: start ────────────────────────────────────────
@router.callback_query(F.data == "calculate_start")
async def start_calculator(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CalculatorStates.waiting_for_service)
    await callback.message.edit_text(
        "💰 <b>Калькулятор стоимости</b>\n\nВыберите услугу для расчёта:",
        reply_markup=calc_service_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("calc_service_"), CalculatorStates.waiting_for_service)
async def calc_select_service(callback: CallbackQuery, state: FSMContext):
    service = callback.data.replace("calc_service_", "")
    await state.update_data(calc_service=service)
    await state.set_state(CalculatorStates.waiting_for_object_type)
    await callback.message.edit_text(
        f"Вы выбрали: <b>{service.capitalize()}</b>\n\nТеперь выберите тип объекта:",
        reply_markup=object_type_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("object_"), CalculatorStates.waiting_for_object_type)
async def calc_select_object_type(callback: CallbackQuery, state: FSMContext):
    object_type = callback.data.replace("object_", "")
    await state.update_data(calc_object_type=object_type)
    await state.set_state(CalculatorStates.waiting_for_area)
    await callback.message.edit_text(
        f"Тип объекта: <b>{object_type.capitalize()}</b>\n\n"
        "Введите площадь в м² (только число):"
    )
    await callback.answer()


@router.message(CalculatorStates.waiting_for_area)
async def calc_enter_area(message: Message, state: FSMContext):
    try:
        area = float(message.text.replace(",", "."))
        if area <= 0:
            raise ValueError
        await state.update_data(calc_area=area)
        await state.set_state(CalculatorStates.waiting_for_deadline)
        await message.answer(
            "Отлично! Укажите желаемые сроки выполнения работ\n"
            "(например: <i>через 2 недели</i>, <i>в апреле</i>):"
        )
    except ValueError:
        await message.answer("⚠️ Пожалуйста, введите корректное число (например, 50 или 120.5):")


@router.message(CalculatorStates.waiting_for_deadline)
async def calc_enter_deadline(message: Message, state: FSMContext):
    deadline = message.text
    await state.update_data(calc_deadline=deadline)
    data = await state.get_data()

    service = data["calc_service"]
    object_type = data["calc_object_type"]
    area = data["calc_area"]

    price_per_sqm = CALCULATOR_PRICES.get(service, {}).get(object_type, 0)
    total = price_per_sqm * area
    total_discount = total * 0.9  # 10 % discount

    text = (
        "✅ <b>Ваш расчёт готов!</b>\n\n"
        f"Услуга: <b>{service.capitalize()}</b>\n"
        f"Тип объекта: <b>{object_type.capitalize()}</b>\n"
        f"Площадь: <b>{area} м²</b>\n"
        f"Сроки: <b>{deadline}</b>\n\n"
        f"💰 Стоимость: <b>{total:,.0f} грн</b>\n"
        f"🔥 Со скидкой 10 %: <b>{total_discount:,.0f} грн</b>\n\n"
        "Для получения <b>точного расчёта</b> оставьте заявку — "
        "мы свяжемся с вами в ближайшее время!"
    )
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Оставить заявку 📝", callback_data="leave_request")],
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="main_menu")],
    ])
    await message.answer(text, reply_markup=kb)
    # Don't clear state yet — keep calc data for the lead form


# ─── Lead form ────────────────────────────────────────────────
@router.callback_query(F.data == "leave_request")
@router.callback_query(F.data.startswith("order_"))
async def start_lead_form(callback: CallbackQuery, state: FSMContext):
    # Preserve calculator data if present
    data = await state.get_data()

    if callback.data.startswith("order_"):
        service_key = callback.data.replace("order_", "")
        await state.update_data(lead_service=service_key)
    elif "calc_service" in data:
        await state.update_data(lead_service=data["calc_service"])
    else:
        await state.update_data(lead_service="Не указана")

    await state.set_state(LeadFormStates.waiting_for_name)
    await callback.message.edit_text(
        "📝 <b>Оставить заявку</b>\n\n"
        "Пожалуйста, введите ваше имя:"
    )
    await callback.answer()


@router.message(LeadFormStates.waiting_for_name)
async def lead_enter_name(message: Message, state: FSMContext):
    await state.update_data(lead_name=message.text)
    await state.set_state(LeadFormStates.waiting_for_phone)
    await message.answer(
        f"Спасибо, {message.text}! 🙌\n\n"
        "Теперь поделитесь номером телефона — нажмите кнопку ниже "
        "или введите вручную:",
        reply_markup=share_phone_keyboard(),
    )


@router.message(F.contact, LeadFormStates.waiting_for_phone)
async def lead_get_phone_from_contact(message: Message, state: FSMContext):
    if message.contact and message.contact.phone_number:
        await state.update_data(lead_phone=message.contact.phone_number)
        await state.set_state(LeadFormStates.waiting_for_address)
        await message.answer(
            "📱 Номер получен!\n\n"
            "Введите адрес объекта (или нажмите «Пропустить»):",
            reply_markup=skip_keyboard(),
        )
    else:
        await message.answer("Не удалось получить номер. Пожалуйста, введите его вручную:")


@router.message(LeadFormStates.waiting_for_phone)
async def lead_enter_phone_manually(message: Message, state: FSMContext):
    phone = message.text
    if len(phone) > 5 and any(c.isdigit() for c in phone):
        await state.update_data(lead_phone=phone)
        await state.set_state(LeadFormStates.waiting_for_address)
        await message.answer(
            "📱 Номер получен!\n\n"
            "Введите адрес объекта (или нажмите «Пропустить»):",
            reply_markup=skip_keyboard(),
        )
    else:
        await message.answer("⚠️ Пожалуйста, введите корректный номер телефона:")


@router.message(LeadFormStates.waiting_for_address)
async def lead_enter_address(message: Message, state: FSMContext):
    address = message.text
    if address.lower() in ("нет", "-", "пропустить"):
        address = "Не указан"
    await state.update_data(lead_address=address)
    await state.set_state(LeadFormStates.waiting_for_comment)
    await message.answer(
        "Отлично! Добавьте комментарий к заявке (или нажмите «Пропустить»):",
        reply_markup=skip_keyboard(),
    )


@router.message(LeadFormStates.waiting_for_comment)
async def lead_enter_comment(message: Message, state: FSMContext):
    comment = message.text
    if comment.lower() in ("нет", "-", "пропустить"):
        comment = "Без комментария"
    await state.update_data(lead_comment=comment)

    data = await state.get_data()
    service = data.get("lead_service", "Не указана")
    name = data.get("lead_name", "—")
    phone = data.get("lead_phone", "—")
    address = data.get("lead_address", "Не указан")

    text = (
        "📋 <b>Подтвердите заявку:</b>\n\n"
        f"Услуга: <b>{service.capitalize()}</b>\n"
        f"Имя: <b>{name}</b>\n"
        f"Телефон: <b>{phone}</b>\n"
        f"Адрес: <b>{address}</b>\n"
        f"Комментарий: <b>{comment}</b>\n\n"
        "Всё верно?"
    )
    await state.set_state(LeadFormStates.confirm_lead)
    await message.answer(
        text,
        reply_markup=confirm_request_keyboard(),
    )


@router.callback_query(F.data == "confirm_request", LeadFormStates.confirm_lead)
async def confirm_lead_submission(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    telegram_user_id = callback.from_user.id
    db_user_id = get_user_id_by_telegram_id(telegram_user_id)

    service = data.get("lead_service", "Не указана")
    name = data.get("lead_name", "—")
    phone = data.get("lead_phone", "—")
    address = data.get("lead_address", "Не указан")
    comment = data.get("lead_comment", "Без комментария")

    calc_service = data.get("calc_service")
    calc_object_type = data.get("calc_object_type")
    calc_area = data.get("calc_area")
    calc_deadline = data.get("calc_deadline")

    full_comment = comment
    if calc_service and calc_object_type and calc_area and calc_deadline:
        full_comment += (
            f"\n\n📊 Из калькулятора: {calc_service}, "
            f"{calc_object_type}, {calc_area} м², сроки: {calc_deadline}"
        )

    add_lead(db_user_id, service, calc_object_type, calc_area, calc_deadline, name, phone, address, full_comment)

    await callback.message.edit_text(
        "✅ <b>Заявка успешно отправлена!</b>\n\n"
        "Наш менеджер свяжется с вами в ближайшее время.\n"
        "Спасибо за обращение в <b>Terzi Одесса</b>! 🙌"
    )

    # Notify manager
    if MANAGER_CHAT_ID:
        manager_text = (
            "🔔 <b>НОВАЯ ЗАЯВКА!</b>\n\n"
            f"👤 @{callback.from_user.username or '—'} "
            f"({callback.from_user.full_name}, ID: {callback.from_user.id})\n"
            f"Услуга: <b>{service.capitalize()}</b>\n"
            f"Имя: <b>{name}</b>\n"
            f"Телефон: <b>{phone}</b>\n"
            f"Адрес: <b>{address}</b>\n"
            f"Комментарий: <b>{full_comment}</b>"
        )
        try:
            await bot.send_message(int(MANAGER_CHAT_ID), manager_text)
        except Exception as e:
            print(f"Error sending to manager: {e}")

    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "cancel_request", LeadFormStates.confirm_lead)
async def cancel_lead_submission(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "❌ <b>Заявка отменена.</b>\n\n"
        "Вы можете вернуться в главное меню.",
        reply_markup=back_to_menu_keyboard(),
    )
    await callback.answer()
