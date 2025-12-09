import sqlite3
import datetime

class Database:
    def __init__(self, db_path="vpn_bot.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                balance REAL DEFAULT 0,
                registered_at TEXT
            )
        ''')

        # Таблица ключей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vpn_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_value TEXT UNIQUE,
                user_id INTEGER,
                days INTEGER,
                created_at TEXT,
                expires_at TEXT,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица подписок
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                user_id INTEGER PRIMARY KEY,
                tariff_id TEXT,
                email TEXT,
                days INTEGER,
                created_at TEXT,
                expires_at TEXT,
                is_active INTEGER DEFAULT 1
            )
        ''')
        
        # Таблица платежей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                payment_id TEXT,
                status TEXT,
                created_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')

        conn.commit()
        conn.close()
    
    def add_user(self, user_id, username, full_name):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, username, full_name, registered_at)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, full_name, datetime.datetime.now().isoformat()))

        conn.commit()
        conn.close()
    
    def add_vpn_key(self, user_id, key_value, days):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        created_at = datetime.datetime.now()
        expires_at = created_at + datetime.timedelta(days=days)

        cursor.execute('''
            INSERT INTO vpn_keys (key_value, user_id, days, created_at, expires_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (key_value, user_id, days, created_at.isoformat(), expires_at.isoformat()))

        conn.commit()
        conn.close()
    
    def get_user_keys(self, user_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT key_value, days, created_at, expires_at 
            FROM vpn_keys 
            WHERE user_id = ? AND is_active = 1
            ORDER BY created_at DESC
        ''', (user_id,))

        keys = cursor.fetchall()
        conn.close()
        return keys
    
    def add_payment(self, user_id, amount, payment_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO payments (user_id, amount, payment_id, status, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, amount, payment_id, 'pending', datetime.datetime.now().isoformat()))

        conn.commit()
        conn.close()
    
    def update_payment_status(self, payment_id, status):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE payments SET status = ? WHERE payment_id = ?
        ''', (status, payment_id))

        conn.commit()
        conn.close()

    def save_subscription(self, user_id, tariff_id, email, days, key_value):
        """Сохранить подписку пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        created_at = datetime.datetime.now()
        expires_at = created_at + datetime.timedelta(days=days)
        
        print(f"💾 Сохранение подписки: user_id={user_id}, key={key_value}")
        
        # ПРОСТОЕ СОХРАНЕНИЕ - сначала в vpn_keys
        cursor.execute('''
            INSERT INTO vpn_keys 
            (key_value, user_id, days, created_at, expires_at, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (key_value, user_id, days, created_at.isoformat(), expires_at.isoformat()))
        
        # Затем в subscriptions
        cursor.execute('''
            INSERT INTO subscriptions 
            (user_id, tariff_id, email, days, created_at, expires_at, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        ''', (user_id, tariff_id, email, days, created_at.isoformat(), expires_at.isoformat()))
        
        conn.commit()
        conn.close()
        print(f"✅ Подписка сохранена в обе таблицы")

    def get_user_active_subscription(self, user_id):
        """Получить активную подписку пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        print(f"🔍 Поиск подписки для user_id: {user_id}")
        
        cursor.execute('''
            SELECT tariff_id, email, days, created_at, expires_at 
            FROM subscriptions 
            WHERE user_id = ? AND is_active = 1
            ORDER BY created_at DESC
            LIMIT 1
        ''', (user_id,))
        
        subscription = cursor.fetchone()
        conn.close()
        
        if subscription:
            print(f"✅ Подписка найдена: {subscription}")
        else:
            print(f"❌ Подписка не найдена для user_id: {user_id}")
        
        return subscription

    def update_subscription_status(self, user_id, is_active):
        """Обновить статус подписки"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE subscriptions SET is_active = ? WHERE user_id = ?
        ''', (is_active, user_id))
        
        conn.commit()
        conn.close()

db = Database()
