import sqlite3
import asyncio
from config import DATABASE_PATH
from database import Database

async def debug_subscription(user_id: int):
    """Отладка подписки пользователя"""
    print(f"🔍 Отладка подписки для пользователя {user_id}")
    print("=" * 50)
    
    # Проверяем базу данных напрямую
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, first_name, subscription_status, subscription_expires, messages_count
            FROM users WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            user_id_db, username, first_name, status, expires, messages = result
            print(f"📊 Данные из БД:")
            print(f"   ID: {user_id_db}")
            print(f"   Username: @{username}")
            print(f"   Имя: {first_name}")
            print(f"   Статус: {status}")
            print(f"   Истекает: {expires}")
            print(f"   Сообщений: {messages}/3")
        else:
            print(f"❌ Пользователь {user_id} не найден в БД")
            return
    except Exception as e:
        print(f"❌ Ошибка БД: {e}")
        return
    
    # Проверяем через Database класс
    try:
        db = Database()
        subscription = await db.get_user_subscription_status(user_id)
        print(f"\n📋 Результат get_user_subscription_status:")
        print(f"   Статус: {subscription['status']}")
        print(f"   Истекает: {subscription['expires']}")
        print(f"   Сообщений: {subscription['messages_count']}")
        
        can_send = await db.can_user_send_message(user_id)
        print(f"\n✅ can_user_send_message: {can_send}")
        
    except Exception as e:
        print(f"❌ Ошибка Database класса: {e}")

def show_all_users():
    """Показать всех пользователей"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT user_id, username, first_name, subscription_status, messages_count 
            FROM users 
            ORDER BY user_id
        """)
        
        users = cursor.fetchall()
        print(f"\n👥 Всего пользователей: {len(users)}")
        print("-" * 80)
        
        for user in users:
            user_id, username, first_name, status, messages = user
            print(f"ID: {user_id} | @{username} | {first_name} | Статус: {status} | Сообщений: {messages}/3")
        
        conn.close()
        return users
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return []

if __name__ == "__main__":
    print("🔍 Отладка подписки")
    print("=" * 50)
    
    # Показываем всех пользователей
    users = show_all_users()
    
    if not users:
        print("❌ Нет пользователей в базе данных")
        exit()
    
    try:
        user_id = int(input("\nВведите ID пользователя для отладки: "))
        asyncio.run(debug_subscription(user_id))
    except ValueError:
        print("❌ Неверный ID пользователя")
    except KeyboardInterrupt:
        print("\n👋 Отменено") 