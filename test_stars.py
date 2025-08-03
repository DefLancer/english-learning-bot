import requests
import json
from config import BOT_TOKEN

def test_stars_api():
    """Тестирование Telegram Stars API"""
    print("🧪 Тестирование Telegram Stars API")
    print("=" * 50)
    
    # Тест 1: Проверка getMe
    print("1️⃣ Тест getMe...")
    try:
        response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getMe")
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                print(f"✅ Бот: {data['result']['first_name']} (@{data['result']['username']})")
                print(f"🆔 ID: {data['result']['id']}")
                print(f"🔧 Поддерживает inline: {data['result'].get('supports_inline_queries', False)}")
            else:
                print(f"❌ Ошибка API: {data.get('description')}")
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    # Тест 2: Проверка sendInvoice
    print("\n2️⃣ Тест sendInvoice...")
    try:
        test_user_id = 123456789  # Замените на реальный ID пользователя для тестирования
        
        invoice_data = {
            'chat_id': test_user_id,
            'title': 'Тестовая подписка',
            'description': 'Тестовый инвойс для проверки Stars API',
            'payload': 'test_payment_123',
            'provider_token': '',  # Пустая строка для цифровых товаров
            'currency': 'XTR',  # Telegram Stars
            'prices': [{'label': 'Тест', 'amount': 100}],  # 1 XTR в копейках
            'start_parameter': 'test_payment',
            'need_name': False,
            'need_phone_number': False,
            'need_email': False,
            'need_shipping_address': False,
            'send_phone_number_to_provider': False,
            'send_email_to_provider': False,
            'is_flexible': False
        }
        
        response = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendInvoice", json=invoice_data)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                print("✅ Инвойс создан успешно!")
                print(f"📋 Message ID: {data['result']['message_id']}")
                print(f"💬 Chat ID: {data['result']['chat']['id']}")
            else:
                print(f"❌ Ошибка создания инвойса: {data.get('description')}")
                print(f"📄 Код ошибки: {data.get('error_code')}")
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
            print(f"📄 Ответ: {response.text}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    # Тест 3: Проверка getWebhookInfo
    print("\n3️⃣ Тест getWebhookInfo...")
    try:
        response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo")
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                webhook_info = data['result']
                print(f"🌐 Webhook URL: {webhook_info.get('url', 'Не установлен')}")
                print(f"📊 Ожидающие обновления: {webhook_info.get('pending_update_count', 0)}")
                print(f"❌ Последняя ошибка: {webhook_info.get('last_error_message', 'Нет')}")
                print(f"📅 Последнее обновление: {webhook_info.get('last_error_date', 'Нет')}")
            else:
                print(f"❌ Ошибка API: {data.get('description')}")
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    # Тест 4: Проверка getUpdates
    print("\n4️⃣ Тест getUpdates...")
    try:
        response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates")
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                updates = data['result']
                print(f"📨 Получено обновлений: {len(updates)}")
                if updates:
                    print(f"🆔 Последний update_id: {updates[-1]['update_id']}")
                else:
                    print("📭 Нет новых обновлений")
            else:
                print(f"❌ Ошибка API: {data.get('description')}")
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    print("\n🎯 Рекомендации:")
    print("• Для тестирования используйте реальный user_id")
    print("• Убедитесь, что у пользователя есть Stars")
    print("• Проверьте логи бота при создании инвойса")
    print("• Для продакшена настройте webhook")

if __name__ == "__main__":
    test_stars_api() 