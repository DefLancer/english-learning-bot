import openai
from config import OPENAI_API_KEY, LESSON_TOPICS, DIFFICULTY_LEVELS

class AIHandler:
    def __init__(self):
        openai.api_key = OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
    
    async def generate_conversation_response(self, user_message, user_level, topic=None, context=""):
        """Генерация ответа для свободной беседы"""
        system_prompt = f"""Ты - преподаватель английского языка. Отвечай КРАТКО и ПОЛЕЗНО.

        Уровень ученика: {user_level}
        
        ПРАВИЛА:
        1. Отвечай на английском (1-2 предложения)
        2. Используй слова ученика
        3. Исправляй ошибки кратко
        4. Задавай простой вопрос
        
        ФОРМАТ (МАКСИМУМ 2 ПРЕДЛОЖЕНИЯ):
        - Ответ на английском
        - Простой вопрос
        
        Сообщение ученика: "{user_message}"
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=80,  # Еще меньше для краткости
                temperature=0.3,  # Меньше для стабильности
                timeout=10  # Таймаут 10 секунд
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Sorry, I'm having trouble responding right now. Let's continue our conversation! ({str(e)})"
    
    async def check_grammar(self, text, level):
        """Проверка грамматики в тексте пользователя"""
        system_prompt = f"""Проверь грамматику для уровня {level}.

        ФОРМАТ (КРАТКО):
        ✅ Если правильно: "Perfect!"
        ❌ Если ошибки: "Fix: [исправление]"
        
        Текст: "{text}"
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt}
                ],
                max_tokens=50,  # Еще меньше для краткости
                temperature=0.2,  # Меньше для стабильности
                timeout=8  # Таймаут 8 секунд
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Grammar check failed: {str(e)}"
    
    async def create_practice_exercise(self, user_message, user_level):
        """Создание практического упражнения на основе сообщения пользователя"""
        system_prompt = f"""Создай практическое упражнение на основе сообщения пользователя для уровня {user_level}.
        
        СООБЩЕНИЕ ПОЛЬЗОВАТЕЛЯ: "{user_message}"
        
        СОЗДАЙ УПРАЖНЕНИЕ:
        1. Выбери грамматическую тему из сообщения
        2. Создай 3 предложения с пропусками
        3. Добавь правильные ответы
        4. Объясни правило
        
        ФОРМАТ:
        📝 Practice Exercise:
        [3 предложения с пропусками]
        
        ✅ Answers:
        [правильные ответы]
        
        📚 Rule:
        [объяснение грамматического правила]
        
        💡 Tip:
        [полезный совет]
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt}
                ],
                max_tokens=200,
                temperature=0.7,
                timeout=10
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Exercise creation failed: {str(e)}"
    
    async def translate_to_russian(self, english_text: str) -> str:
        """Перевод текста с английского на русский"""
        try:
            system_prompt = """Ты - профессиональный переводчик с английского на русский язык.

            ПРАВИЛА ПЕРЕВОДА:
            1. Переводи точно и естественно
            2. Сохраняй стиль и тон оригинала
            3. Адаптируй под русский язык
            4. Не добавляй лишних слов
            
            ФОРМАТ: Только перевод, без дополнительных комментариев.
            
            Английский текст для перевода: "{english_text}"
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": english_text}
                ],
                max_tokens=100,
                temperature=0.3,
                timeout=8
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Ошибка перевода: {str(e)}"
    
    async def generate_10_words(self, level: str) -> str:
        """Генерация 10 слов для изучения"""
        try:
            system_prompt = f"""Ты - преподаватель английского языка. Создай список из 10 полезных английских слов для уровня {level}.

            ФОРМАТ:
            1. Слово на английском
            2. Транскрипция в квадратных скобках
            3. Перевод на русский
            4. Простой пример использования
            
            ПРАВИЛА:
            - Выбирай слова, подходящие для уровня {level}
            - Включай разные части речи (существительные, глаголы, прилагательные)
            - Делай примеры простыми и понятными
            - Выбирай слова, которые часто используются в разговорной речи
            
            Создай список из 10 слов в формате:
            
            1. **word** [транскрипция] - перевод
               Пример: "I like this word."
            
            2. **word** [транскрипция] - перевод
               Пример: "This is a good example."
            
            И так далее для всех 10 слов.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt}
                ],
                max_tokens=400,
                temperature=0.7,
                timeout=15
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Ошибка генерации слов: {str(e)}" 