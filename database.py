import sqlite3
import asyncio
from datetime import datetime
from config import DATABASE_PATH

class Database:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                level TEXT DEFAULT 'Beginner',
                voice_preference TEXT DEFAULT 'male',
                show_translation BOOLEAN DEFAULT 1,
                subscription_status TEXT DEFAULT 'inactive',
                subscription_expires TIMESTAMP,
                messages_count INTEGER DEFAULT 0
            )
        ''')
        
        # Проверяем, есть ли поле show_translation в существующей таблице
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Если поля нет, добавляем его
        if 'show_translation' not in columns:
            try:
                cursor.execute('ALTER TABLE users ADD COLUMN show_translation BOOLEAN DEFAULT 1')
                print("Added show_translation column to users table")
            except Exception as e:
                print(f"Error adding show_translation column: {e}")
        
        # Таблица сессий обучения
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_type TEXT,
                topic TEXT,
                difficulty TEXT,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                messages_count INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица прогресса
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                topic TEXT,
                vocabulary_learned INTEGER DEFAULT 0,
                grammar_exercises_completed INTEGER DEFAULT 0,
                pronunciation_practice INTEGER DEFAULT 0,
                last_practice TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица настроек пользователя
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                voice_enabled BOOLEAN DEFAULT 1,
                text_enabled BOOLEAN DEFAULT 1,
                daily_goal INTEGER DEFAULT 10,
                reminder_time TEXT DEFAULT '09:00',
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица обратной связи
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                first_name TEXT,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица прогресса пользователя
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_date DATE DEFAULT CURRENT_DATE,
                messages_sent INTEGER DEFAULT 0,
                words_learned INTEGER DEFAULT 0,
                voice_messages INTEGER DEFAULT 0,
                text_messages INTEGER DEFAULT 0,
                total_time_minutes INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица изученных слов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learned_words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                word TEXT,
                translation TEXT,
                learned_date DATE DEFAULT CURRENT_DATE,
                review_count INTEGER DEFAULT 0,
                last_review DATE,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    async def add_user(self, user_id, username, first_name, last_name):
        """Добавление нового пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, username, first_name, last_name)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, first_name, last_name))
        
        # Добавляем настройки по умолчанию
        cursor.execute('''
            INSERT OR IGNORE INTO user_settings (user_id)
            VALUES (?)
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    async def get_user(self, user_id):
        """Получение информации о пользователе"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        
        conn.close()
        return user
    
    async def update_user_level(self, user_id, level):
        """Обновление уровня пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET language_level = ? WHERE user_id = ?
        ''', (level, user_id))
        
        conn.commit()
        conn.close()
    
    async def update_voice_preference(self, user_id, voice):
        """Обновление предпочтений голоса"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET voice_preference = ? WHERE user_id = ?
        ''', (voice, user_id))
        
        conn.commit()
        conn.close()
    
    async def get_translation_setting(self, user_id):
        """Получение настройки перевода"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT show_translation FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            
            conn.close()
            return result[0] if result else True  # По умолчанию показываем перевод
        except Exception as e:
            print(f"Error getting translation setting: {e}")
            return True  # По умолчанию показываем перевод при ошибке
    
    async def update_translation_setting(self, user_id, show_translation):
        """Обновление настройки перевода"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET show_translation = ? WHERE user_id = ?
            ''', (show_translation, user_id))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error updating translation setting: {e}")
    
    async def save_feedback(self, user_id, username, first_name, message):
        """Сохранение обратной связи"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO feedback (user_id, username, first_name, message)
                VALUES (?, ?, ?, ?)
            ''', (user_id, username, first_name, message))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error saving feedback: {e}")
    
    async def get_feedback_list(self, limit=50):
        """Получение списка обратной связи (для администратора)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, first_name, message, created_at
                FROM feedback
                ORDER BY created_at DESC
                LIMIT ?
            ''', (limit,))
            
            feedback_list = cursor.fetchall()
            conn.close()
            return feedback_list
        except Exception as e:
            print(f"Error getting feedback list: {e}")
            return []
    
    async def get_user_progress(self, user_id):
        """Получение прогресса пользователя"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Получаем общую статистику
            cursor.execute('''
                SELECT 
                    COUNT(DISTINCT session_date) as total_days,
                    SUM(messages_sent) as total_messages,
                    SUM(words_learned) as total_words,
                    SUM(voice_messages) as total_voice,
                    SUM(text_messages) as total_text,
                    SUM(total_time_minutes) as total_time
                FROM user_progress 
                WHERE user_id = ?
            ''', (user_id,))
            
            stats = cursor.fetchone()
            
            # Получаем последние 7 дней активности
            cursor.execute('''
                SELECT session_date, messages_sent, words_learned, voice_messages, text_messages
                FROM user_progress 
                WHERE user_id = ?
                ORDER BY session_date DESC
                LIMIT 7
            ''', (user_id,))
            
            recent_activity = cursor.fetchall()
            
            # Получаем количество изученных слов
            cursor.execute('''
                SELECT COUNT(*) FROM learned_words WHERE user_id = ?
            ''', (user_id,))
            
            learned_words_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'stats': stats,
                'recent_activity': recent_activity,
                'learned_words_count': learned_words_count
            }
        except Exception as e:
            print(f"Error getting user progress: {e}")
            return None
    
    async def update_progress(self, user_id, message_type='text', words_learned=0):
        """Обновление прогресса пользователя"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Проверяем, есть ли запись на сегодня
            cursor.execute('''
                SELECT id FROM user_progress 
                WHERE user_id = ? AND session_date = CURRENT_DATE
            ''', (user_id,))
            
            existing_record = cursor.fetchone()
            
            if existing_record:
                # Обновляем существующую запись
                if message_type == 'voice':
                    cursor.execute('''
                        UPDATE user_progress 
                        SET messages_sent = messages_sent + 1,
                            voice_messages = voice_messages + 1,
                            words_learned = words_learned + ?,
                            total_time_minutes = total_time_minutes + 2
                        WHERE user_id = ? AND session_date = CURRENT_DATE
                    ''', (words_learned, user_id))
                else:
                    cursor.execute('''
                        UPDATE user_progress 
                        SET messages_sent = messages_sent + 1,
                            text_messages = text_messages + 1,
                            words_learned = words_learned + ?,
                            total_time_minutes = total_time_minutes + 1
                        WHERE user_id = ? AND session_date = CURRENT_DATE
                    ''', (words_learned, user_id))
            else:
                # Создаем новую запись
                if message_type == 'voice':
                    cursor.execute('''
                        INSERT INTO user_progress 
                        (user_id, messages_sent, voice_messages, words_learned, total_time_minutes)
                        VALUES (?, 1, 1, ?, 2)
                    ''', (user_id, words_learned))
                else:
                    cursor.execute('''
                        INSERT INTO user_progress 
                        (user_id, messages_sent, text_messages, words_learned, total_time_minutes)
                        VALUES (?, 1, 0, ?, 1)
                    ''', (user_id, words_learned))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error updating progress: {e}")
    
    async def add_learned_word(self, user_id, word, translation):
        """Добавление изученного слова"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Проверяем, не изучено ли уже это слово
            cursor.execute('''
                SELECT id FROM learned_words 
                WHERE user_id = ? AND word = ?
            ''', (user_id, word))
            
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO learned_words (user_id, word, translation)
                    VALUES (?, ?, ?)
                ''', (user_id, word, translation))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error adding learned word: {e}")
    
    async def get_learned_words(self, user_id, limit=20):
        """Получение изученных слов пользователя"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT word, translation, learned_date, review_count
                FROM learned_words 
                WHERE user_id = ?
                ORDER BY learned_date DESC
                LIMIT ?
            ''', (user_id, limit))
            
            words = cursor.fetchall()
            conn.close()
            return words
        except Exception as e:
            print(f"Error getting learned words: {e}")
            return []
    
    async def get_user_subscription_status(self, user_id):
        """Получение статуса подписки пользователя"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT subscription_status, subscription_expires, messages_count
                FROM users WHERE user_id = ?
            ''', (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return {'status': 'inactive', 'expires': None, 'messages_count': 0}
            
            status, expires, messages_count = result
            
            # Проверяем, не истекла ли подписка
            if status == 'active' and expires:
                try:
                    from datetime import datetime
                    exp_dt = datetime.fromisoformat(expires.replace('Z', '+00:00'))
                    if exp_dt <= datetime.now():
                        # Подписка истекла
                        await self.update_subscription_status(user_id, 'inactive')
                        status = 'inactive'
                except:
                    pass
            
            return {
                'status': status,
                'expires': expires,
                'messages_count': messages_count or 0
            }
        except Exception as e:
            print(f"Error getting subscription status: {e}")
            return {'status': 'inactive', 'expires': None, 'messages_count': 0}
    
    async def update_subscription_status(self, user_id, status, expires=None):
        """Обновление статуса подписки"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if expires:
                cursor.execute('''
                    UPDATE users 
                    SET subscription_status = ?, subscription_expires = ?
                    WHERE user_id = ?
                ''', (status, expires, user_id))
            else:
                cursor.execute('''
                    UPDATE users 
                    SET subscription_status = ?, subscription_expires = NULL
                    WHERE user_id = ?
                ''', (status, user_id))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error updating subscription status: {e}")
    
    async def increment_messages_count(self, user_id):
        """Увеличение счетчика сообщений"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users 
                SET messages_count = COALESCE(messages_count, 0) + 1
                WHERE user_id = ?
            ''', (user_id,))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error incrementing messages count: {e}")
    
    async def can_user_send_message(self, user_id):
        """Проверка, может ли пользователь отправить сообщение"""
        subscription = await self.get_user_subscription_status(user_id)
        
        # Если есть активная подписка - можно отправлять
        if subscription['status'] == 'active':
            return True
        
        # Если нет подписки, проверяем количество сообщений
        messages_count = subscription['messages_count']
        return messages_count < 3  # Первые 3 сообщения бесплатно 