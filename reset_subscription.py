import sqlite3
import os
from config import DATABASE_PATH

def reset_user_subscription(user_id: int):
    """Сброс подписки пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Сбрасываем подписку
        cursor.execute("""
            UPDATE users 
            SET subscription_status = 'inactive', 
                subscription_expires = NULL, 
                messages_count = 0 
            WHERE user_id = ?
        """, (user_id,))
        
        conn.commit()
        print(f"✅ Подписка пользователя {user_id} сброшена")
        
        # Проверяем результат
        cursor.execute("""
            SELECT subscription_status, subscription_expires, messages_count 
            FROM users 
            WHERE user_id = ?
        """, (user_id,))
        
        result = cursor.fetchone()
        if result:
            print(f"📊 Статус: {result[0]}")
            print(f"📅 Истекает: {result[1]}")
            print(f"💬 Сообщений: {result[2]}/3")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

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
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🔄 Сброс подписки пользователя")
    print("=" * 50)
    
    # Показываем всех пользователей
    show_all_users()
    
    # Запрашиваем ID пользователя
    try:
        user_id = int(input("\nВведите ID пользователя для сброса подписки: "))
        reset_user_subscription(user_id)
    except ValueError:
        print("❌ Неверный ID пользователя")
    except KeyboardInterrupt:
        print("\n👋 Отменено") 