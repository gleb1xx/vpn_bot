from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

# ===== ГЛАВНОЕ МЕНЮ (появляется снизу) =====
def get_main_menu():
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text='🛒 Каталог тарифов'),
        KeyboardButton(text='🔐 Моя подписка'),
        KeyboardButton(text='❓ Помощь'),
        KeyboardButton(text='ℹ️ О нас')
    )
    builder.adjust(1, 1, 2)  # 1 кнопка в первом ряду, 1 во втором, 2 в третьем
    return builder.as_markup(
        resize_keyboard=True,
        input_field_placeholder="Выберите пункт меню 👇"
    )

# ===== ИНЛАЙН-КНОПКИ ДЛЯ КАТАЛОГА =====
def get_catalog_kb():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="🚀 1 месяц", callback_data="tariff_1"),
        InlineKeyboardButton(text="❄ 2 месяцa", callback_data="tariff_2"),
        InlineKeyboardButton(text="💫 3 месяца", callback_data="tariff_3"),
        InlineKeyboardButton(text="🔥 6 месяцев", callback_data="tariff_6"),
        InlineKeyboardButton(text="⚡ 12 месяцев", callback_data="tariff_12"),
        InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_main")
    )
    builder.adjust(2, 2, 1)  # 2 кнопки в первом ряду, 2 во втором, 1 в третьем
    return builder.as_markup()

# ===== КНОПКИ ДЛЯ ПОДТВЕРЖДЕНИЯ ПОКУПКИ =====
def get_buy_kb(tariff_id):
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="✅ Купить", callback_data=f"buy_{tariff_id}"),
        InlineKeyboardButton(text="◀️ Назад к тарифам", callback_data="back_to_catalog")
    )
    builder.adjust(1, 1)  # По одной кнопке в каждом ряду
    return builder.as_markup()

# ===== КНОПКА "НАЗАД" ДЛЯ ИНЛАЙН-МЕНЮ =====
def get_back_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад к тарифам", callback_data="back_to_catalog"))
    return builder.as_markup()

# ===== ТЕСТОВЫЕ КНОПКИ (для отладки) =====
def get_test_kb():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="🚀 Тест 1 месяц", callback_data="buy_1"),
        InlineKeyboardButton(text="❄ Тест 2 месяца", callback_data="buy_2"),
        InlineKeyboardButton(text="💫 Тест 3 месяца", callback_data="buy_3"),
        InlineKeyboardButton(text="🔥 Тест 6 месяцев", callback_data="buy_6"),
        InlineKeyboardButton(text="⚡ Тест 12 месяцев", callback_data="buy_12")
    )
    builder.adjust(2, 2)  # 2 кнопки в каждом ряду
    return builder.as_markup()

# ===== КНОПКИ ДЛЯ ПРОВЕРКИ X-UI =====
def get_xui_test_kb():
    builder = InlineKeyboardBuilder()
    builder.add(
        InlineKeyboardButton(text="🔄 Проверить X-UI", callback_data="test_xui"),
        InlineKeyboardButton(text="🧪 Тест VPN", callback_data="test_vpn")
    )
    return builder.as_markup()
