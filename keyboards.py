from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from config import LESSON_TOPICS, DIFFICULTY_LEVELS, TRAINING_TYPES, VOICE_OPTIONS

class Keyboards:
    @staticmethod
    def get_main_menu():
        """Главное меню"""
        keyboard = [
            [InlineKeyboardButton("🗣️ Свободное общение", callback_data="conversation")],
            [InlineKeyboardButton("📚 Изучить 10 слов", callback_data="learn_words")],
            [InlineKeyboardButton("📊 Прогресс", callback_data="progress")],
            [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")],
            [InlineKeyboardButton("💎 Подписка", callback_data="subscription")],
            [InlineKeyboardButton("💡 Предложить улучшения", callback_data="feedback")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_conversation_menu():
        """Меню свободного общения"""
        keyboard = [
            [InlineKeyboardButton("💬 Текстовый режим", callback_data="text_conversation")],
            [InlineKeyboardButton("🎤 Голосовой режим", callback_data="voice_conversation")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_settings_menu():
        """Меню настроек"""
        keyboard = [
            [InlineKeyboardButton("🎤 Голос собеседника", callback_data="voice_settings")],
            [InlineKeyboardButton("📊 Уровень языка", callback_data="level_settings")],
            [InlineKeyboardButton("🌐 Настройки перевода", callback_data="translation_settings")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_voice_settings():
        """Настройки голоса"""
        keyboard = []
        for voice_name, voice_code in VOICE_OPTIONS.items():
            display_name = {
                'male': '👨 Мужской (US)',
                'female': '👩 Женский (UK)',
                'australian': '🇦🇺 Австралийский',
                'indian': '🇮🇳 Индийский'
            }.get(voice_name, voice_name.title())
            keyboard.append([InlineKeyboardButton(display_name, callback_data=f"voice_{voice_name}")])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="settings")])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_level_settings():
        """Настройки уровня"""
        keyboard = []
        for level in DIFFICULTY_LEVELS:
            keyboard.append([InlineKeyboardButton(level, callback_data=f"set_level_{level}")])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="settings")])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_translation_settings():
        """Настройки перевода"""
        keyboard = [
            [InlineKeyboardButton("✅ Включить перевод", callback_data="translation_on")],
            [InlineKeyboardButton("❌ Отключить перевод", callback_data="translation_off")],
            [InlineKeyboardButton("🔙 Назад", callback_data="settings")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_translation_toggle_keyboard(show_translation: bool):
        """Клавиатура для переключения перевода в ответе"""
        if show_translation:
            keyboard = [
                [InlineKeyboardButton("❌ Отключить перевод", callback_data="toggle_translation_off")],
                [InlineKeyboardButton("🔄 Продолжить", callback_data="continue")],
                [InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")]
            ]
        else:
            keyboard = [
                [InlineKeyboardButton("✅ Включить перевод", callback_data="toggle_translation_on")],
                [InlineKeyboardButton("🔄 Продолжить", callback_data="continue")],
                [InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")]
            ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_continue_keyboard():
        """Клавиатура для продолжения"""
        keyboard = [
            [InlineKeyboardButton("🔄 Продолжить", callback_data="continue")],
            [InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_learn_words_keyboard():
        """Клавиатура для изучения слов"""
        keyboard = [
            [InlineKeyboardButton("🆕 Новые слова", callback_data="new_words")],
            [InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_back_keyboard():
        """Простая клавиатура с кнопкой назад"""
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back")]]
        return InlineKeyboardMarkup(keyboard)
    
    def get_subscription_keyboard(self):
        """Клавиатура подписки с красивым дизайном"""
        keyboard = [
            [InlineKeyboardButton("💎 Подписка на месяц", callback_data="subscription_monthly")],
            [InlineKeyboardButton("💎 Подписка на год (30% скидка!)", callback_data="subscription_yearly")],
            [InlineKeyboardButton("📊 Моя подписка", callback_data="my_subscription")],
            [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_payment_method_keyboard(self, duration: str):
        """Клавиатура выбора способа оплаты"""
        if duration == "monthly":
            title = "💎 Подписка на месяц"
            price_stars = "500 XTR"
            callback_stars = "pay_monthly_stars"
        else:  # yearly
            title = "💎 Подписка на год (30% скидка!)"
            price_stars = "3500 XTR"
            callback_stars = "pay_yearly_stars"
        
        keyboard = [
            [InlineKeyboardButton(f"💎 {title}", callback_data="payment_title")],
            [InlineKeyboardButton(f"⭐ Оплатить Stars ({price_stars})", callback_data=callback_stars)],
            [InlineKeyboardButton("🔙 Назад", callback_data="subscription")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    def get_payment_keyboard(self, payment_type: str, amount: str):
        """Клавиатура для оплаты"""
        if payment_type == "ton":
            icon = "⚡"
            currency = "TON"
        else:  # stars
            icon = "⭐"
            currency = "XTR"
        
        keyboard = [
            [InlineKeyboardButton(f"{icon} Заплатить {currency} {amount}", callback_data=f"confirm_payment_{payment_type}_{amount}")],
            [InlineKeyboardButton("🔙 Назад", callback_data="subscription")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_reply_keyboard():
        """Обычная клавиатура для текстового ввода"""
        keyboard = [
            [KeyboardButton("🔙 Главное меню")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False) 