from dotenv import load_dotenv
import os

# Загружаем переменные из .env
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    exit("Ошибка: не задан BOT_TOKEN в файле .env")
XUI_PANEL_URL = os.getenv('XUI_PANEL_URL', 'http://5.129.239.25:1846')
XUI_USERNAME = os.getenv('XUI_USERNAME', '12345')  # ваш логин x-ui
XUI_PASSWORD = os.getenv('XUI_PASSWORD', 'sosiska228')  # ваш пароль x-ui
XUI_INBOUND_ID = os.getenv('XUI_INBOUND_ID', '1')  # ID вашего inbound

YOOKASSA_SHOP_ID = "1161750"
YOOKASSA_SECRET_KEY = "live_EtGU7As5_S0reONvfXtutyyKV7Guyat_autbSkDn_2c"

# Цены тарифов
TARIFF_PRICES = {
    "1": 129,
    "2": 249,
    "3": 369,
    "6": 689,
    "12": 1349
}

TARIFF_DAYS = {
    "1": 30,
    "2": 60,
    "3": 90,
    "6": 180,
    "12": 365
}

# Настройки базы данных (ОСТАВЬТЕ ПУСТЫМИ - используем SQLite)
DB_HOST = os.getenv('DB_HOST', '')
DB_USER = os.getenv('DB_USER', '')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_NAME = os.getenv('DB_NAME', '')

SERVER_IP = "5.129.239.25"
SERVER_PORT = "443"
