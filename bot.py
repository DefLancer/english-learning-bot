import asyncio
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes, PreCheckoutQueryHandler
from telegram.constants import ParseMode
import os
import tempfile
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config import BOT_TOKEN
from database import Database
from ai_handler import AIHandler
from keyboards import Keyboards
from telegram import BotCommand
from telegram_stars import TelegramStarsAPI

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class EnglishLearningBot:
    def __init__(self):
        from config import BOT_TOKEN
        self.token = BOT_TOKEN
        self.db = Database()
        self.ai = AIHandler()
        self.keyboards = Keyboards()
        self.stars_api = TelegramStarsAPI(BOT_TOKEN)
        
        # Словарь для хранения состояния пользователей
        self.user_states = {}
        self.conversation_contexts = {}
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        user = update.effective_user
        
        # Регистрируем пользователя
        await self.db.add_user(
            user.id, 
            user.username, 
            user.first_name, 
            user.last_name
        )
        
        # Устанавливаем меню команд
        await self.set_bot_commands(context)
        
        welcome_text = f"""
👋 **Привет, {user.first_name}!**

🎯 Я - твой персональный учитель английского языка!

**Что я умею:**
🗣️ **Свободное общение** - общайся со мной на любые темы
📚 **Изучение слов** - изучай новые английские слова
🎤 **Голосовые сообщения** - говори со мной голосом
⚙️ **Настройки** - выбери голос и уровень языка

Выбери режим работы:
        """
        
        await update.message.reply_text(
            welcome_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_main_menu()
        )
    
    async def set_bot_commands(self, context: ContextTypes.DEFAULT_TYPE):
        """Установка меню команд бота"""
        commands = [
            BotCommand("start", "🚀 Запустить бота"),
            BotCommand("menu", "📋 Главное меню"),
            BotCommand("conversation", "🗣️ Свободное общение"),
            BotCommand("learn_words", "📚 Изучить 10 слов"),
            BotCommand("progress", "📊 Мой прогресс"),
            BotCommand("settings", "⚙️ Настройки"),
            BotCommand("feedback", "💡 Предложить улучшения"),
            BotCommand("help", "❓ Помощь"),
            BotCommand("support", "📞 Поддержка")
        ]
        
        try:
            print("🔄 Устанавливаю меню команд...")
            await context.bot.set_my_commands(commands)
            print("✅ Меню команд установлено успешно")
            
            # Проверяем, что команды установлены
            current_commands = await context.bot.get_my_commands()
            print(f"📋 Установленные команды: {len(current_commands)}")
            for cmd in current_commands:
                print(f"  - /{cmd.command}: {cmd.description}")
                
        except Exception as e:
            print(f"❌ Ошибка установки меню команд: {e}")
            print(f"Тип ошибки: {type(e)}")
            import traceback
            traceback.print_exc()
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """
📚 **Как пользоваться ботом:**

🗣️ **Свободное общение**
- Выбери текстовый режим
- Общайся с ботом на любые темы
- Получай исправления ошибок и советы

📚 **Изучение слов**
- Изучай новые английские слова
- Получай переводы и примеры

🎤 **Голосовые сообщения**
- Отправляй голосовые сообщения
- Получай текстовые ответы

⚙️ **Настройки**
- Выбери голос собеседника
- Установи свой уровень языка
- Настрой перевод сообщений

📊 **Прогресс**
- Отслеживай свой прогресс
- Смотри статистику обучения

💡 **Обратная связь**
- Предлагай улучшения
- Сообщай о проблемах

**Команды:**
/start - Запустить бота
/menu - Главное меню
/conversation - Свободное общение
/learn_words - Изучить 10 слов
/progress - Мой прогресс
/settings - Настройки
/feedback - Предложить улучшения
/help - Эта справка
        """
        
        await update.message.reply_text(
            help_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_main_menu()
        )
    
    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /menu"""
        await update.message.reply_text(
            "📋 **Главное меню**\n\nВыбери режим работы:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_main_menu()
        )
    
    async def conversation_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /conversation"""
        user_id = update.effective_user.id
        self.user_states[user_id] = {'mode': 'text_conversation'}
        
        await update.message.reply_text(
            "🗣️ **Свободное общение**\n\n"
            "Текстовый режим активирован! Просто напиши мне что-нибудь на английском, "
            "и я отвечу тебе, исправлю ошибки и дам полезные советы.\n\n"
            "💡 **Совет:** Попробуй рассказать о своем дне, планах или задать вопрос!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def learn_words_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /learn_words"""
        user_id = update.effective_user.id
        user_info = await self.db.get_user(user_id)
        user_level = user_info[5] if user_info else 'Beginner'
        
        # Устанавливаем состояние изучения слов
        self.user_states[user_id] = {'mode': 'learn_words'}
        
        # Генерируем 10 слов
        try:
            words_list = await asyncio.wait_for(
                self.ai.generate_10_words(user_level),
                timeout=15.0
            )
        except (asyncio.TimeoutError, Exception) as e:
            words_list = f"📚 **10 слов для изучения (уровень {user_level})**\n\nОшибка генерации слов: {str(e)}\n\nПопробуйте еще раз!"
        
        await update.message.reply_text(
            f"📚 **10 слов для изучения (уровень {user_level})**\n\n{words_list}\n\n"
            "Изучите эти слова и попробуйте использовать их в разговоре!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_continue_keyboard()
        )
        
        # Обновляем прогресс - добавляем 10 новых слов
        await self.db.update_progress(user_id, 'text', words_learned=10)
    
    async def progress_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /progress"""
        user_id = update.effective_user.id
        progress_data = await self.db.get_user_progress(user_id)
        
        if not progress_data or not progress_data['stats'] or progress_data['stats'][0] is None:
            progress_text = """
📊 **Твой прогресс**

🎯 **Начни свой путь изучения английского!**

Пока у тебя нет данных о прогрессе. 
Начни общаться с ботом, и здесь появится твоя статистика!

💡 **Что отслеживается:**
• Количество дней занятий
• Общее количество сообщений
• Изученные слова
• Время обучения
• Активность по дням
            """
        else:
            stats = progress_data['stats']
            recent_activity = progress_data['recent_activity']
            learned_words_count = progress_data['learned_words_count']
            
            total_days = stats[0] or 0
            total_messages = stats[1] or 0
            total_words = stats[2] or 0
            total_voice = stats[3] or 0
            total_text = stats[4] or 0
            total_time = stats[5] or 0
            
            # Форматируем время
            hours = total_time // 60
            minutes = total_time % 60
            time_str = f"{hours}ч {minutes}м" if hours > 0 else f"{minutes}м"
            
            progress_text = f"""
📊 **Твой прогресс**

🎯 **Общая статистика:**
• 📅 Дней занятий: **{total_days}**
• 💬 Всего сообщений: **{total_messages}**
• 📚 Изучено слов: **{learned_words_count}**
• ⏱️ Время обучения: **{time_str}**

📈 **Активность:**
• 🗣️ Голосовых сообщений: **{total_voice}**
• 📝 Текстовых сообщений: **{total_text}**
• 🆕 Новых слов сегодня: **{total_words}**

📅 **Последние 7 дней:**
"""
            
            if recent_activity:
                for date, messages, words, voice, text in recent_activity:
                    # Форматируем дату
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(date, '%Y-%m-%d')
                        date_str = dt.strftime('%d.%m')
                    except:
                        date_str = date
                    
                    progress_text += f"• {date_str}: {messages} сообщений, {words} слов\n"
            else:
                progress_text += "• Пока нет данных об активности\n"
            
            progress_text += f"""
🎉 **Молодец! Продолжай в том же духе!**
            """
        
        await update.message.reply_text(
            progress_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_back_keyboard()
        )
    
    async def settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /settings"""
        await update.message.reply_text(
            "⚙️ **Настройки**\n\nВыбери, что хочешь настроить:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_settings_menu()
        )
    
    async def feedback_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /feedback"""
        user_id = update.effective_user.id
        
        # Устанавливаем состояние обратной связи
        self.user_states[user_id] = {'mode': 'feedback'}
        
        await update.message.reply_text(
            "💡 **Предложить улучшения**\n\n"
            "Расскажите нам, что можно улучшить в боте:\n\n"
            "• Новые функции\n"
            "• Улучшения интерфейса\n"
            "• Проблемы в работе\n"
            "• Пожелания по обучению\n"
            "• Любые другие идеи\n\n"
            "Просто напишите ваше предложение, и мы его рассмотрим!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def support_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /support"""
        user = update.effective_user
        
        # Регистрируем пользователя
        await self.db.add_user(
            user.id, 
            user.username, 
            user.first_name, 
            user.last_name
        )
        
        support_text = """
📞 **Поддержка English Learning Bot**

Если у вас возникли вопросы или проблемы:

**💬 Обратная связь:**
• Нажмите /feedback для отправки предложений
• Опишите проблему подробно

**🔧 Частые проблемы:**
• **Бот не отвечает** - проверьте интернет-соединение
• **Голосовые не работают** - убедитесь, что микрофон включен
• **Проблемы с оплатой** - проверьте баланс Telegram Stars

**📧 Связаться с администратором:**
• @admin_username (замените на ваш username)

**⏰ Время ответа:** 24-48 часов

**💡 Полезные команды:**
• /help - справка по функциям
• /menu - главное меню
• /settings - настройки
        """
        
        await update.message.reply_text(
            support_text,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def show_subscription_menu(self, query):
        """Показать меню подписки"""
        user_id = query.from_user.id
        subscription = await self.db.get_user_subscription_status(user_id)
        
        print(f"🔍 DEBUG show_subscription_menu: User {user_id}, subscription: {subscription}")
        
        if subscription['status'] == 'active':
            # Пользователь уже имеет подписку
            try:
                exp_dt = datetime.fromisoformat(subscription['expires'].replace('Z', '+00:00'))
                exp_str = exp_dt.strftime('%d.%m.%Y')
                days_left = (exp_dt - datetime.now()).days
            except:
                exp_str = subscription['expires']
                days_left = "неизвестно"
            
            await query.edit_message_text(
                f"💎 **Ваша подписка активна!**\n\n"
                f"📅 Истекает: {exp_str}\n"
                f"⏰ Осталось дней: {days_left}\n\n"
                f"✅ Вы можете пользоваться всеми функциями бота без ограничений!",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )
        else:
            # Пользователь не имеет подписки
            messages_left = 3 - subscription['messages_count']
            
            text = f"""
💎 **Подписка на English Learning Bot**

📊 **Ваш статус:**
• Использовано сообщений: {subscription['messages_count']}/3
• Осталось бесплатных: {messages_left}

🚀 **Преимущества подписки:**
• Неограниченное общение
• Голосовые сообщения
• Изучение слов
• Отслеживание прогресса
• Приоритетная поддержка

💰 **Выберите тариф:**
            """
            
            await query.edit_message_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )
    
    async def show_my_subscription(self, query):
        """Показать информацию о подписке пользователя"""
        user_id = query.from_user.id
        subscription = await self.db.get_user_subscription_status(user_id)
        
        if subscription['status'] == 'active':
            try:
                from datetime import datetime
                exp_dt = datetime.fromisoformat(subscription['expires'].replace('Z', '+00:00'))
                exp_str = exp_dt.strftime('%d.%m.%Y %H:%M')
                days_left = (exp_dt - datetime.now()).days
            except:
                exp_str = subscription['expires']
                days_left = "неизвестно"
            
            await query.edit_message_text(
                f"💎 **Моя подписка**\n\n"
                f"✅ **Статус:** Активна\n"
                f"📅 **Истекает:** {exp_str}\n"
                f"⏰ **Осталось дней:** {days_left}\n"
                f"💬 **Всего сообщений:** {subscription['messages_count']}\n\n"
                f"🎉 Пользуйтесь всеми функциями без ограничений!",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )
        else:
            messages_left = 3 - subscription['messages_count']
            
            await query.edit_message_text(
                f"💎 **Моя подписка**\n\n"
                f"❌ **Статус:** Нет активной подписки\n"
                f"💬 **Использовано сообщений:** {subscription['messages_count']}/3\n"
                f"🎁 **Осталось бесплатных:** {messages_left}\n\n"
                f"💳 Для продолжения работы оформите подписку:",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )

    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик callback запросов"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        print(f"🔍 DEBUG: Received callback data: '{data}' from user {user_id}")
        
        if data == "main_menu":
            await self.show_main_menu(query)
        elif data == "conversation":
            await self.show_conversation_menu(query)
        elif data == "text_conversation":
            await self.start_text_conversation(query)
        elif data == "voice_conversation":
            await self.start_voice_conversation(query)
        elif data == "learn_words":
            await self.start_learn_words(query)
        elif data == "settings":
            await self.show_settings_menu(query)
        elif data == "progress":
            await self.show_progress(query)
        elif data == "help":
            await self.show_help(query)
        elif data == "feedback":
            await self.start_feedback(query)
        elif data == "subscription":
            await self.show_subscription_menu(query)
        elif data == "subscription_monthly":
            print(f"🔍 DEBUG: User {query.from_user.id} clicked subscription_monthly")
            await self.show_payment_methods(query, "monthly")
        elif data == "subscription_yearly":
            print(f"🔍 DEBUG: User {query.from_user.id} clicked subscription_yearly")
            await self.show_payment_methods(query, "yearly")
        elif data == "pay_monthly_stars":
            await self.create_payment_invoice(query, "stars", "monthly")
        elif data == "pay_yearly_stars":
            await self.create_payment_invoice(query, "stars", "yearly")
        elif data == "payment_title":
            # Игнорируем заголовки - они не кликабельны
            await query.answer("Выберите способ оплаты ниже")
        elif data == "my_subscription":
            await self.show_my_subscription(query)
        elif data == "new_words":
            await self.start_learn_words(query)
        elif data.startswith("voice_"):
            voice_type = data.replace("voice_", "")
            await self.set_voice_preference(query, voice_type)
        elif data.startswith("set_level_"):
            level = data.replace("set_level_", "")
            await self.set_user_level(query, level)
        elif data == "translation_settings":
            await self.show_translation_settings(query)
        elif data == "voice_settings":
            await self.show_voice_settings(query)
        elif data == "level_settings":
            await self.show_level_settings(query)
        elif data == "translation_on":
            await self.set_translation_setting(query, True)
        elif data == "translation_off":
            await self.set_translation_setting(query, False)
        elif data == "toggle_translation_on":
            await self.set_translation_setting(query, True)
        elif data == "toggle_translation_off":
            await self.set_translation_setting(query, False)
        elif data == "continue":
            await self.continue_conversation(query)
        elif data == "back":
            await self.go_back(query)
        else:
            await query.edit_message_text("Неизвестная команда")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Проверяем состояние пользователя
        user_state = self.user_states.get(user_id, {})
        
        if message_text == "🔙 Главное меню":
            self.user_states[user_id] = {}
            self.conversation_contexts[user_id] = ""
            await update.message.reply_text(
                "Главное меню:",
                reply_markup=self.keyboards.get_main_menu()
            )
            return
        
        if user_state.get('mode') == 'text_conversation':
            await self.handle_conversation_message(update, message_text)
        elif user_state.get('mode') == 'voice_conversation':
            await update.message.reply_text(
                "🎤 Отправь голосовое сообщение для общения!",
                reply_markup=self.keyboards.get_continue_keyboard()
            )
        elif user_state.get('mode') == 'feedback':
            await self.handle_feedback_message(update, message_text)
        else:
            await update.message.reply_text(
                "Выбери режим работы в главном меню:",
                reply_markup=self.keyboards.get_main_menu()
            )
    
    async def handle_conversation_message(self, update: Update, message_text: str):
        """Обработка сообщений в режиме беседы"""
        user_id = update.effective_user.id

        # Проверяем подписку
        can_send = await self.db.can_user_send_message(user_id)
        if not can_send:
            subscription = await self.db.get_user_subscription_status(user_id)
            messages_left = 3 - subscription['messages_count']
            
            await update.message.reply_text(
                f"💎 **Требуется подписка!**\n\n"
                f"Вы использовали {subscription['messages_count']} из 3 бесплатных сообщений.\n"
                f"Осталось бесплатных сообщений: {messages_left}\n\n"
                f"**Подписка включает:**\n"
                f"• Неограниченное общение\n"
                f"• Голосовые сообщения\n"
                f"• Изучение слов\n"
                f"• Отслеживание прогресса\n\n"
                f"⭐ **250 звезд** в месяц",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )
            return

        # Увеличиваем счетчик сообщений
        await self.db.increment_messages_count(user_id)

        # Получаем информацию о пользователе
        user_info = await self.db.get_user(user_id)
        user_level = user_info[5] if user_info else 'Beginner'
        show_translation = await self.db.get_translation_setting(user_id)

        # Получаем контекст беседы
        context = self.conversation_contexts.get(user_id, "")
        
        # Генерируем ответ и проверяем грамматику параллельно
        import asyncio

        # Создаем задачи для параллельного выполнения
        response_task = asyncio.create_task(
            self.ai.generate_conversation_response(message_text, user_level, context=context)
        )
        grammar_task = asyncio.create_task(
            self.ai.check_grammar(message_text, user_level)
        )

        # Ждем выполнения обеих задач с таймаутом
        try:
            response, grammar_check = await asyncio.wait_for(
                asyncio.gather(response_task, grammar_task, return_exceptions=True),
                timeout=20.0  # Увеличиваем таймаут до 20 секунд
            )

            # Проверяем, были ли ошибки
            if isinstance(response, Exception):
                response = f"🤖 I'm having trouble responding right now. Please try again in a moment. (Error: {str(response)})"
            if isinstance(grammar_check, Exception):
                grammar_check = f"📝 Grammar check unavailable at the moment. (Error: {str(grammar_check)})"

        except asyncio.TimeoutError:
            # Если превышен таймаут, сообщаем об этом
            response = "🤖 I'm taking longer than usual to respond. Please wait a moment and try again."
            grammar_check = "📝 Grammar check is taking longer than expected."
        
        # Обновляем контекст
        self.conversation_contexts[user_id] = f"{context}\nUser: {message_text}\nBot: {response}"
        
        # Всегда переводим ответ на русский
        russian_translation = ""
        if response and not response.startswith("🤖 I'm having trouble"):
            try:
                russian_translation = await asyncio.wait_for(
                    self.ai.translate_to_russian(response),
                    timeout=8.0
                )
            except (asyncio.TimeoutError, Exception) as e:
                russian_translation = f"Ошибка перевода: {str(e)}"
        
        # Формируем ответ
        response_text = f"🤖 {response}\n\n📝 {grammar_check}"
        
        if russian_translation:
            response_text += f"\n\n🇷🇺 {russian_translation}"
        
        # Отправляем ответ
        await self.send_long_message(
            update,
            response_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_translation_toggle_keyboard(show_translation)
        )
        
        # Обновляем прогресс
        await self.db.update_progress(user_id, 'text', words_learned=1)
    
    async def handle_feedback_message(self, update: Update, message_text: str):
        """Обработка сообщений обратной связи"""
        user_id = update.effective_user.id
        user = update.effective_user
        
        # Сохраняем обратную связь в базу данных
        await self.save_feedback(user_id, user.username, user.first_name, message_text)
        
        # Отправляем подтверждение
        await update.message.reply_text(
            f"💡 **Спасибо за обратную связь!**\n\n"
            f"Ваше предложение:\n"
            f"\"{message_text}\"\n\n"
            f"Мы обязательно рассмотрим ваше предложение и постараемся улучшить бота! 🙏\n\n"
            f"Если у вас есть еще идеи, можете написать еще раз.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def handle_voice_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка голосовых сообщений"""
        user_id = update.effective_user.id
        user_state = self.user_states.get(user_id, {})
        
        if user_state.get('mode') != 'voice_conversation':
            await update.message.reply_text(
                "🎤 Сначала активируй голосовой режим в главном меню!",
                reply_markup=self.keyboards.get_main_menu()
            )
            return
        
        voice_message = update.message.voice
        
        # Отправляем сообщение о том, что обрабатываем голос
        processing_msg = await update.message.reply_text(
            "🎤 Обрабатываю голосовое сообщение...",
            reply_markup=self.keyboards.get_continue_keyboard()
        )
        
        try:
            # Получаем файл голосового сообщения
            voice_file = await context.bot.get_file(voice_message.file_id)
            
            # Создаем временную папку для файлов
            temp_dir = tempfile.mkdtemp()
            voice_path = os.path.join(temp_dir, f"voice_{user_id}.ogg")
            
            # Проверяем, что временная папка создалась
            if not os.path.exists(temp_dir):
                raise Exception(f"Failed to create temporary directory: {temp_dir}")
            
            print(f"Temporary directory created: {temp_dir}")
            
            # Скачиваем голосовое сообщение
            try:
                await voice_file.download_to_drive(voice_path)
            except Exception as e:
                print(f"Standard download failed: {e}")
                # Альтернативный способ скачивания
                try:
                    import aiofiles
                    file_content = await voice_file.download_as_bytearray()
                    async with aiofiles.open(voice_path, 'wb') as f:
                        await f.write(file_content)
                    print("Alternative download successful")
                except Exception as e2:
                    raise Exception(f"Both download methods failed: {e}, {e2}")
            
            # Проверяем, что файл скачался
            if not os.path.exists(voice_path):
                raise Exception(f"Failed to download voice file to: {voice_path}")
            
            print(f"Voice file downloaded successfully: {voice_path}")
            print(f"File size: {os.path.getsize(voice_path)} bytes")
            
            # Принудительно закрываем все файловые дескрипторы
            import gc
            gc.collect()
            
            # Небольшая пауза для освобождения файла
            await asyncio.sleep(0.1)
            
            # Распознаем речь через OpenAI Whisper
            try:
                # Сначала пробуем простое распознавание без конвертации
                transcribed_text = await asyncio.wait_for(
                    self.transcribe_audio_simple(voice_path),
                    timeout=15.0
                )
                print("Simple transcription successful")
            except (asyncio.TimeoutError, Exception) as e:
                print(f"Simple transcription failed: {e}")
                # Если простое не сработало, пробуем с конвертацией
                try:
                    transcribed_text = await asyncio.wait_for(
                        self.transcribe_audio(voice_path),
                        timeout=15.0
                    )
                    print("Conversion transcription successful")
                except (asyncio.TimeoutError, Exception) as e2:
                    # Если и конвертация не сработала, сообщаем об ошибке
                    await processing_msg.edit_text(
                        f"❌ Ошибка распознавания речи:\nПростая версия: {str(e)}\nС конвертацией: {str(e2)}\n\n"
                        "Попробуй еще раз или переключись на текстовый режим.",
                        reply_markup=self.keyboards.get_continue_keyboard()
                    )
                    # Очищаем временные файлы
                    try:
                        if os.path.exists(voice_path):
                            os.remove(voice_path)
                        if os.path.exists(temp_dir):
                            os.rmdir(temp_dir)
                    except Exception as cleanup_error:
                        print(f"Error cleaning up files after transcription error: {cleanup_error}")
                    return
            
            # Получаем информацию о пользователе
            user_info = await self.db.get_user(user_id)
            user_level = user_info[5] if user_info else 'Beginner'
            show_translation = await self.db.get_translation_setting(user_id)
            
            # Генерируем ответ с таймаутом
            try:
                response = await asyncio.wait_for(
                    self.ai.generate_conversation_response(transcribed_text, user_level, context=""),
                    timeout=15.0
                )
            except (asyncio.TimeoutError, Exception) as e:
                # Если GPT недоступен, сообщаем об ошибке
                response = f"🤖 I'm having trouble responding right now. Please try again in a moment. (Error: {str(e)})"
            
            # Переводим ответ на русский, если включен перевод
            russian_translation = ""
            if show_translation and response and not response.startswith("🤖 I'm having trouble"):
                try:
                    russian_translation = await asyncio.wait_for(
                        self.ai.translate_to_russian(response),
                        timeout=8.0
                    )
                except (asyncio.TimeoutError, Exception) as e:
                    russian_translation = f"Ошибка перевода: {str(e)}"
            
            # Создаем голосовой ответ
            voice_response = await self.create_voice_response(response, user_id)
            
            # Формируем текстовый ответ
            response_text = f"🎤 **Распознанный текст:** {transcribed_text}\n\n🤖 **Ответ:** {response}"
            
            if show_translation and russian_translation:
                response_text += f"\n\n🇷🇺 **Перевод:** {russian_translation}"
            
            # Отправляем текстовый ответ
            await processing_msg.edit_text(
                response_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_translation_toggle_keyboard(show_translation)
            )
            
            # Если ответ слишком длинный, отправляем дополнительное сообщение
            if len(response_text) > 4000:
                remaining_text = response_text[4000:]
                await update.message.reply_text(
                    remaining_text,
                    parse_mode=ParseMode.MARKDOWN
                )
            
            # Отправляем голосовой ответ
            if voice_response:
                try:
                    with open(voice_response, 'rb') as voice_file:
                        await update.message.reply_voice(
                            voice=voice_file,
                            caption="🎤 Голосовой ответ бота"
                        )
                except Exception as e:
                    print(f"Error sending voice response: {e}")
                finally:
                    # Удаляем временный файл голосового ответа
                    try:
                        if os.path.exists(voice_response):
                            os.remove(voice_response)
                    except Exception as e:
                        print(f"Error removing voice response file: {e}")
            
            # Обновляем прогресс
            await self.db.update_progress(user_id, 'voice', words_learned=1)
            
            # Очищаем временные файлы
            try:
                if os.path.exists(voice_path):
                    os.remove(voice_path)
                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
            except Exception as e:
                print(f"Error cleaning up temporary files: {e}")
            
        except Exception as e:
            await processing_msg.edit_text(
                f"❌ Ошибка обработки голосового сообщения: {str(e)}\n\n"
                "Попробуй еще раз или переключись на текстовый режим.",
                reply_markup=self.keyboards.get_continue_keyboard()
            )
            # Очищаем временные файлы при любой ошибке
            try:
                if 'voice_path' in locals() and os.path.exists(voice_path):
                    os.remove(voice_path)
                if 'temp_dir' in locals() and os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
            except Exception as cleanup_error:
                print(f"Error cleaning up files after general error: {cleanup_error}")
    
    async def create_voice_response(self, text: str, user_id: int):
        """Создание голосового ответа"""
        try:
            from gtts import gTTS
            
            # Получаем предпочтения голоса пользователя
            user_info = await self.db.get_user(user_id)
            voice_preference = user_info[6] if user_info else 'male'
            
            # Выбираем голос
            voice_code = {
                'male': 'en-us',
                'female': 'en-gb',
                'australian': 'en-au',
                'indian': 'en-in'
            }.get(voice_preference, 'en-us')
            
            # Создаем временный файл
            temp_dir = tempfile.mkdtemp()
            voice_path = os.path.join(temp_dir, f"response_{user_id}.mp3")
            
            # Генерируем речь
            tts = gTTS(text=text, lang=voice_code, slow=False)
            tts.save(voice_path)
            
            return voice_path
            
        except Exception as e:
            print(f"Error creating voice response: {e}")
            return None
    
    async def transcribe_audio(self, audio_path: str):
        """Распознавание речи через OpenAI Whisper"""
        try:
            # Проверяем, что исходный файл существует
            if not os.path.exists(audio_path):
                raise Exception(f"Source audio file not found: {audio_path}")
            
            # Конвертируем OGG в MP3 для лучшей совместимости
            from pydub import AudioSegment
            
            # Загружаем аудио
            audio = AudioSegment.from_ogg(audio_path)
            
            # Создаем временный MP3 файл
            temp_mp3 = audio_path.replace('.ogg', '.mp3')
            audio.export(temp_mp3, format="mp3")
            
            # Проверяем, что MP3 файл создался
            if not os.path.exists(temp_mp3):
                raise Exception("Failed to create MP3 file")
            
            # Открываем файл для отправки в Whisper
            with open(temp_mp3, "rb") as audio_file:
                transcript = self.ai.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en"
                )
            
            # Удаляем временный MP3 файл
            try:
                if os.path.exists(temp_mp3):
                    os.remove(temp_mp3)
            except Exception as e:
                print(f"Warning: Could not remove temp MP3 file: {e}")
            
            # Проверяем, что получили реальный текст
            if transcript.text and transcript.text.strip():
                return transcript.text.strip()
            else:
                raise Exception("Whisper returned empty or invalid text")
            
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            raise Exception(f"Speech recognition failed: {str(e)}")
    
    async def transcribe_audio_simple(self, audio_path: str):
        """Простое распознавание речи через OpenAI Whisper без конвертации"""
        try:
            # Проверяем, что исходный файл существует
            if not os.path.exists(audio_path):
                raise Exception(f"Source audio file not found: {audio_path}")
            
            print(f"Attempting to transcribe: {audio_path}")
            print(f"File exists and size: {os.path.getsize(audio_path)} bytes")
            
            # Проверяем, что файл не пустой
            if os.path.getsize(audio_path) == 0:
                raise Exception("Audio file is empty")
            
            # Открываем файл для отправки в Whisper напрямую
            with open(audio_path, "rb") as audio_file:
                print("File opened successfully, sending to Whisper...")
                transcript = self.ai.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en"
                )
                print("Whisper response received")
            
            # Проверяем, что получили реальный текст
            if transcript.text and transcript.text.strip():
                print(f"Transcription successful: {transcript.text.strip()}")
                return transcript.text.strip()
            else:
                raise Exception("Whisper returned empty or invalid text")
            
        except Exception as e:
            print(f"Error in simple transcription: {e}")
            raise Exception(f"Speech recognition failed: {str(e)}")
    
    async def show_main_menu(self, query):
        """Показать главное меню"""
        await query.edit_message_text(
            "🎓 English Learning Bot\n\nВыбери режим работы:",
            reply_markup=self.keyboards.get_main_menu()
        )
    
    async def show_conversation_menu(self, query):
        """Показать меню беседы"""
        await query.edit_message_text(
            "🗣️ Выбери режим общения:",
            reply_markup=self.keyboards.get_conversation_menu()
        )
    
    async def start_text_conversation(self, query):
        """Начать текстовую беседу"""
        user_id = query.from_user.id
        self.user_states[user_id] = {'mode': 'text_conversation'}
        self.conversation_contexts[user_id] = ""
        
        await query.edit_message_text(
            "💬 Текстовый режим активирован!\n\nНапиши что-нибудь на английском, и я отвечу тебе. "
            "Я буду исправлять твои ошибки и помогать улучшать язык.\n\n"
            "Для возврата в главное меню напиши '🔙 Главное меню'",
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def start_voice_conversation(self, query):
        """Начать голосовую беседу"""
        user_id = query.from_user.id
        self.user_states[user_id] = {'mode': 'voice_conversation'}
        
        await query.edit_message_text(
            "🎤 Голосовой режим активирован!\n\n"
            "Отправляй голосовые сообщения, и я отвечу тебе голосом!\n\n"
            "✅ Полная голосовая поддержка включена",
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def start_learn_words(self, query):
        """Начать изучение 10 слов"""
        user_id = query.from_user.id
        user_info = await self.db.get_user(user_id)
        user_level = user_info[5] if user_info else 'Beginner'
        
        # Устанавливаем состояние изучения слов
        self.user_states[user_id] = {'mode': 'learn_words'}
        
        # Генерируем 10 слов
        try:
            words_list = await asyncio.wait_for(
                self.ai.generate_10_words(user_level),
                timeout=15.0
            )
        except (asyncio.TimeoutError, Exception) as e:
            words_list = f"📚 **10 слов для изучения (уровень {user_level})**\n\nОшибка генерации слов: {str(e)}\n\nПопробуйте еще раз!"
        
        await query.edit_message_text(
            f"📚 **10 слов для изучения (уровень {user_level})**\n\n{words_list}\n\n"
            "Изучите эти слова и попробуйте использовать их в разговоре!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_learn_words_keyboard()
        )
        
        # Обновляем прогресс - добавляем 10 новых слов
        await self.db.update_progress(user_id, 'text', words_learned=10)
    
    async def start_feedback(self, query):
        """Начать процесс обратной связи"""
        user_id = query.from_user.id
        
        # Устанавливаем состояние обратной связи
        self.user_states[user_id] = {'mode': 'feedback'}
        
        await query.edit_message_text(
            "💡 **Предложить улучшения**\n\n"
            "Расскажите нам, что можно улучшить в боте:\n\n"
            "• Новые функции\n"
            "• Улучшения интерфейса\n"
            "• Проблемы в работе\n"
            "• Пожелания по обучению\n"
            "• Любые другие идеи\n\n"
            "Просто напишите ваше предложение, и мы его рассмотрим!",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_continue_keyboard()
        )
    
    async def show_settings_menu(self, query):
        """Показать меню настроек"""
        await query.edit_message_text(
            "⚙️ Настройки:",
            reply_markup=self.keyboards.get_settings_menu()
        )
    
    async def show_progress(self, query):
        """Показать прогресс пользователя"""
        user_id = query.from_user.id
        progress_data = await self.db.get_user_progress(user_id)
        
        if not progress_data or not progress_data['stats'] or progress_data['stats'][0] is None:
            progress_text = """
📊 **Твой прогресс**

🎯 **Начни свой путь изучения английского!**

Пока у тебя нет данных о прогрессе. 
Начни общаться с ботом, и здесь появится твоя статистика!

💡 **Что отслеживается:**
• Количество дней занятий
• Общее количество сообщений
• Изученные слова
• Время обучения
• Активность по дням
            """
        else:
            stats = progress_data['stats']
            recent_activity = progress_data['recent_activity']
            learned_words_count = progress_data['learned_words_count']
            
            total_days = stats[0] or 0
            total_messages = stats[1] or 0
            total_words = stats[2] or 0
            total_voice = stats[3] or 0
            total_text = stats[4] or 0
            total_time = stats[5] or 0
            
            # Форматируем время
            hours = total_time // 60
            minutes = total_time % 60
            time_str = f"{hours}ч {minutes}м" if hours > 0 else f"{minutes}м"
            
            progress_text = f"""
📊 **Твой прогресс**

🎯 **Общая статистика:**
• 📅 Дней занятий: **{total_days}**
• 💬 Всего сообщений: **{total_messages}**
• 📚 Изучено слов: **{learned_words_count}**
• ⏱️ Время обучения: **{time_str}**

📈 **Активность:**
• 🗣️ Голосовых сообщений: **{total_voice}**
• 📝 Текстовых сообщений: **{total_text}**
• 🆕 Новых слов сегодня: **{total_words}**

📅 **Последние 7 дней:**
"""
            
            if recent_activity:
                for date, messages, words, voice, text in recent_activity:
                    # Форматируем дату
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(date, '%Y-%m-%d')
                        date_str = dt.strftime('%d.%m')
                    except:
                        date_str = date
                    
                    progress_text += f"• {date_str}: {messages} сообщений, {words} слов\n"
            else:
                progress_text += "• Пока нет данных об активности\n"
            
            progress_text += f"""
🎉 **Молодец! Продолжай в том же духе!**
            """
        
        await query.edit_message_text(
            progress_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_back_keyboard()
        )
    
    async def show_help(self, query):
        """Показать справку"""
        help_text = """
📚 **Как пользоваться ботом:**

🗣️ **Свободное общение**
- Выбери текстовый или голосовой режим
- Общайся с ботом на любые темы
- Получай исправления ошибок и советы
- Первые 3 сообщения бесплатно!

📚 **Изучить 10 слов**
- Получи список из 10 новых слов
- Изучай их значение и использование
- Нажми "🆕 Новые слова" для следующей порции

📊 **Прогресс**
- Отслеживай свой прогресс в изучении
- Смотри статистику активности
- Мотивируйся результатами

⚙️ **Настройки**
- Выбери голос собеседника
- Установи свой уровень языка
- Настрой отображение переводов

💎 **Подписка**
- Получи неограниченный доступ
- Используй все функции без ограничений
- Оплата через Telegram Stars
        """
        
        await query.edit_message_text(
            help_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_back_keyboard()
        )
    
    async def set_voice_preference(self, query, voice_type):
        """Установить предпочтение голоса"""
        user_id = query.from_user.id
        await self.db.update_voice_preference(user_id, voice_type)
        
        voice_names = {
            'male': '👨 Мужской (US)',
            'female': '👩 Женский (UK)',
            'australian': '🇦🇺 Австралийский',
            'indian': '🇮🇳 Индийский'
        }
        
        await query.edit_message_text(
            f"✅ Голос изменен на: {voice_names.get(voice_type, voice_type)}",
            reply_markup=self.keyboards.get_settings_menu()
        )
    
    async def set_user_level(self, query, level):
        """Установка уровня пользователя"""
        user_id = query.from_user.id
        await self.db.update_user_level(user_id, level)
        
        await query.edit_message_text(
            f"✅ Уровень языка установлен: {level}",
            reply_markup=self.keyboards.get_settings_menu()
        )
    
    async def show_translation_settings(self, query):
        """Показать настройки перевода"""
        user_id = query.from_user.id
        current_setting = await self.db.get_translation_setting(user_id)
        
        status = "✅ Включен" if current_setting else "❌ Отключен"
        
        await query.edit_message_text(
            f"🌐 **Настройки перевода**\n\n"
            f"Текущий статус: {status}\n\n"
            f"Выберите действие:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_translation_settings()
        )
    
    async def show_voice_settings(self, query):
        """Показать настройки голоса"""
        user_id = query.from_user.id
        user_info = await self.db.get_user(user_id)
        current_voice = user_info[6] if user_info else 'male'
        
        voice_names = {
            'male': '👨 Мужской (US)',
            'female': '👩 Женский (UK)',
            'australian': '🇦🇺 Австралийский',
            'indian': '🇮🇳 Индийский'
        }
        
        current_voice_name = voice_names.get(current_voice, current_voice)
        
        await query.edit_message_text(
            f"🎤 **Настройки голоса**\n\n"
            f"Текущий голос: {current_voice_name}\n\n"
            f"Выберите новый голос:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_voice_settings()
        )
    
    async def show_level_settings(self, query):
        """Показать настройки уровня языка"""
        user_id = query.from_user.id
        user_info = await self.db.get_user(user_id)
        current_level = user_info[5] if user_info else 'Beginner'
        
        await query.edit_message_text(
            f"📊 **Уровень языка**\n\n"
            f"Текущий уровень: **{current_level}**\n\n"
            f"Выберите новый уровень:",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_level_settings()
        )
    
    async def set_translation_setting(self, query, show_translation):
        """Установка настройки перевода"""
        user_id = query.from_user.id
        await self.db.update_translation_setting(user_id, show_translation)
        
        status = "✅ включен" if show_translation else "❌ отключен"
        
        await query.edit_message_text(
            f"✅ Перевод {status}!\n\n"
            f"Теперь ответы бота будут {'с переводом на русский' if show_translation else 'только на английском'}.",
            reply_markup=self.keyboards.get_translation_settings()
        )
    
    async def continue_conversation(self, query):
        """Продолжить беседу"""
        await query.edit_message_text(
            "Продолжай писать! Я готов к общению.",
            reply_markup=self.keyboards.get_reply_keyboard()
        )
    
    async def go_back(self, query):
        """Вернуться назад"""
        await query.edit_message_text(
            "Главное меню:",
            reply_markup=self.keyboards.get_main_menu()
        )
    
    async def send_long_message(self, update, text: str, parse_mode=None, reply_markup=None):
        """Отправка длинных сообщений с разбивкой на части"""
        max_length = 4096  # Максимальная длина сообщения в Telegram
        
        if len(text) <= max_length:
            # Если сообщение короткое, отправляем как есть
            await update.message.reply_text(
                text,
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
        else:
            # Разбиваем длинное сообщение на части
            parts = []
            current_part = ""
            
            # Разбиваем по строкам, чтобы не разрывать предложения
            lines = text.split('\n')
            
            for line in lines:
                if len(current_part + line + '\n') <= max_length:
                    current_part += line + '\n'
                else:
                    if current_part:
                        parts.append(current_part.strip())
                    current_part = line + '\n'
            
            if current_part:
                parts.append(current_part.strip())
            
            # Отправляем первую часть с клавиатурой
            await update.message.reply_text(
                parts[0],
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
            
            # Отправляем остальные части без клавиатуры
            for part in parts[1:]:
                await update.message.reply_text(
                    part,
                    parse_mode=parse_mode
                )
    
    def run(self):
        """Запуск бота"""
        # Создаем приложение
        application = Application.builder().token(self.token).build()
        
        # Добавляем обработчики
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("menu", self.menu_command))
        application.add_handler(CommandHandler("conversation", self.conversation_command))
        application.add_handler(CommandHandler("learn_words", self.learn_words_command))
        application.add_handler(CommandHandler("progress", self.progress_command))
        application.add_handler(CommandHandler("settings", self.settings_command))
        application.add_handler(CommandHandler("feedback", self.feedback_command))
        application.add_handler(CommandHandler("support", self.support_command))
        
        # Обработчики сообщений и callback
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        application.add_handler(MessageHandler(filters.VOICE, self.handle_voice_message))
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Обработчик для платежей (если поддерживается)
        application.add_handler(CommandHandler("pay", self.handle_payment))
        application.add_handler(PreCheckoutQueryHandler(self.handle_pre_checkout_query))
        application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, self.handle_successful_payment))
        
        # Запускаем бота
        print("English Learning Bot запущен!")
        application.run_polling()
    
    async def handle_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка платежей через команду /pay"""
        user_id = update.effective_user.id
        args = context.args
        
        if args and args[0].startswith("pay_"):
            # Извлекаем информацию о платеже
            payment_info = args[0].split("_")
            if len(payment_info) >= 3:
                target_user_id = int(payment_info[1])
                amount = int(payment_info[2])
                
                if target_user_id == user_id and amount == 250:
                    # Активируем подписку
                    from datetime import datetime, timedelta
                    expires = (datetime.now() + timedelta(days=30)).isoformat()
                    await self.db.update_subscription_status(user_id, 'active', expires)
                    
                    await update.message.reply_text(
                        "🎉 **Оплата прошла успешно!**\n\n"
                        "✅ **Ваша подписка активирована!**\n\n"
                        "📅 **Действует до:** {}\n"
                        "💎 **Статус:** Активна\n\n"
                        "🚀 Теперь вы можете пользоваться всеми функциями бота без ограничений!".format(
                            datetime.fromisoformat(expires).strftime('%d.%m.%Y')
                        ),
                        parse_mode=ParseMode.MARKDOWN,
                        reply_markup=self.keyboards.get_main_menu()
                    )
                    return
        
        # Если что-то пошло не так
        await update.message.reply_text(
            "❌ **Ошибка обработки платежа**\n\n"
            "Пожалуйста, попробуйте еще раз или обратитесь к администратору.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_subscription_keyboard()
        )

    async def handle_pre_checkout_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Обработка pre_checkout_query - подтверждение платежа
        Согласно документации: https://core.telegram.org/bots/payments-stars
        """
        try:
            pre_checkout_query = update.pre_checkout_query
            user_id = pre_checkout_query.from_user.id
            
            print(f"🔍 Pre-checkout query from user {user_id}: {pre_checkout_query.invoice_payload}")
            
            # Проверяем, может ли пользователь совершить платеж
            if self.db.can_user_send_message(user_id):
                # Пользователь уже имеет активную подписку
                await self.stars_api.answer_pre_checkout_query(
                    pre_checkout_query.id,
                    ok=False,
                    error_message="У вас уже есть активная подписка!"
                )
                return
            
            # Подтверждаем платеж
            success = await self.stars_api.answer_pre_checkout_query(
                pre_checkout_query.id,
                ok=True
            )
            
            if success:
                print(f"✅ Pre-checkout query approved for user {user_id}")
            else:
                print(f"❌ Failed to answer pre-checkout query for user {user_id}")
            
        except Exception as e:
            print(f"Error handling pre_checkout_query: {e}")
            await self.stars_api.answer_pre_checkout_query(
                pre_checkout_query.id,
                ok=False,
                error_message="Произошла ошибка при обработке платежа. Попробуйте позже."
            )
    
    async def handle_successful_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Обработка successful_payment - успешный платеж
        Согласно документации: https://core.telegram.org/bots/payments-stars
        """
        try:
            successful_payment = update.message.successful_payment
            user_id = update.message.from_user.id
            
            # Сохраняем информацию о платеже
            payment_info = {
                'telegram_payment_charge_id': successful_payment.telegram_payment_charge_id,
                'provider_payment_charge_id': successful_payment.provider_payment_charge_id,
                'currency': successful_payment.currency,
                'total_amount': successful_payment.total_amount,
                'invoice_payload': successful_payment.invoice_payload
            }
            
            # Определяем длительность подписки из payload
            payload_parts = successful_payment.invoice_payload.split('_')
            if len(payload_parts) >= 3:
                duration = payload_parts[2]  # monthly или yearly
                if duration == "monthly":
                    days = 30
                else:  # yearly
                    days = 365
            else:
                days = 30  # по умолчанию месяц
            
            # Активируем подписку пользователя
            subscription_expires = datetime.now() + timedelta(days=days)
            self.db.update_subscription_status(
                user_id, 
                'active', 
                subscription_expires
            )
            
            # Отправляем красивое подтверждение
            await update.message.reply_text(
                f"🎉 **Оплата прошла успешно!**\n\n"
                f"✅ **Ваша подписка активирована!**\n"
                f"📅 **Действует до:** {subscription_expires.strftime('%d.%m.%Y %H:%M')}\n"
                f"⏰ **Срок:** {days} дней\n\n"
                f"🚀 **Теперь вам доступно:**\n"
                f"• Неограниченное общение\n"
                f"• Голосовые сообщения\n"
                f"• Изучение слов\n"
                f"• Отслеживание прогресса\n"
                f"• Приоритетная поддержка\n\n"
                f"💡 **Команды:** /menu - главное меню",
                parse_mode=ParseMode.MARKDOWN
            )
            
            print(f"Payment successful for user {user_id}: {payment_info}")
            
        except Exception as e:
            print(f"Error handling successful_payment: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при активации подписки. "
                "Обратитесь в поддержку: /support"
            )
    
    async def show_payment_methods(self, query, duration: str):
        """Показать способы оплаты"""
        if duration == "monthly":
            title = "💎 Подписка на месяц"
            description = "Доступ к боту на 1 месяц"
            price_stars = "500 XTR"
        else:  # yearly
            title = "💎 Подписка на год (30% скидка!)"
            description = "Доступ к боту на 12 месяцев"
            price_stars = "3500 XTR"
        
        text = f"""
{title}

{description}

**💳 Выберите способ оплаты:**

⭐ **Telegram Stars:** {price_stars}

💡 **Преимущества подписки:**
• Неограниченное общение
• Голосовые сообщения  
• Изучение слов
• Отслеживание прогресса
• Приоритетная поддержка
        """
        
        await query.edit_message_text(
            text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=self.keyboards.get_payment_method_keyboard(duration)
        )
    
    async def create_payment_invoice(self, query, payment_type: str, duration: str):
        """Создание инвойса для оплаты"""
        user_id = query.from_user.id
        
        try:
            print(f"🔍 DEBUG create_payment_invoice: User {user_id}, payment_type: {payment_type}, duration: {duration}")
            
            # Проверяем, не имеет ли пользователь уже активную подписку
            can_send = await self.db.can_user_send_message(user_id)
            subscription = await self.db.get_user_subscription_status(user_id)
            
            print(f"🔍 DEBUG: User {user_id}, can_send: {can_send}, subscription: {subscription}")
            
            if subscription['status'] == 'active':
                await query.edit_message_text(
                    "✅ **У вас уже есть активная подписка!**\n\n"
                    "Вы можете пользоваться всеми функциями бота без ограничений.",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=self.keyboards.get_main_menu()
                )
                return
            
            # Определяем параметры платежа
            if duration == "monthly":
                days = 30
                amount = 500  # 500 XTR (не в копейках для Stars)
                currency = "XTR"
                title = "Подписка на месяц (Stars)"
            else:  # yearly
                days = 365
                amount = 3500  # 3500 XTR (не в копейках для Stars)
                currency = "XTR"
                title = "Подписка на год (Stars)"
            
            description = f"Доступ к English Learning Bot на {days} дней"
            payload = f'subscription_{user_id}_{duration}_{payment_type}'
            
            # Создаем инвойс через Telegram Stars API
            invoice = await self.stars_api.create_payment_invoice(
                user_id=user_id,
                title=title,
                description=description,
                amount=amount,
                currency=currency,
                payload=payload
            )
            
            if invoice:
                # Показываем сообщение об успешном создании инвойса
                await query.edit_message_text(
                    f"💎 **Инвойс создан!**\n\n"
                    f"📋 **{title}**\n"
                    f"💰 **Стоимость:** {amount} {currency}\n"
                    f"📅 **Срок:** {days} дней\n\n"
                    f"💡 **Как оплатить:**\n"
                    f"1. Нажмите кнопку 'Pay' в инвойсе выше\n"
                    f"2. Подтвердите платеж\n"
                    f"3. Дождитесь активации подписки\n\n"
                    f"🔒 **Безопасно:** Платежи обрабатываются Telegram",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=self.keyboards.get_subscription_keyboard()
                )
            else:
                await query.edit_message_text(
                    "❌ **Ошибка создания инвойса**\n\n"
                    "Попробуйте позже или обратитесь к администратору.",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=self.keyboards.get_subscription_keyboard()
                )
                
        except Exception as e:
            print(f"Error creating payment invoice: {e}")
            await query.edit_message_text(
                "❌ **Ошибка обработки платежа**\n\n"
                "Попробуйте позже или обратитесь к администратору.",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.keyboards.get_subscription_keyboard()
            )

if __name__ == '__main__':
    bot = EnglishLearningBot()
    bot.run() 