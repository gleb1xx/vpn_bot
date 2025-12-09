import json
import requests
import uuid
from config import SERVER_IP, SERVER_PORT, XUI_PANEL_URL, XUI_USERNAME, XUI_PASSWORD

class XUIManager:
    def get_premade_keys(self):
        """Список готовых ключей"""
        premade_keys = [
            # 30-дневные ключи
            {"key": "5074eb49-2e63-49dc-9c9b-d80d379896f9", "days": 30, "used": False},
            {"key": "17c11486-9c7d-40fb-84bb-9597a23d480e", "days": 30, "used": False},
            {"key": "c10f7efb-c5fa-401b-a932-97a305f2e4ae", "days": 60, "used": False},
            {"key": "53a51ba8-738b-4eb5-9564-30fa01077b23", "days": 60, "used": False},
            {"key": "35184952-2a3c-4470-ae9a-541981f85db1", "days": 90, "used": False},
            {"key": "af21de45-0a09-48d4-a741-d857161a0137", "days": 90, "used": False},
            {"key": "53b3a2e0-8121-4f8a-b71d-ccb41855efa7", "days": 180, "used": False},
            {"key": "1b378b46-14f9-4e78-b945-4bfa5acee61d", "days": 180, "used": False},
            {"key": "ab579ab3-a97c-4be7-b4ae-cd2a55e7d94b", "days": 365, "used": False},
            {"key": "c70abf3d-7a0b-43c6-a5a8-693110d1e2cb", "days": 365, "used": False},
        ]
        return premade_keys
    
    def __init__(self):
        self.panel_url = XUI_PANEL_URL
        self.username = XUI_USERNAME
        self.password = XUI_PASSWORD
        self.session = requests.Session()
        print(f"🔧 XUIManager инициализирован: panel_url={self.panel_url}, username={self.username}")

    def login(self):
        """Аутентификация в X-UI"""
        print(f"🔐 Попытка логина в X-UI: {self.panel_url}/login")
        login_data = {
            "username": self.username,
            "password": self.password
        }
        try:
            response = self.session.post(f"{self.panel_url}/login", data=login_data)
            print(f"🔐 Ответ логина: статус {response.status_code}")
            if response.status_code == 200:
                print("✅ Логин успешен")
            else:
                print(f"❌ Логин неудачен: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Ошибка при логине: {e}")
            return False
    
    def create_client(self, user_id, days=30):
        """Создать клиента через X-UI API"""
        print(f"🔧 XUIManager.create_client: user_id={user_id}, days={days}")
        
        try:
            # Сначала логинимся
            print("🔐 Выполняем логин...")
            if not self.login():
                error_msg = "Ошибка авторизации в X-UI"
                print(f"❌ {error_msg}")
                return {"success": False, "msg": error_msg}

            # Получаем список инбаундов
            print("📡 Получаем список инбаундов...")
            response = self.session.get(f"{self.panel_url}/panel/api/inbounds")
            print(f"📡 Ответ получения инбаундов: статус {response.status_code}")
            
            if response.status_code != 200:
                error_msg = f"Ошибка получения инбаундов: {response.status_code}"
                print(f"❌ {error_msg}")
                return {"success": False, "msg": error_msg}
            
            inbounds = response.json().get('obj', [])
            print(f"📡 Найдено инбаундов: {len(inbounds)}")
            
            if not inbounds:
                error_msg = "Нет настроенных инбаундов"
                print(f"❌ {error_msg}")
                return {"success": False, "msg": error_msg}

            # Берем первый инбаунд
            inbound = inbounds[0]
            inbound_id = inbound['id']
            print(f"📡 Используем инбаунд ID: {inbound_id}")

            # Создаем клиента
            client_uuid = str(uuid.uuid4())
            print(f"🔑 Генерируем UUID клиента: {client_uuid}")
            
            client_data = {
                "id": inbound_id,
                "settings": json.dumps({
                    "clients": [{
                        "id": client_uuid,
                        "flow": "xtls-rprx-vision",
                        "email": f"user{user_id}@vpn.com"
                    }]
                })
            }

            print(f"📤 Отправляем запрос на создание клиента...")
            response = self.session.post(f"{self.panel_url}/panel/api/inbounds/addClient", 
                                       data=client_data)
            
            print(f"📤 Ответ создания клиента: статус {response.status_code}")
            print(f"📤 Текст ответа: {response.text}")
            
            if response.status_code == 200:
                # Генерируем конфиг
                vpn_config = self.generate_vless_config(client_uuid, days)
                print(f"✅ Клиент успешно создан!")
                print(f"📧 Email: user{user_id}@vpn.com")
                print(f"🔑 UUID: {client_uuid}")
                print(f"🔗 Конфиг: {vpn_config[:50]}...")
                
                result = {
                    "success": True,
                    "email": f"user{user_id}@vpn.com",
                    "config": vpn_config,
                    "key": client_uuid
                }
                return result
            else:
                error_msg = f"Ошибка X-UI: {response.text}"
                print(f"❌ {error_msg}")
                return {"success": False, "msg": error_msg}

        except Exception as e:
            error_msg = f"Исключение: {str(e)}"
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
            return {"success": False, "msg": error_msg}
    
    def generate_vless_config(self, client_id, days=30):
        """Генерация VLESS конфига"""
        print(f"🔧 Генерация конфига для client_id: {client_id}")
        config = f"vless://{client_id}@{SERVER_IP}:{SERVER_PORT}?type=tcp&encryption=none&security=reality&pbk=9JkCx1FL-npWWprgSQYSWWL3erYXEb3sUOZP4aTWnw8&fp=chrome&sni=google.com&sid=b5d76e&spx=%2F&flow=xtls-rprx-vision#TOP_NOTCH_VPN_{days}days"
        print(f"🔧 Сгенерирован конфиг: {config[:80]}...")
        return config

# Глобальный экземпляр
xui_manager = XUIManager()
print("✅ XUIManager создан и готов к работе")
