#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os
from datetime import datetime

def view_feedback():
    """Просмотр обратной связи из базы данных"""
    db_path = "english_bot.db"
    
    if not os.path.exists(db_path):
        print("❌ База данных не найдена!")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Проверяем, существует ли таблица feedback
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='feedback'")
        if not cursor.fetchone():
            print("❌ Таблица обратной связи еще не создана!")
            print("   (Пользователи еще не отправляли предложения)")
            return
        
        # Получаем все предложения
        cursor.execute('''
            SELECT user_id, username, first_name, message, created_at
            FROM feedback
            ORDER BY created_at DESC
        ''')
        
        feedback_list = cursor.fetchall()
        
        if not feedback_list:
            print("📭 Пока нет предложений от пользователей")
            return
        
        print(f"💡 **ОБРАТНАЯ СВЯЗЬ** ({len(feedback_list)} предложений)\n")
        print("=" * 80)
        
        for i, (user_id, username, first_name, message, created_at) in enumerate(feedback_list, 1):
            # Форматируем дату
            if created_at:
                try:
                    dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    date_str = created_at
            else:
                date_str = "Неизвестно"
            
            print(f"📝 **Предложение #{i}**")
            print(f"👤 Пользователь: {first_name or 'Неизвестно'} (@{username or 'без username'})")
            print(f"🆔 ID: {user_id}")
            print(f"📅 Дата: {date_str}")
            print(f"💬 Сообщение:")
            print(f"   {message}")
            print("-" * 80)
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при чтении базы данных: {e}")

if __name__ == "__main__":
    view_feedback() 