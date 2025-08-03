import random
from typing import Dict, List

class LocalResponses:
    def __init__(self):
        self.greetings = [
            "Hello! How are you today?",
            "Hi there! Nice to meet you!",
            "Good day! How's it going?",
            "Hey! Great to see you!",
            "Hello! I'm here to help you learn English!"
        ]
        
        self.questions = [
            "What would you like to talk about?",
            "How can I help you today?",
            "What's on your mind?",
            "Tell me something interesting!",
            "What would you like to practice?"
        ]
        
        self.encouragements = [
            "Great job! Keep practicing!",
            "Excellent! You're doing well!",
            "That's wonderful! Keep it up!",
            "Fantastic! You're making progress!",
            "Amazing! You're learning fast!"
        ]
        
        self.corrections = [
            "Good try! Here's a small correction:",
            "Almost perfect! Let me help you:",
            "Great effort! Here's the correct way:",
            "You're close! Here's the right form:",
            "Good attempt! Here's the proper way:"
        ]
        
        self.topics = {
            'greetings': [
                "Hello", "Hi", "Good morning", "Good afternoon", "Good evening",
                "How are you?", "Nice to meet you", "Pleased to meet you"
            ],
            'daily_routine': [
                "I wake up", "I have breakfast", "I go to work", "I have lunch",
                "I come home", "I have dinner", "I go to bed"
            ],
            'food': [
                "I like pizza", "I love coffee", "I eat vegetables", "I drink water",
                "I cook dinner", "I order food", "I go to restaurants"
            ],
            'travel': [
                "I travel by car", "I take the bus", "I fly by plane", "I go by train",
                "I visit museums", "I see sights", "I take photos"
            ]
        }
    
    def get_greeting(self) -> str:
        """Получить приветствие"""
        return random.choice(self.greetings)
    
    def get_question(self) -> str:
        """Получить вопрос"""
        return random.choice(self.questions)
    
    def get_encouragement(self) -> str:
        """Получить поощрение"""
        return random.choice(self.encouragements)
    
    def get_correction(self) -> str:
        """Получить фразу для исправления"""
        return random.choice(self.corrections)
    
    def get_topic_words(self, topic: str) -> List[str]:
        """Получить слова по теме"""
        return self.topics.get(topic, self.topics['greetings'])
    
    def generate_response(self, user_message: str, level: str = 'Beginner') -> str:
        """Генерировать ответ на основе сообщения пользователя"""
        message_lower = user_message.lower()
        words = message_lower.split()
        
        # Анализируем каждое слово и создаем уникальный ответ
        word_responses = []
        
        # Анализ по конкретным словам
        for word in words:
            if word in ['cat', 'dog', 'pet', 'animal']:
                word_responses.append("I love animals! Cats and dogs are wonderful pets. Do you have any pets?")
            elif word in ['food', 'eat', 'hungry', 'restaurant']:
                word_responses.append("Food is amazing! I love trying different cuisines. What's your favorite type of food?")
            elif word in ['work', 'job', 'office', 'career']:
                word_responses.append("Work is important! I'd love to hear about your job. What do you do for a living?")
            elif word in ['family', 'parents', 'children', 'sister', 'brother']:
                word_responses.append("Family is everything! Tell me about your family. How many siblings do you have?")
            elif word in ['travel', 'trip', 'vacation', 'country']:
                word_responses.append("Traveling is exciting! Where would you like to visit? I can help you learn travel vocabulary.")
            elif word in ['music', 'song', 'sing', 'play']:
                word_responses.append("Music is wonderful! What kind of music do you like? Do you play any instruments?")
            elif word in ['book', 'read', 'story', 'novel']:
                word_responses.append("Reading is great! What books do you enjoy? I love learning through stories.")
            elif word in ['sport', 'game', 'football', 'basketball']:
                word_responses.append("Sports are fun! Do you play any sports? I love watching and playing games.")
            elif word in ['movie', 'film', 'watch', 'cinema']:
                word_responses.append("Movies are fantastic! What's your favorite movie? I love watching films.")
            elif word in ['friend', 'friends', 'people', 'meet']:
                word_responses.append("Friends are important! How many friends do you have? Do you like meeting new people?")
            elif word in ['home', 'house', 'live', 'room']:
                word_responses.append("Home is where the heart is! Tell me about your home. Do you live in a house or apartment?")
            elif word in ['car', 'drive', 'transport', 'bus']:
                word_responses.append("Transportation is essential! How do you usually get around? Do you drive a car?")
            elif word in ['phone', 'computer', 'technology', 'internet']:
                word_responses.append("Technology is everywhere! Do you use your phone a lot? I love learning about new tech.")
            elif word in ['money', 'buy', 'shop', 'store']:
                word_responses.append("Shopping can be fun! What do you like to buy? Do you enjoy going to stores?")
            elif word in ['time', 'clock', 'hour', 'minute']:
                word_responses.append("Time flies! What time is it where you are? Do you manage your time well?")
            elif word in ['day', 'today', 'tomorrow', 'yesterday']:
                word_responses.append("Every day is a new opportunity! How was your day? What are your plans for tomorrow?")
            elif word in ['night', 'sleep', 'bed', 'dream']:
                word_responses.append("Sleep is important! How do you sleep? Do you remember your dreams?")
            elif word in ['morning', 'afternoon', 'evening']:
                word_responses.append("Different times of day have different vibes! What's your favorite time of day?")
            elif word in ['week', 'weekend', 'monday', 'friday']:
                word_responses.append("The week has a rhythm! Do you like weekdays or weekends better?")
            elif word in ['month', 'year', 'season', 'spring', 'summer', 'autumn', 'winter']:
                word_responses.append("Seasons change! What's your favorite season? Do you like the weather changes?")
            elif word in ['color', 'red', 'blue', 'green', 'yellow']:
                word_responses.append("Colors are beautiful! What's your favorite color? Colors can express emotions.")
            elif word in ['number', 'one', 'two', 'three', 'first', 'second']:
                word_responses.append("Numbers are everywhere! What's your lucky number? Numbers help us count and measure.")
            elif word in ['big', 'small', 'large', 'tiny']:
                word_responses.append("Size matters! Do you prefer big or small things? Size can affect our choices.")
            elif word in ['good', 'bad', 'nice', 'terrible']:
                word_responses.append("We all have opinions! What do you think makes something good or bad?")
            elif word in ['happy', 'sad', 'angry', 'excited']:
                word_responses.append("Emotions are important! How do you feel today? Emotions help us understand ourselves.")
            elif word in ['hello', 'hi', 'hey', 'goodbye']:
                word_responses.append("Greetings are polite! How do you usually greet people? Different cultures have different greetings.")
            elif word in ['thank', 'thanks', 'please', 'sorry']:
                word_responses.append("Politeness is important! 'Please' and 'thank you' are magic words. Do you use them often?")
            elif word in ['yes', 'no', 'maybe', 'sure']:
                word_responses.append("Simple words, big meanings! 'Yes' and 'no' are powerful. When do you use 'maybe'?")
            elif word in ['what', 'where', 'when', 'why', 'how']:
                word_responses.append("Question words are essential! They help us learn and understand. What questions do you ask most?")
            elif word in ['i', 'you', 'he', 'she', 'we', 'they']:
                word_responses.append("Pronouns are useful! They help us avoid repetition. Do you know all the English pronouns?")
            elif word in ['am', 'is', 'are', 'was', 'were']:
                word_responses.append("The verb 'to be' is fundamental! It's one of the most important verbs in English.")
            elif word in ['have', 'has', 'had', 'do', 'does', 'did']:
                word_responses.append("Auxiliary verbs are important! They help us form questions and negatives.")
            elif word in ['can', 'could', 'will', 'would', 'should', 'must']:
                word_responses.append("Modal verbs express possibility and necessity! They're very useful in English.")
        
        # Если нашли конкретные слова, используем их ответы
        if word_responses:
            return random.choice(word_responses)
        
        # Если не нашли конкретных слов, анализируем общий смысл
        if any(word in message_lower for word in ['how are you', 'how do you do']):
            return "I'm doing great, thank you for asking! How about you?"
        elif any(word in message_lower for word in ['name', 'call']):
            return "My name is English Learning Bot! I'm here to help you practice English."
        elif any(word in message_lower for word in ['study', 'learn', 'practice']):
            return f"{self.get_encouragement()} Let's practice English together! What would you like to learn?"
        else:
            # Анализируем длину и сложность сообщения
            if len(words) <= 2:
                return f"I see you said '{user_message}'. Can you tell me more about that? I'd love to learn more!"
            elif len(words) <= 5:
                return f"That's interesting! You said '{user_message}'. Can you expand on that? Tell me more details!"
            else:
                return f"Great! You're using more complex sentences. I understood: '{user_message}'. What would you like to discuss next?"
    
    def check_grammar(self, text: str) -> str:
        """Простая проверка грамматики"""
        text_lower = text.lower()
        
        # Простые правила
        if 'i am' in text_lower or 'i\'m' in text_lower:
            return "✅ Good use of 'I am' or 'I'm'! This is correct."
        
        elif 'i is' in text_lower:
            return "❌ Remember: use 'I am' or 'I'm', not 'I is'. The correct form is 'I am'."
        
        elif 'you is' in text_lower:
            return "❌ Remember: use 'you are' or 'you're', not 'you is'. The correct form is 'you are'."
        
        elif 'he are' in text_lower or 'she are' in text_lower:
            return "❌ Remember: use 'he is' or 'she is', not 'he are' or 'she are'."
        
        elif 'they is' in text_lower:
            return "❌ Remember: use 'they are' or 'they're', not 'they is'."
        
        elif any(word in text_lower for word in ['good', 'great', 'excellent', 'wonderful']):
            return "✅ Great vocabulary! You're using positive words correctly."
        
        elif len(text.split()) >= 3:
            return "✅ Good sentence structure! You're forming complete sentences."
        
        else:
            return "✅ Your message looks good! Keep practicing and you'll improve even more." 