#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Модуль для интеграции с Telegram Stars API
Для автоматической обработки платежей звездами
"""

import asyncio
import requests
from typing import Optional, Dict, List
import json

class TelegramStarsAPI:
    def __init__(self, bot_token: str, test_mode: bool = False):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}/"
        self.test_mode = test_mode
        self.test_payments = {}
    
    async def create_payment_invoice(self, user_id: int, title: str, description: str, 
                                   amount: int, currency: str = "XTR", 
                                   payload: str = None) -> Optional[Dict]:
        """
        Создание инвойса для Telegram Stars
        Согласно документации: https://core.telegram.org/bots/payments-stars
        """
        print(f"🔍 DEBUG TelegramStarsAPI: Creating invoice for user {user_id}, amount: {amount}, currency: {currency}")
        try:
            if payload is None:
                payload = f"subscription_{user_id}_{int(asyncio.get_event_loop().time())}"
            
            # Параметры для sendInvoice
            invoice_data = {
                'chat_id': user_id,
                'title': title,
                'description': description,
                'payload': payload,
                'provider_token': '',  # Пустая строка для цифровых товаров
                'currency': currency,  # XTR для Telegram Stars
                'prices': [{'label': title, 'amount': amount}],
                'start_parameter': f'pay_{user_id}_{amount}',
                'need_name': False,
                'need_phone_number': False,
                'need_email': False,
                'need_shipping_address': False,
                'send_phone_number_to_provider': False,
                'send_email_to_provider': False,
                'is_flexible': False
            }
            
            response = requests.post(f"{self.base_url}sendInvoice", json=invoice_data)
            print(f"🔍 DEBUG TelegramStarsAPI: Response status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"🔍 DEBUG TelegramStarsAPI: Response: {result}")
                if result.get('ok'):
                    return result['result']
                else:
                    print(f"🔍 DEBUG TelegramStarsAPI: Error in response: {result}")
            else:
                print(f"🔍 DEBUG TelegramStarsAPI: HTTP error: {response.status_code}")
            return None
                    
        except Exception as e:
            print(f"Error creating payment invoice: {e}")
            return None
    
    async def answer_pre_checkout_query(self, pre_checkout_query_id: str, ok: bool, 
                                      error_message: str = None) -> bool:
        """
        Ответ на pre_checkout_query
        """
        try:
            data = {
                'pre_checkout_query_id': pre_checkout_query_id,
                'ok': ok
            }
            
            if not ok and error_message:
                data['error_message'] = error_message
            
            response = requests.post(f"{self.base_url}answerPreCheckoutQuery", json=data)
            if response.status_code == 200:
                result = response.json()
                return result.get('ok', False)
            return False
                    
        except Exception as e:
            print(f"Error answering pre_checkout_query: {e}")
            return False
    
    async def refund_payment(self, telegram_payment_charge_id: str) -> Dict:
        """
        Возврат средств через refundStarPayment
        """
        try:
            payload = {
                'telegram_payment_charge_id': telegram_payment_charge_id
            }
            
            response = requests.post(f"{self.base_url}refundStarPayment", json=payload)
            if response.status_code == 200:
                result = response.json()
                return result
            return {'ok': False, 'error': 'Refund failed'}
                    
        except Exception as e:
            print(f"Error refunding payment: {e}")
            return {'ok': False, 'error': str(e)}
    
    async def get_payment_history(self, user_id: int) -> List[Dict]:
        """
        Получение истории платежей пользователя
        """
        try:
            # В реальной системе здесь будет запрос к базе данных
            return []
        except Exception as e:
            print(f"Error getting payment history: {e}")
            return []
    
    def enable_test_mode(self):
        """Включить режим тестирования"""
        self.test_mode = True
        print("✅ Тестовый режим включен")
    
    def disable_test_mode(self):
        """Отключить режим тестирования"""
        self.test_mode = False
        print("✅ Тестовый режим отключен")

# Пример использования:
async def main():
    # Инициализация API
    api = TelegramStarsAPI("YOUR_BOT_TOKEN")
    
    # Создание платежного инвойса
    invoice = await api.create_payment_invoice(
        user_id=123456789,
        title="Подписка на месяц",
        description="Доступ к English Learning Bot на 30 дней",
        amount=7500,  # 75 XTR в копейках
        currency="XTR"
    )
    print(f"Payment invoice: {invoice}")
    
    # Ответ на pre_checkout_query
    success = await api.answer_pre_checkout_query("query_id", True)
    print(f"Pre-checkout answer: {success}")

if __name__ == "__main__":
    asyncio.run(main()) 