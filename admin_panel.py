#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os
from datetime import datetime, timedelta

class AdminPanel:
    def __init__(self):
        self.db_path = "english_bot.db"
    
    def view_users(self):
        """Просмотр всех пользователей"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, first_name, last_name, level, voice_preference, 
                       created_at, subscription_status, subscription_expires, messages_count
                FROM users
                ORDER BY created_at DESC
            ''')
            
            users = cursor.fetchall()
            
            if not users:
                print("📭 Пока нет пользователей")
                return
            
            print(f"👥 **ПОЛЬЗОВАТЕЛИ** ({len(users)} человек)\n")
            print("=" * 100)
            
            for i, (user_id, username, first_name, last_name, level, voice_pref, 
                   created_at, sub_status, sub_expires, messages_count) in enumerate(users, 1):
                
                # Форматируем дату
                if created_at:
                    try:
                        dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        date_str = dt.strftime("%d.%m.%Y %H:%M")
                    except:
                        date_str = created_at
                else:
                    date_str = "Неизвестно"
                
                # Статус подписки
                if sub_status == 'active' and sub_expires:
                    try:
                        exp_dt = datetime.fromisoformat(sub_expires.replace('Z', '+00:00'))
                        if exp_dt > datetime.now():
                            sub_info = f"✅ Активна до {exp_dt.strftime('%d.%m.%Y')}"
                        else:
                            sub_info = "❌ Истекла"
                    except:
                        sub_info = "❓ Ошибка даты"
                else:
                    sub_info = "❌ Нет подписки"
                
                print(f"👤 **Пользователь #{i}**")
                print(f"🆔 ID: {user_id}")
                print(f"📝 Имя: {first_name or 'Неизвестно'} {last_name or ''}")
                print(f"🔗 Username: @{username or 'без username'}")
                print(f"📊 Уровень: {level or 'Не указан'}")
                print(f"🎤 Голос: {voice_pref or 'Не выбран'}")
                print(f"📅 Регистрация: {date_str}")
                print(f"💬 Сообщений: {messages_count or 0}")
                print(f"💎 Подписка: {sub_info}")
                print("-" * 100)
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при чтении пользователей: {e}")
    
    def view_subscriptions(self):
        """Просмотр подписок"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, first_name, subscription_status, 
                       subscription_expires, messages_count
                FROM users
                WHERE subscription_status = 'active'
                ORDER BY subscription_expires DESC
            ''')
            
            subscriptions = cursor.fetchall()
            
            if not subscriptions:
                print("📭 Нет активных подписок")
                return
            
            print(f"💎 **АКТИВНЫЕ ПОДПИСКИ** ({len(subscriptions)})\n")
            print("=" * 80)
            
            for user_id, username, first_name, status, expires, messages in subscriptions:
                try:
                    exp_dt = datetime.fromisoformat(expires.replace('Z', '+00:00'))
                    days_left = (exp_dt - datetime.now()).days
                    exp_str = exp_dt.strftime('%d.%m.%Y')
                except:
                    days_left = "Ошибка"
                    exp_str = expires
                
                print(f"👤 {first_name or 'Неизвестно'} (@{username or 'без username'})")
                print(f"🆔 ID: {user_id}")
                print(f"📅 Истекает: {exp_str} (через {days_left} дней)")
                print(f"💬 Сообщений: {messages or 0}")
                print("-" * 80)
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при чтении подписок: {e}")
    
    def view_feedback(self):
        """Просмотр обратной связи"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, first_name, message, created_at
                FROM feedback
                ORDER BY created_at DESC
                LIMIT 20
            ''')
            
            feedback_list = cursor.fetchall()
            
            if not feedback_list:
                print("📭 Пока нет обратной связи")
                return
            
            print(f"💡 **ОБРАТНАЯ СВЯЗЬ** ({len(feedback_list)} последних)\n")
            print("=" * 80)
            
            for i, (user_id, username, first_name, message, created_at) in enumerate(feedback_list, 1):
                if created_at:
                    try:
                        dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        date_str = dt.strftime("%d.%m.%Y %H:%M")
                    except:
                        date_str = created_at
                else:
                    date_str = "Неизвестно"
                
                print(f"📝 **Предложение #{i}**")
                print(f"👤 {first_name or 'Неизвестно'} (@{username or 'без username'})")
                print(f"🆔 ID: {user_id}")
                print(f"📅 {date_str}")
                print(f"💬 {message}")
                print("-" * 80)
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при чтении обратной связи: {e}")
    
    def add_subscription(self, user_id, days=30):
        """Добавить подписку пользователю"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            expires = (datetime.now() + timedelta(days=days)).isoformat()
            
            cursor.execute('''
                UPDATE users 
                SET subscription_status = 'active', subscription_expires = ?
                WHERE user_id = ?
            ''', (expires, user_id))
            
            if cursor.rowcount > 0:
                print(f"✅ Подписка добавлена пользователю {user_id} на {days} дней")
            else:
                print(f"❌ Пользователь {user_id} не найден")
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при добавлении подписки: {e}")
    
    def remove_subscription(self, user_id):
        """Удалить подписку пользователя"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users 
                SET subscription_status = 'inactive', subscription_expires = NULL
                WHERE user_id = ?
            ''', (user_id,))
            
            if cursor.rowcount > 0:
                print(f"✅ Подписка удалена у пользователя {user_id}")
            else:
                print(f"❌ Пользователь {user_id} не найден")
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при удалении подписки: {e}")

def main():
    admin = AdminPanel()
    
    while True:
        print("\n🔧 **АДМИН-ПАНЕЛЬ**")
        print("1. 👥 Просмотр пользователей")
        print("2. 💎 Активные подписки")
        print("3. 💡 Обратная связь")
        print("4. ➕ Добавить подписку (250 звезд)")
        print("5. ➖ Удалить подписку")
        print("6. ❌ Выход")
        
        choice = input("\nВыберите действие (1-6): ").strip()
        
        if choice == "1":
            admin.view_users()
        elif choice == "2":
            admin.view_subscriptions()
        elif choice == "3":
            admin.view_feedback()
        elif choice == "4":
            user_id = input("Введите ID пользователя: ").strip()
            days = input("Количество дней (по умолчанию 30): ").strip()
            try:
                user_id = int(user_id)
                days = int(days) if days else 30
                admin.add_subscription(user_id, days)
                print(f"✅ Подписка на {days} дней добавлена пользователю {user_id}")
                print("💡 Стоимость: 250 Telegram Stars")
            except ValueError:
                print("❌ Неверный формат ID или количества дней")
        elif choice == "5":
            user_id = input("Введите ID пользователя: ").strip()
            try:
                user_id = int(user_id)
                admin.remove_subscription(user_id)
            except ValueError:
                print("❌ Неверный формат ID")
        elif choice == "6":
            print("👋 До свидания!")
            break
        else:
            print("❌ Неверный выбор")

if __name__ == "__main__":
    main() 