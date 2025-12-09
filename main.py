import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ParseMode
import config
from keyboards import get_main_menu, get_catalog_kb, get_buy_kb, get_back_kb
from xui_manager import xui_manager as xui_client # ← ЭТОЙ СТРОЧКИ НЕТ!
from database import db  # или from test_database import test_db как db
from yookassa import Configuration, Payment
import datetime
import uuid
import time

# Настройка ЮKassa (ЗАМЕНИТЕ НА ВАШИ ДАННЫЕ!)
Configuration.account_id = '1161750'  # shopId из кабинета
Configuration.secret_key = 'live_EtGU7As5_S0reONvfXtutyyKV7Guyat_autbSkDn_2c'  # Секретный ключ

# Словарь для хранения ожидающих платежей
pending_payments = {}

# Инициализация бота и диспетчера
bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()

# ===== КОМАНДА /start И /help =====
@dp.message(Command("start", "help"))
async def cmd_start(message: Message):
    welcome_text = """
<b>🚀 Добро пожаловать в Top Notch VPN!</b>

✅ <b>Премиум качество</b> соединения
🌍 <b>Доступность</b> для любых устройств 
🔒 <b>Полная анонимность</b> и защита данных

Выберите нужный пункт в <b>меню</b> ниже 👇
    """
    await message.answer(welcome_text, parse_mode="HTML", reply_markup=get_main_menu())

# ===== ОБРАБОТКА КНОПКИ "КАТАЛОГ" =====
@dp.message(F.text == '🛒 Каталог тарифов')
async def show_catalog(message: Message):
    catalog_text = """
<b>🛒 Выберите тарифный план:</b>

🚀 <b>1 месяц</b> - 129₽
• Доступ ко всем серверам
• Высокая скорость
• Техподдержка 24/7

❄ <b>2 месяцa</b> - 249₽
• Все преимущества месячной подписки 
• Техподдержка 24/7

💫 <b>3 месяца</b> - 369₽ 
• Все преимущества месячного тарифа
• + приоритетная поддержка

🔥 <b>6 месяцев</b> - 689₽ 
• Все предыдущие преимущества

⚡ <b>12 месяцев</b> - 1349₽ 
• Максимальная экономия
• Все возможные преимущества
    """
    await message.answer(catalog_text, parse_mode="HTML", reply_markup=get_catalog_kb())

# ===== ОБРАБОТКА КНОПКИ "МОЯ ПОДПИСКА" =====
@dp.message(F.text == '🔐 Моя подписка')
async def show_my_subscription(message: Message):
    user_id = message.from_user.id
    
    print(f"🔍 Запрос подписки для user_id: {user_id}")
    
    try:
        # Получаем активную подписку из БД
        subscription = db.get_user_active_subscription(user_id)
        print(f"🔍 Результат из БД: {subscription}")
        
        if subscription:
            tariff_id, email, days, created_at, expires_at = subscription
            
            # Форматируем даты
            created_date = datetime.datetime.fromisoformat(created_at).strftime("%d.%m.%Y")
            expires_date = datetime.datetime.fromisoformat(expires_at).strftime("%d.%m.%Y")
            
            # Проверяем не истекла ли подписка
            now = datetime.datetime.now()
            expires_datetime = datetime.datetime.fromisoformat(expires_at)
            
            if now > expires_datetime:
                # Подписка истекла
                sub_text = f"""
<b>🔐 Информация о подписке</b>

❌ <b>Подписка истекла</b>

📅 <b>Дата окончания:</b> {expires_date}

Для продления перейдите в <b>Каталог тарифов</b> и выберите подходящий вариант.
                """
            else:
                # Подписка активна
                days_left = (expires_datetime - now).days
                
                sub_text = f"""
<b>🔐 Информация о подписке</b>

✅ <b>Статус:</b> Активна
⏰ <b>Тариф:</b> {tariff_id} месяц(ев)
📧 <b>Аккаунт:</b> {email}
📅 <b>Дата начала:</b> {created_date}
📅 <b>Дата окончания:</b> {expires_date}
⏳ <b>Осталось дней:</b> {days_left}

💡 Для продления перейдите в <b>Каталог тарифов</b>
                """
        else:
            # Нет активной подписки
            sub_text = """
<b>🔐 Информация о подписке</b>

❌ <b>У вас нет активной подписки</b>

Для подключения перейдите в <b>Каталог тарифов</b> и выберите подходящий вариант.
            """
            print(f"🔍 Нет активной подписки для user_id: {user_id}")
        
        await message.answer(sub_text, parse_mode="HTML", reply_markup=get_main_menu())
        
    except Exception as e:
        print(f"❌ Критическая ошибка в show_my_subscription: {e}")
        import traceback
        traceback.print_exc()
        await message.answer("⚠️ Ошибка при получении информации о подписке", reply_markup=get_main_menu())

# ===== ОБРАБОТКА КНОПКИ "ПОМОЩЬ" =====
@dp.message(F.text == '❓ Помощь')
async def show_help(message: Message):
    help_text = """
<b>❓ Нужна помощь?</b>

📧 Напишите нам в поддержку: @booba2
🕒 Время ответа: в течение 15 минут

Мы поможем с настройкой и ответим на все вопросы!
    """
    await message.answer(help_text, parse_mode="HTML", reply_markup=get_main_menu())

# ===== ОБРАБОТКА КНОПКИ "FAQ" =====
@dp.message(F.text == 'ℹ️ О нас')
async def show_faq(message: Message):
    faq_text = """
<b>ℹ️ О нашем VPN сервисе Top Notch </b>

<b>❗Кто мы? </b>
Мы команда инициативных ребят, которые хотят помочь нашим клиентам
в это непростое время данным сервисом, разработанным специально для "своих"! 

<b>❗Почему именно наш сервис?</b>
◽Мы используем самые лучшие протоколы VLESS, обеспечивающие приватность и безопасность.
◽Наш сервис является частным, что уменьшает риск быть заблокированным.
◽Обеспечиваем простое подключение на iPhone и Android, а также Windows и Mac OS.
◽Хорошая и быстрая поддержка, всегда будем на связи с Вами!
◽Легкая и быстрая оплата российскими картами через сервис ЮKassa.

<b>❗ Наша миссия:</b>
Обеспечить каждому пользователю безопасный, быстрый и надежный доступ к интернету без границ и ограничений.

    """
    await message.answer(faq_text, parse_mode="HTML", reply_markup=get_main_menu())

# ===== ОБРАБОТКА ВЫБОРА ТАРИФА ИЗ КАТАЛОГА =====
@dp.callback_query(F.data.startswith("tariff_"))
async def process_tariff_selection(callback: CallbackQuery):
    tariff_id = callback.data.split("_")[1]
    
    tariff_info = {
        "1": {"name": "1 месяц", "price": "129₽", "desc": "• Все серверы\n• Высокая скорость\n• Поддержка 24/7"},
        "2": {"name": "2 месяцa", "price": "249₽", "desc": "• Все преимущества\n• Поддержка 24/7"},
        "3": {"name": "3 месяца", "price": "369₽", "desc": "• Все преимущества\n• + приоритетная поддержка"},
        "6": {"name": "6 месяцев", "price": "689₽", "desc": "• Все преимущества\n"},
        "12": {"name": "12 месяцев", "price": "1349₽", "desc": "• Максимальная экономия\n• Все возможные преимущества"}
    }
    
    tariff = tariff_info.get(tariff_id, tariff_info["1"])
    
    text = f"""
<b>{tariff['name']} - {tariff['price']}</b>

{tariff['desc']}

💫 <b>После оплаты вы получите:</b>
• Ключ конфигуратор
• Подробную инструкцию
• Техническую поддержку 24/7
    """
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_buy_kb(tariff_id))

def create_payment(chat_id, amount, days):
    """Создать платеж в ЮKassa"""
    try:
        idempotence_key = str(uuid.uuid4())

        # Данные для чека (обязательно для РФ)
        receipt_data = {
            "customer": {
                "email": f"user{chat_id}@vpn.com"
            },
            "items": [
                {
                    "description": f"VPN доступ на {days} дней",
                    "quantity": "1",
                    "amount": {
                        "value": f"{amount:.2f}",
                        "currency": "RUB"
                    },
                    "vat_code": "1",  # НДС 20%
                    "payment_mode": "full_payment",
                    "payment_subject": "service"
                }
            ]
        }

        payment_data = {
            "amount": {
                "value": f"{amount:.2f}",
                "currency": "RUB"
            },
            "confirmation": {
                "type": "redirect",
                "return_url": "https://t.me/TopNotch_VPN_bot"
            },
            "capture": True,
            "description": f"VPN доступ на {days} дней",
            "receipt": receipt_data,  # ← ДОБАВЛЕНО ДЛЯ ЧЕКА
            "metadata": {
                "chat_id": chat_id,
                "days": days
            }
        }

        payment = Payment.create(payment_data, idempotence_key)

        # Сохраняем информацию о платеже
        pending_payments[payment.id] = {
            'chat_id': chat_id,
            'status': 'pending',
            'days': days,
            'created_at': time.time()
        }

        return payment

    except Exception as e:
        print(f"Ошибка создания платежа: {e}")
        return None

# ===== ОБРАБОТКА КНОПКИ "КУПИТЬ" (ЗАГЛУШКА) =====
@dp.callback_query(F.data.startswith("buy_"))
async def process_buy(callback: CallbackQuery):
    tariff_id = callback.data.split("_")[1]
    user_id = callback.from_user.id
    username = callback.from_user.username
    
    print(f"🛒 Нажата кнопка КУПИТЬ: user_id={user_id}")

    # Определяем цену по тарифу
    tariff_prices = {
        "1": 129,
        "2": 249,
        "3": 369,
        "6": 689,
        "12": 1349
    }
    
    amount = tariff_prices.get(tariff_id, 129)
    days = int(tariff_id) * 30
    
    await callback.answer("⏳ Создаем платеж...", show_alert=False)
    
    # Создаем платеж в ЮKassa
    payment = create_payment(user_id, amount, days)
    
    if not payment:
        await callback.message.edit_text("❌ Ошибка при создании платежа")
        return
    
    # Отправляем ссылку на оплату
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", url=payment.confirmation.confirmation_url)],
        [InlineKeyboardButton(text="✅ Проверить оплату", callback_data=f"check_{payment.id}")]
    ])
    
    await callback.message.edit_text(
        f"💳 **Оплата VPN доступа**\n\n"
        f"▫️ **Тариф:** {tariff_id} месяц(а)\n"
        f"▫️ **Сумма:** {amount} руб.\n"
        f"▫️ **Срок:** {days} дней\n\n"
        "**Инструкция:**\n"
        "1. Нажмите **'Оплатить'**\n"
        "2. Оплатите через карту/СБП\n"
        "3. Вернитесь в бот\n"
        "4. Нажмите **'Проверить оплату'**\n\n"
        "После подтверждения оплаты вы получите VPN ключ-конфигуратор автоматически!",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@dp.message(F.text == "💰 Купить VPN")
def handle_buy(message):
    chat_id = message.chat.id
    
    # Создаем платеж
    payment = create_payment(chat_id, 100.00)
    
    if not payment:
        bot.send_message(chat_id, "❌ Ошибка при создании платежа")
        return

    # Создаем клавиатуру с кнопками
    markup = types.InlineKeyboardMarkup()
    
    # Кнопка для оплаты
    pay_button = types.InlineKeyboardButton(
        "💳 Оплатить 100 руб.", 
        url=payment.confirmation.confirmation_url
    )
    
    # Кнопка для проверки статуса
    check_button = types.InlineKeyboardButton(
        "✅ Проверить оплату", 
        callback_data=f"check_{payment.id}"
    )
    
    markup.add(pay_button)
    markup.add(check_button)
    
    # Отправляем сообщение с инструкцией
    bot.send_message(
        chat_id,
        "💳 **Оплата VPN доступа**\n\n"
        "▫️ **Стоимость:** 100 рублей\n"
        "▫️ **Срок:** 30 дней\n"
        "▫️ **Лимит:** безлимитный трафик\n\n"
        "1. Нажмите кнопку **'Оплатить'**\n"
        "2. Оплатите через карту/СБП\n"
        "3. Вернитесь в бот\n"
        "4. Нажмите **'Проверить оплату'**\n\n"
        "После подтверждения оплаты вы получите VPN ключ-конфигуратор автоматически!",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@dp.callback_query(F.data.startswith('check_'))
async def handle_payment_check(callback: CallbackQuery):
    payment_id = callback.data.replace('check_', '')
    user_id = callback.from_user.id
    
    print(f"🔍 Начало проверки оплаты: payment_id={payment_id}, user_id={user_id}")
    
    try:
        # Проверяем статус платежа
        payment = Payment.find_one(payment_id)
        print(f"🔍 Статус платежа: {payment.status}")

        if payment.status == 'succeeded':
            await callback.answer("✅ Оплата подтверждена!", show_alert=True)

            # Удаляем старые кнопки
            await callback.message.edit_reply_markup(reply_markup=None)

            # Получаем данные о платеже
            payment_data = pending_payments.get(payment_id, {})
            days = payment_data.get('days', 30)
            tariff_id = "1"

            print(f"🔍 Создаем VPN аккаунт: user_id={user_id}, days={days}")

            # Создаем VPN аккаунт
            vpn_result = xui_client.create_client(str(user_id), days)
            print(f"🔍 Результат создания VPN: {vpn_result}")

            if vpn_result.get('success'):
                print(f"✅ VPN создан успешно, сохраняем в БД...")
                
                # СОХРАНЯЕМ В БАЗУ ДАННЫХ
                try:
                    db.save_subscription(
                        user_id=user_id,
                        tariff_id=tariff_id,
                        email=vpn_result["email"],
                        days=days,
                        key_value=vpn_result["key"]
                    )
                    print(f"💾 Данные сохранены в БД")
                except Exception as db_error:
                    print(f"❌ Ошибка сохранения в БД: {db_error}")
                
                # Проверяем что сохранилось
                try:
                    subscription = db.get_user_active_subscription(user_id)
                    if subscription:
                        print(f"✅ Подписка найдена в БД: {subscription}")
                    else:
                        print(f"❌ Подписка НЕ найдена в БД!")
                except Exception as check_error:
                    print(f"❌ Ошибка проверки БД: {check_error}")
                
                # Отправляем конфиг пользователю
                success_text = f"""
✅ <b>Оплата подтверждена! VPN аккаунт активирован.</b>

<code>{vpn_result["config"]}</code>

👤 <b>Пользователь:</b> @{callback.from_user.username if callback.from_user.username else 'без username'}
⏰ <b>Срок действия:</b> {days} дней
📧 <b>Аккаунт:</b> {vpn_result["email"]}

💡 <b>Инструкция:</b>
1. Скопируйте конфиг выше
2. Вставьте в V2RayNG (Android) или Shadowrocket (iOS)
3. Подключитесь к серверу
                """

                await callback.message.edit_text(success_text, parse_mode="HTML")

                # Удаляем из ожидающих
                if payment_id in pending_payments:
                    del pending_payments[payment_id]

            else:
                error_msg = vpn_result.get('msg', 'Неизвестная ошибка')
                print(f"❌ Ошибка создания VPN: {error_msg}")
                await callback.message.edit_text(f"❌ Ошибка при создании VPN аккаунта: {error_msg}")

        elif payment.status == 'pending':
            await callback.answer("⏳ Оплата еще не прошла. Попробуйте через 30 секунд.", show_alert=True)
        else:
            await callback.answer("❌ Платеж не найден или отменен", show_alert=True)

    except Exception as e:
        print(f"❌ Критическая ошибка проверки платежа: {e}")
        import traceback
        traceback.print_exc()
        await callback.answer("⚠️ Ошибка проверки. Попробуйте позже.", show_alert=True)

@dp.message(Command("check_xui"))
async def check_xui_command(message: Message):
    """Проверка работы x-ui команд"""
    test_result = xui_client.test_xui_command()
    
    if test_result["success"]:
        await message.answer(f"""
✅ <b>X-UI команды работают!</b>

📋 <b>Вывод команды:</b>
<code>{test_result['output'][:500]}...</code>

Теперь можно тестировать создание VPN аккаунтов!
        """, parse_mode=ParseMode.HTML)
    else:
        await message.answer(f"""
❌ <b>X-UI команды не работают!</b>

⚠️ <b>Ошибка:</b>
<code>{test_result['error']}</code>

🔧 <b>Проверьте:</b>
1. X-UI установлен: <code>x-ui status</code>
2. Команды доступны: <code>x-ui api --help</code>
3. Права на выполнение
        """, parse_mode=ParseMode.HTML)

# ===== ОБРАБОТКА КНОПКИ "НАЗАД" =====
@dp.callback_query(F.data == "back_to_catalog")
async def back_to_catalog(callback: CallbackQuery):
    # Удаляем предыдущее сообщение и показываем каталог заново
    await callback.message.delete()
    catalog_text = """
<b>🛒 Выберите тарифный план:</b>

🚀 <b>1 месяц</b> - 129₽
• Доступ ко всем серверам
• Высокая скорость
• Техподдержка 24/7

❄ <b>2 месяцa</b> - 249₽
• Все преимущества месячной подписки 
• Техподдержка 24/7

💫 <b>3 месяца</b> - 369₽ 
• Все преимущества месячного тарифа
• + приоритетная поддержка

🔥 <b>6 месяцев</b> - 689₽ 
• Все предыдущие преимущества

⚡ <b>12 месяцев</b> - 1349₽
• Максимальная экономия
• Все возможные преимущества
    """ 
    await callback.message.answer(catalog_text, parse_mode="HTML", reply_markup=get_catalog_kb())

@dp.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    await callback.message.delete()
    await cmd_start(callback.message)

# ===== ЗАПУСК БОТА =====
async def main():
    print("Бот запущен! Остановить: Ctrl+C")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
