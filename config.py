import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
BOT_TOKEN = os.getenv('BOT_TOKEN')

# OpenAI API Key
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Database
DATABASE_PATH = 'english_bot.db'

# Voice settings
VOICE_OPTIONS = {
    'male': 'en-us',
    'female': 'en-gb',
    'australian': 'en-au',
    'indian': 'en-in'
}

# Lesson topics
LESSON_TOPICS = [
    'Greetings and Introductions',
    'Daily Routine',
    'Food and Restaurants',
    'Travel and Transportation',
    'Shopping',
    'Work and Business',
    'Hobbies and Interests',
    'Weather and Seasons',
    'Family and Relationships',
    'Health and Fitness'
]

# Difficulty levels
DIFFICULTY_LEVELS = ['Beginner', 'Intermediate', 'Advanced']

# Training types
TRAINING_TYPES = {
    'conversation': 'Free Conversation',
    'vocabulary': 'Vocabulary Practice',
    'grammar': 'Grammar Exercises',
    'pronunciation': 'Pronunciation Practice',
    'listening': 'Listening Comprehension'
} 