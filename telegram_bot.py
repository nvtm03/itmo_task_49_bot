import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from chatbot import ITMOChatbot
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ITMOTelegramBot:
    def __init__(self):
        # Проверяем наличие credentials для GigaChat
        self.use_gigachat = bool(os.getenv('GIGACHAT_CLIENT_ID') or os.getenv('GIGACHAT_API_KEY'))
        
        if self.use_gigachat:
            if os.getenv('GIGACHAT_CLIENT_ID'):
                print("🤖 Инициализация Telegram-бота ИТМО с GigaChat OAuth...")
            else:
                print("🤖 Инициализация Telegram-бота ИТМО с GigaChat API ключом...")
        else:
            print("🤖 Инициализация Telegram-бота ИТМО в обычном режиме...")
            print("⚠️ Для активации GigaChat установите переменные:")
            print("   GIGACHAT_CLIENT_ID и GIGACHAT_CLIENT_SECRET (OAuth)")
            print("   или GIGACHAT_API_KEY (прямой ключ)")
        
        self.chatbot = ITMOChatbot(use_gigachat=self.use_gigachat)
        self.token = os.getenv('TELEGRAM_TOKEN')
        
        if not self.token:
            raise ValueError("TELEGRAM_TOKEN не найден в переменных окружения")
        
        self.application = Application.builder().token(self.token).build()
        self._setup_handlers()

    def _setup_handlers(self):
        """Настраивает обработчики команд и сообщений"""
        # Команды
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("menu", self.menu_command))
        self.application.add_handler(CommandHandler("reset", self.reset_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Обработка сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Обработка ошибок
        self.application.add_error_handler(self.error_handler)

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        
        welcome_text = f"""Привет, {user.first_name}! 👋

Я чат-бот для помощи абитуриентам магистратуры ИТМО. 
Я помогу тебе разобраться с выбором программы и учебным планом.

У нас есть две программы:
• 🤖 Искусственный интеллект (AI)
• 🚀 AI Product

Напиши "привет" или "начать", чтобы мы могли познакомиться!

Команды:
/help - показать справку
/menu - главное меню
/reset - начать заново
/status - статус системы"""

        if self.use_gigachat:
            if self.chatbot.gigachat:
                if self.chatbot.gigachat_type == 'oauth':
                    welcome_text += "\n\n✅ GigaChat OAuth ИИ активирован - я буду отвечать умнее!"
                else:
                    welcome_text += "\n\n✅ GigaChat API ключ ИИ активирован - я буду отвечать умнее!"
            else:
                welcome_text += "\n\n⚠️ GigaChat не удалось инициализировать"
        else:
            welcome_text += "\n\n⚠️ GigaChat не активирован - работаю в обычном режиме"

        await update.message.reply_text(welcome_text)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """📚 Справка по использованию бота:

Основные команды:
/start - начать работу с ботом
/help - показать эту справку
/menu - перейти в главное меню
/reset - начать заново
/status - показать статус системы

Как работает бот:
1. Сначала я задам несколько вопросов о твоем бэкграунде
2. Потом узнаю твои интересы и цели
3. На основе этого порекомендую подходящую программу
4. Помогу разобраться с учебным планом и дисциплинами

Что ты можешь узнать:
• Подробности о магистерских программах
• Рекомендации по выбору дисциплин
• Сравнение программ
• Учебные планы
• Ответы на любые вопросы о программах ИТМО

Просто начни диалог командой /start! 🎓"""

        if self.use_gigachat and self.chatbot.gigachat:
            if self.chatbot.gigachat_type == 'oauth':
                help_text += "\n\n🤖 GigaChat OAuth ИИ позволяет мне давать более умные и персонализированные ответы!"
            else:
                help_text += "\n\n🤖 GigaChat API ключ ИИ позволяет мне давать более умные и персонализированные ответы!"

        await update.message.reply_text(help_text)

    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /menu"""
        user_id = str(update.effective_user.id)
        
        # Сбрасываем пользователя в главное меню
        if user_id in self.chatbot.user_context:
            self.chatbot.user_context[user_id]['state'] = 'main_menu'
        
        menu_text = """🎯 Главное меню

Выбери, что тебя интересует:
1. 📚 Узнать подробности о программе
2. 🎯 Получить рекомендации по дисциплинам
3. 🔍 Сравнить программы
4. 📊 Посмотреть учебный план

Напиши номер или опиши своими словами.

Также можешь задать любой вопрос о программах ИТМО!"""

        await update.message.reply_text(menu_text)

    async def reset_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /reset"""
        user_id = str(update.effective_user.id)
        
        # Сбрасываем контекст пользователя
        if user_id in self.chatbot.user_context:
            self.chatbot.user_context[user_id] = {
                'state': 'greeting',
                'background': '',
                'interests': [],
                'goals': [],
                'recommended_program': '',
                'conversation_history': []
            }
        
        reset_text = """🔄 Контекст сброшен!

Давайте начнем заново. Напиши 'привет' или 'начать', чтобы мы могли познакомиться!

Команды:
/help - показать справку
/menu - главное меню"""

        await update.message.reply_text(reset_text)

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /status"""
        user_id = str(update.effective_user.id)
        
        status_text = "📊 Статус системы:\n\n"
        
        # Статус GigaChat
        if self.use_gigachat:
            if self.chatbot.gigachat:
                # Получаем детальный статус GigaChat
                try:
                    gigachat_status = self.chatbot.get_gigachat_status()
                    
                    if gigachat_status["connected"]:
                        if gigachat_status["type"] == 'oauth':
                            status_text += "✅ GigaChat OAuth: подключен и работает\n"
                        else:
                            status_text += "✅ GigaChat API ключ: подключен и работает\n"
                        
                        # Показываем детали статуса
                        details = gigachat_status.get("details", {})
                        if details.get("models"):
                            status_text += f"   Доступные модели: {', '.join(details['models'][:3])}\n"
                        if details.get("oauth_status"):
                            status_text += f"   OAuth статус: {details['oauth_status']}\n"
                        if details.get("api_available"):
                            status_text += "   API статус: доступен\n"
                        else:
                            status_text += "   API статус: недоступен\n"
                    else:
                        status_text += "❌ GigaChat: ошибка подключения\n"
                        
                except Exception as e:
                    status_text += f"⚠️ GigaChat: ошибка проверки статуса ({str(e)[:30]}...)\n"
            else:
                status_text += "❌ GigaChat: ошибка подключения\n"
        else:
            status_text += "⚠️ GigaChat: не активирован\n"
        
        # Статус данных
        if self.chatbot.programs_data:
            programs_count = len(self.chatbot.programs_data)
            status_text += f"✅ Данные о программах: загружено {programs_count} программ\n"
        else:
            status_text += "❌ Данные о программах: не загружены\n"
        
        # Статус рекомендательной системы
        if self.chatbot.recommendation_engine:
            status_text += "✅ Рекомендательная система: работает\n"
        else:
            status_text += "❌ Рекомендательная система: недоступна\n"
        
        # Статус пользователя
        if user_id in self.chatbot.user_context:
            user_data = self.chatbot.user_context[user_id]
            status_text += f"👤 Ваш статус: {user_data['state']}\n"
            if user_data.get('recommended_program'):
                status_text += f"🎯 Рекомендованная программа: {user_data['recommended_program']}\n"
        else:
            status_text += "👤 Ваш статус: новый пользователь\n"
        
        # Добавляем советы по устранению неполадок
        if self.use_gigachat and (not self.chatbot.gigachat or 
                                 (self.chatbot.gigachat and not self.chatbot.gigachat.test_connection())):
            status_text += "\n🔧 Для устранения проблем с GigaChat:\n"
            if os.getenv('GIGACHAT_CLIENT_ID'):
                status_text += "• Запустите: python test_oauth_gigachat.py\n"
                status_text += "• Проверьте Client ID и Secret в .env\n"
            else:
                status_text += "• Запустите: python test_gigachat_connection.py\n"
                status_text += "• Проверьте API ключ в .env\n"
            status_text += "• Убедитесь в доступности developers.sber.ru"
        
        await update.message.reply_text(status_text)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = str(update.effective_user.id)
        message_text = update.message.text
        
        try:
            # Отправляем сообщение в чат-бот
            response = self.chatbot.process_message(message_text, user_id)
            
            # Разбиваем длинные ответы на части (Telegram ограничение 4096 символов)
            if len(response) > 4000:
                # Разбиваем по абзацам
                parts = response.split('\n\n')
                current_part = ""
                
                for part in parts:
                    if len(current_part + part) > 4000:
                        if current_part:
                            await update.message.reply_text(current_part.strip())
                        current_part = part
                    else:
                        current_part += "\n\n" + part if current_part else part
                
                if current_part:
                    await update.message.reply_text(current_part.strip())
            else:
                await update.message.reply_text(response)
                
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения: {e}")
            error_message = ("Произошла ошибка при обработке вашего сообщения. "
                           "Попробуйте команду /reset для сброса состояния.")
            await update.message.reply_text(error_message)

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик ошибок"""
        logger.error(f"Ошибка при обработке обновления {update}: {context.error}")
        
        if update and update.effective_message:
            error_message = ("Произошла ошибка в работе бота. "
                           "Попробуйте позже или используйте команду /reset.")
            await update.effective_message.reply_text(error_message)

    def run(self):
        """Запускает бота"""
        if self.use_gigachat:
            if os.getenv('GIGACHAT_CLIENT_ID'):
                print("🤖 Telegram-бот ИТМО с GigaChat OAuth запускается...")
            else:
                print("🤖 Telegram-бот ИТМО с GigaChat API ключом запускается...")
        else:
            print("🤖 Telegram-бот ИТМО запускается в обычном режиме...")
        
        self.application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )

def main():
    """Основная функция"""
    try:
        bot = ITMOTelegramBot()
        bot.run()
    except Exception as e:
        print(f"Ошибка запуска бота: {e}")
        print("Убедитесь, что в файле .env указаны необходимые переменные:")
        print("- TELEGRAM_TOKEN (обязательно)")
        print("- GIGACHAT_CLIENT_ID и GIGACHAT_CLIENT_SECRET (OAuth)")
        print("- или GIGACHAT_API_KEY (прямой ключ)")

if __name__ == "__main__":
    main() 