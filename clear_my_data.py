#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для очистки данных пользователя для тестирования
"""

import sqlite3
import os
from config import DATABASE_PATH

def clear_user_data(user_id):
    """Очистка данных пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Сбрасываем подписку и счетчик сообщений
        cursor.execute('''
            UPDATE users 
            SET subscription_status = 'inactive', 
                subscription_expires = NULL, 
                messages_count = 0
            WHERE user_id = ?
        ''', (user_id,))
        
        # Удаляем прогресс
        cursor.execute('DELETE FROM user_progress WHERE user_id = ?', (user_id,))
        
        # Удаляем изученные слова
        cursor.execute('DELETE FROM learned_words WHERE user_id = ?', (user_id,))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Данные пользователя {user_id} очищены!")
        print("Теперь у вас 0/3 сообщений и нет подписки")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    # Ваш ID из базы данных
    MY_USER_ID = 7576099116
    
    print("🧹 Очистка данных пользователя")
    print("=" * 50)
    print(f"ID пользователя: {MY_USER_ID}")
    
    clear_user_data(MY_USER_ID)
    
    print("\n🎯 Теперь можете тестировать 3 бесплатных сообщения!") 