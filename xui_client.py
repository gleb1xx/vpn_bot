import subprocess
import json
import uuid

class XUIClient:
    def create_user(self, user_id, days=30):
        """Создание пользователя через команду x-ui"""
        try:
            email = f"user{user_id}@vpn.com"
            client_id = str(uuid.uuid4())
            
            print(f"🛠️ Создаем пользователя: {email}")
            
            # Команда для добавления пользователя в x-ui
            cmd = [
                "x-ui", "api", "add-client",
                "--inbound_id=1",
                f"--email={email}",
                f"--id={client_id}",
                "--limit_ip=2",
                "--enable=true",
                "--flow=xtls-rprx-direct"
            ]
            
            print(f"🔧 Выполняем команду: {' '.join(cmd)}")
            
            # Выполняем команду
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            print(f"📋 Результат команды:")
            print(f"STDOUT: {result.stdout}")
            print(f"STDERR: {result.stderr}")
            print(f"Код возврата: {result.returncode}")
            
            if result.returncode == 0:
                print("✅ Команда выполнена успешно!")
                return {
                    "success": True,
                    "email": email,
                    "client_id": client_id,
                    "config": self.generate_config(client_id)
                }
            else:
                print("❌ Ошибка выполнения команды")
                return {
                    "success": False, 
                    "msg": f"Ошибка x-ui: {result.stderr}"
                }
                
        except Exception as e:
            print(f"💥 Исключение: {e}")
            return {"success": False, "msg": str(e)}
    
    def generate_config(self, client_id):
        """Генерация конфигурации VLESS"""
        # ЗАМЕНИТЕ НА ВАШ РЕАЛЬНЫЙ IP СЕРВЕРА!
        your_server_ip = "5.129.239.25"  # ← ВАШ IP!
        
        config = f"""
vless://{client_id}@{your_server_ip}:443?type=tcp&security=xtls&flow=xtls-rprx-direct#VPN-Bot

📋 <b>Инструкция по подключению:</b>

1. 📲 <b>Установите приложение:</b>
   - Android: V2RayNG
   - iOS: Shadowrocket
   - Windows: V2RayN

2. 📋 <b>Импортируйте конфиг:</b>
   - Нажмите "+" или "Импорт"
   - Вставьте ссылку выше
   - Сохраните

3. 🚀 <b>Подключитесь:</b>
   - Выберите сервер в приложении
   - Нажмите "Подключить"

🌍 <b>Сервер:</b> {your_server_ip}
🔑 <b>ID:</b> {client_id}
⚡ <b>Протокол:</b> VLESS + XTLS

💡 <b>Поддержка:</b> @ваша_поддержка
        """
        return config

# Глобальный экземпляр клиента
xui_client = XUIClient()
