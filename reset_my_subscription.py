import sqlite3
from config import DATABASE_PATH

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
        
        if cursor.rowcount > 0:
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
        else:
            print(f"❌ Пользователь с ID {user_id} не найден")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def reset_all_subscriptions():
    """Сброс всех подписок"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Сбрасываем все подписки
        cursor.execute("""
            UPDATE users 
            SET subscription_status = 'inactive', 
                subscription_expires = NULL, 
                messages_count = 0
        """)
        
        conn.commit()
        print(f"✅ Сброшены подписки для {cursor.rowcount} пользователей")
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🔄 Сброс подписки")
    print("=" * 50)
    
    # Показываем всех пользователей
    users = show_all_users()
    
    if not users:
        print("❌ Нет пользователей в базе данных")
        exit()
    
    print("\n🎯 Выберите действие:")
    print("1. Сбросить подписку конкретного пользователя")
    print("2. Сбросить ВСЕ подписки")
    print("3. Только показать пользователей")
    
    try:
        choice = input("\nВведите номер (1-3): ").strip()
        
        if choice == "1":
            user_id = int(input("Введите ID пользователя: "))
            reset_user_subscription(user_id)
        elif choice == "2":
            confirm = input("⚠️  Вы уверены? Это сбросит ВСЕ подписки! (y/N): ").strip().lower()
            if confirm == 'y':
                reset_all_subscriptions()
            else:
                print("❌ Отменено")
        elif choice == "3":
            print("✅ Пользователи показаны выше")
        else:
            print("❌ Неверный выбор")
            
    except ValueError:
        print("❌ Неверный ID пользователя")
    except KeyboardInterrupt:
        print("\n👋 Отменено") 