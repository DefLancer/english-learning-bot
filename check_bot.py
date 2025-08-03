import requests
import json
from config import BOT_TOKEN

def check_bot_status():
    """Проверка статуса бота"""
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getMe"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                bot_info = data['result']
                print("✅ Бот работает!")
                print(f"🤖 Имя: {bot_info.get('first_name')}")
                print(f"👤 Username: @{bot_info.get('username')}")
                print(f"🆔 ID: {bot_info.get('id')}")
                print(f"📝 Может присоединяться к группам: {bot_info.get('can_join_groups')}")
                print(f"📢 Может читать сообщения: {bot_info.get('can_read_all_group_messages')}")
                print(f"🔧 Поддерживает inline режим: {bot_info.get('supports_inline_queries')}")
                return True
            else:
                print(f"❌ Ошибка API: {data.get('description')}")
                return False
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return False

def check_webhook():
    """Проверка webhook"""
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                webhook_info = data['result']
                print(f"\n🌐 Webhook статус:")
                print(f"URL: {webhook_info.get('url', 'Не установлен')}")
                print(f"Последняя ошибка: {webhook_info.get('last_error_message', 'Нет')}")
                print(f"Последнее обновление: {webhook_info.get('last_error_date', 'Нет')}")
                return True
        return False
    except Exception as e:
        print(f"❌ Ошибка проверки webhook: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Проверка статуса бота")
    print("=" * 40)
    
    if check_bot_status():
        check_webhook()
        print("\n🎉 Бот готов к работе!")
    else:
        print("\n❌ Проблемы с ботом!") 