import sqlite3
import os
from config import DATABASE_PATH

def fix_database():
    """Исправление базы данных"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        print("🔧 Исправление базы данных...")
        
        # Проверяем существующие колонки в таблице users
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        print(f"📋 Существующие колонки: {columns}")
        
        # Добавляем недостающие колонки
        if 'subscription_status' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN subscription_status TEXT DEFAULT 'inactive'")
            print("✅ Добавлена колонка subscription_status")
        
        if 'subscription_expires' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN subscription_expires TIMESTAMP")
            print("✅ Добавлена колонка subscription_expires")
        
        if 'messages_count' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN messages_count INTEGER DEFAULT 0")
            print("✅ Добавлена колонка messages_count")
        
        if 'show_translation' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN show_translation BOOLEAN DEFAULT 1")
            print("✅ Добавлена колонка show_translation")
        
        # Сбрасываем все подписки
        cursor.execute("""
            UPDATE users 
            SET subscription_status = 'inactive', 
                subscription_expires = NULL, 
                messages_count = 0
        """)
        print("✅ Все подписки сброшены")
        
        conn.commit()
        conn.close()
        
        print("🎉 База данных исправлена!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def show_users():
    """Показать пользователей"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT user_id, username, first_name, subscription_status, messages_count 
            FROM users 
            ORDER BY user_id
        """)
        
        users = cursor.fetchall()
        print(f"\n👥 Пользователи ({len(users)}):")
        print("-" * 80)
        
        for user in users:
            user_id, username, first_name, status, messages = user
            print(f"ID: {user_id} | @{username} | {first_name} | Статус: {status} | Сообщений: {messages}/3")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🔄 Исправление базы данных")
    print("=" * 50)
    
    fix_database()
    show_users() 