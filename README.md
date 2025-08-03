# English Learning Bot

Telegram бот для изучения английского языка с AI-преподавателем.

## 🚀 Деплой на Railway

### 1. Подготовка
1. Создайте аккаунт на [Railway](https://railway.app/)
2. Установите [Git](https://git-scm.com/)

### 2. Загрузка на GitHub
```bash
# Инициализируйте Git репозиторий
git init
git add .
git commit -m "Initial commit"

# Создайте репозиторий на GitHub и загрузите код
git remote add origin https://github.com/YOUR_USERNAME/english-learning-bot.git
git push -u origin main
```

### 3. Деплой на Railway
1. Зайдите на [Railway Dashboard](https://railway.app/dashboard)
2. Нажмите "New Project"
3. Выберите "Deploy from GitHub repo"
4. Выберите ваш репозиторий
5. Railway автоматически определит Python проект

### 4. Настройка переменных окружения
В Railway Dashboard:
1. Перейдите в ваш проект
2. Нажмите на вкладку "Variables"
3. Добавьте переменные:
   - `BOT_TOKEN` = ваш Telegram Bot Token
   - `OPENAI_API_KEY` = ваш OpenAI API Key

### 5. Запуск
Railway автоматически запустит бота. Проверьте логи в разделе "Deployments".

## 📁 Структура проекта
```
english_learning_bot/
├── bot.py              # Основной файл бота
├── ai_handler.py       # Обработка AI запросов
├── database.py         # Работа с базой данных
├── keyboards.py        # Клавиатуры
├── config.py           # Конфигурация
├── requirements.txt    # Зависимости
├── Procfile           # Для Railway
└── README.md          # Этот файл
```

## 🔧 Локальная разработка
```bash
# Установка зависимостей
pip install -r requirements.txt

# Создание .env файла
cp env_example.txt .env
# Отредактируйте .env своими данными

# Запуск
python bot.py
```

## 💡 Возможности
- 🗣️ Свободное общение на английском
- 🎤 Голосовые сообщения
- 📚 Изучение 10 слов
- 📊 Отслеживание прогресса
- 💎 Система подписки
- 🌐 Автоматический перевод 