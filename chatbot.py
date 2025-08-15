import json
import re
import os
from typing import Dict, List, Any, Optional
from parser import ITMOParser
from recommendations import RecommendationEngine

# Пробуем импортировать OAuth интеграцию, если доступна
try:
    from gigachat_oauth_integration import create_gigachat_oauth_integration, GigaChatOAuthIntegration
    OAUTH_AVAILABLE = True
except ImportError:
    OAUTH_AVAILABLE = False

# Пробуем импортировать старую интеграцию как fallback
try:
    from gigachat_integration import create_gigachat_integration, GigaChatIntegration
    OLD_INTEGRATION_AVAILABLE = True
except ImportError:
    OLD_INTEGRATION_AVAILABLE = False

class ITMOChatbot:
    def __init__(self, use_gigachat: bool = True):
        self.parser = ITMOParser()
        self.recommendation_engine = None
        self.programs_data = {}
        self.user_context = {}
        self.conversation_state = 'greeting'
        
        # Инициализация GigaChat
        self.gigachat = None
        self.use_gigachat = use_gigachat
        self.gigachat_type = None  # 'oauth' или 'old'
        
        if use_gigachat:
            self._init_gigachat()
        
        self._load_programs_data()

    def _init_gigachat(self):
        """Инициализирует интеграцию с GigaChat"""
        try:
            # Сначала пробуем OAuth (новый способ)
            if OAUTH_AVAILABLE:
                client_id = os.getenv('GIGACHAT_CLIENT_ID')
                client_secret = os.getenv('GIGACHAT_CLIENT_SECRET')
                
                if client_id and client_secret:
                    print("🔐 Попытка инициализации GigaChat через OAuth...")
                    self.gigachat = create_gigachat_oauth_integration(client_id, client_secret)
                    if self.gigachat:
                        self.gigachat_type = 'oauth'
                        print("✅ GigaChat OAuth интеграция успешно инициализирована")
                        return
                    else:
                        print("❌ OAuth интеграция не удалась, пробуем старый способ...")
            
            # Fallback на старый способ (если доступен)
            if OLD_INTEGRATION_AVAILABLE:
                api_key = os.getenv('GIGACHAT_API_KEY')
                if api_key:
                    print("🔑 Попытка инициализации GigaChat через API ключ...")
                    self.gigachat = create_gigachat_integration(api_key)
                    if self.gigachat:
                        self.gigachat_type = 'old'
                        print("✅ GigaChat API ключ интеграция успешно инициализирована")
                        return
                    else:
                        print("❌ API ключ интеграция не удалась")
            
            # Если ничего не работает
            if not self.gigachat:
                print("⚠️ Не удалось инициализировать GigaChat")
                if not OAUTH_AVAILABLE and not OLD_INTEGRATION_AVAILABLE:
                    print("   Модули интеграции недоступны")
                elif not os.getenv('GIGACHAT_CLIENT_ID') and not os.getenv('GIGACHAT_API_KEY'):
                    print("   Переменные окружения не настроены")
                print("   Бот будет работать в режиме без ИИ")
                
        except Exception as e:
            print(f"❌ Ошибка инициализации GigaChat: {e}")
            print("Бот будет работать в режиме без ИИ")

    def _load_programs_data(self):
        """Загружает данные о программах"""
        try:
            # Сначала пытаемся загрузить существующие данные
            with open('itmo_programs.json', 'r', encoding='utf-8') as f:
                self.programs_data = json.load(f)
                print("Данные о программах загружены успешно")
        except FileNotFoundError:
            # Если файл не найден, запускаем парсинг
            print("Файл с данными не найден, запускаем парсинг...")
            self.programs_data = self.parser.parse_all_local_programs()
            if self.programs_data:
                self.parser.save_data(self.programs_data)
        
        # Инициализируем рекомендационную систему
        if self.programs_data:
            self.recommendation_engine = RecommendationEngine(self.programs_data)
            print("Рекомендационная система инициализирована")

    def process_message(self, message: str, user_id: str = None) -> str:
        """Обрабатывает сообщение пользователя"""
        if not user_id:
            user_id = "default_user"
        
        # Инициализируем контекст пользователя
        if user_id not in self.user_context:
            self.user_context[user_id] = {
                'state': 'greeting',
                'background': '',
                'interests': [],
                'goals': [],
                'recommended_program': '',
                'conversation_history': []
            }
        
        user_data = self.user_context[user_id]
        message_lower = message.lower().strip()
        
        # Добавляем сообщение в историю
        user_data['conversation_history'].append({
            'role': 'user',
            'content': message,
            'timestamp': 'now'
        })
        
        # Обрабатываем команды
        if message_lower in ['/reset', 'сброс', 'начать заново']:
            self.user_context[user_id] = {
                'state': 'greeting',
                'background': '',
                'interests': [],
                'goals': [],
                'recommended_program': '',
                'conversation_history': []
            }
            return "🔄 Контекст сброшен!\n\nДавайте начнем заново. Напиши 'привет' или 'начать', чтобы мы могли познакомиться!"
        
        if message_lower in ['/menu', 'меню', 'главное меню']:
            user_data['state'] = 'main_menu'
            return self._show_main_menu(user_data)
        
        # Проверяем, не является ли сообщение общим вопросом
        if self._is_general_question(message):
            return self._handle_general_question(message, user_data)
        
        # Обрабатываем сообщения в зависимости от состояния
        if user_data['state'] == 'greeting':
            response = self._handle_greeting(message, user_data)
        elif user_data['state'] == 'background':
            response = self._handle_background(message, user_data)
        elif user_data['state'] == 'interests':
            response = self._handle_interests(message, user_data)
        elif user_data['state'] == 'goals':
            response = self._handle_goals(message, user_data)
        elif user_data['state'] == 'main_menu':
            response = self._handle_main_menu(message, user_data)
        else:
            response = "Произошла ошибка. Напиши /reset для сброса."
        
        # Добавляем ответ в историю
        user_data['conversation_history'].append({
            'role': 'assistant',
            'content': response,
            'timestamp': 'now'
        })
        
        return response

    def _is_general_question(self, message: str) -> bool:
        """Определяет, является ли сообщение общим вопросом"""
        question_keywords = [
            'что', 'как', 'где', 'когда', 'почему', 'зачем', 'какой', 'какая', 'какие',
            'расскажи', 'объясни', 'покажи', 'найди', 'поиск', 'информация', 'сведения'
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in question_keywords)

    def _handle_general_question(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает общие вопросы с помощью GigaChat"""
        if self.gigachat and self.programs_data:
            try:
                response = self.gigachat.answer_general_question(message, self.programs_data)
                return response
            except Exception as e:
                print(f"Ошибка при обращении к GigaChat: {e}")
                return self._fallback_response(message, user_data)
        else:
            return self._fallback_response(message, user_data)

    def _fallback_response(self, message: str, user_data: Dict[str, Any]) -> str:
        """Fallback ответ, если GigaChat недоступен"""
        return ("Извините, сейчас я не могу ответить на ваш вопрос. "
                "Попробуйте использовать команды:\n"
                "/menu - главное меню\n"
                "/reset - начать заново")

    def _handle_greeting(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает приветствие"""
        if message.lower() in ['привет', 'начать', 'здравствуй', 'hi', 'hello']:
            user_data['state'] = 'background'
            return ("Привет! Я помогу тебе разобраться с выбором магистерской программы в ИТМО.\n\n"
                   "У нас есть две программы:\n"
                   "• Искусственный интеллект (AI)\n"
                   "• AI Product\n\n"
                   "Расскажи, пожалуйста, какой у тебя бэкграунд? Что ты изучал в бакалавриате?")
        else:
            return ("Привет! Я чат-бот для помощи абитуриентам магистратуры ИТМО.\n"
                   "Я помогу тебе разобраться с выбором программы и учебным планом.\n\n"
                   "У нас есть две программы:\n"
                   "• 🤖 Искусственный интеллект (AI)\n"
                   "• 🚀 AI Product\n\n"
                   "Напиши 'привет' или 'начать', чтобы мы могли познакомиться!")

    def _handle_background(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает информацию о бэкграунде"""
        user_data['background'] = message.strip()
        user_data['state'] = 'interests'
        
        return ("Отлично! Теперь расскажи, какие области тебя интересуют больше всего?\n"
               "Например: машинное обучение, разработка продуктов, анализ данных, исследование алгоритмов и т.д.\n\n"
               "Перечисли свои интересы через запятую.")

    def _handle_interests(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает интересы пользователя"""
        interests = [interest.strip() for interest in message.split(',') if interest.strip()]
        user_data['interests'] = interests
        user_data['state'] = 'goals'
        
        return ("Понятно! Теперь расскажи, какие у тебя цели после магистратуры?\n"
               "Например: работать в исследовательской лаборатории, разрабатывать продукты, "
               "продолжить обучение в аспирантуре, работать в IT-компании и т.д.\n\n"
               "Перечисли свои цели через запятую.")

    def _handle_goals(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает цели пользователя"""
        goals = [goal.strip() for goal in message.split(',') if goal.strip()]
        user_data['goals'] = goals
        user_data['state'] = 'main_menu'
        
        # Получаем рекомендацию программы
        if self.gigachat and self.programs_data:
            # Используем GigaChat для персонализированной рекомендации
            try:
                response = self.gigachat.get_program_recommendation(
                    user_data['background'], user_data['interests'], user_data['goals'], self.programs_data
                )
                
                # Определяем рекомендуемую программу на основе ответа
                if 'ai' in response.lower() and 'product' in response.lower():
                    user_data['recommended_program'] = 'ai_product'
                elif 'ai' in response.lower():
                    user_data['recommended_program'] = 'ai'
                else:
                    user_data['recommended_program'] = 'ai'  # По умолчанию
                
                response += "\n\nТеперь ты можешь:\n"
                response += "1. 📚 Узнать подробности о программе\n"
                response += "2. 🎯 Получить рекомендации по дисциплинам\n"
                response += "3. 🔍 Сравнить программы\n"
                response += "4. 📊 Посмотреть учебный план\n\n"
                response += "Что тебя интересует? (напиши номер или опиши своими словами)"
                
                return response
                
            except Exception as e:
                print(f"Ошибка при получении рекомендации от GigaChat: {e}")
                # Fallback на обычную систему
                return self._fallback_goals_handling(user_data)
        else:
            return self._fallback_goals_handling(user_data)

    def _fallback_goals_handling(self, user_data: Dict[str, Any]) -> str:
        """Fallback обработка целей без GigaChat"""
        if self.recommendation_engine:
            recommendation = self.recommendation_engine.get_program_recommendation(
                user_data['background'], user_data['interests'], user_data['goals']
            )
            user_data['recommended_program'] = recommendation['recommended_program']
            
            program_name = self.programs_data[recommendation['recommended_program']]['program_info'].get('title', 'AI')
            
            response = f"Отлично! На основе твоих данных я рекомендую программу: {program_name}\n\n"
            response += f"Программа '{program_name}' подходит для:\n"
            response += recommendation['explanation']
        else:
            response = "Отлично! Теперь ты можешь выбрать, что тебя интересует."
            user_data['recommended_program'] = 'ai'
        
        response += "\n\nТеперь ты можешь:\n"
        response += "1. 📚 Узнать подробности о программе\n"
        response += "2. 🎯 Получить рекомендации по дисциплинам\n"
        response += "3. 🔍 Сравнить программы\n"
        response += "4. 📊 Посмотреть учебный план\n\n"
        response += "Что тебя интересует? (напиши номер или опиши своими словами)"
        
        return response

    def _handle_main_menu(self, message: str, user_data: Dict[str, Any]) -> str:
        """Обрабатывает главное меню"""
        message_lower = message.lower().strip()
        
        if any(word in message_lower for word in ['1', 'подробности', 'программа', 'информация']):
            return self._show_program_info(user_data)
        elif any(word in message_lower for word in ['2', 'дисциплины', 'рекомендации', 'предметы']):
            return self._show_discipline_recommendations(user_data)
        elif any(word in message_lower for word in ['3', 'сравнить', 'сравнение', 'различия']):
            return self._show_program_comparison()
        elif any(word in message_lower for word in ['4', 'план', 'учебный план', 'курсы']):
            return self._show_curriculum(user_data)
        elif any(word in message_lower for word in ['меню', 'главное', 'начать']):
            return self._show_main_menu(user_data)
        else:
            return ("Не понял твой выбор. Выбери один из вариантов:\n"
                   "1. 📚 Узнать подробности о программе\n"
                   "2. 🎯 Получить рекомендации по дисциплинам\n"
                   "3. 🔍 Сравнить программы\n"
                   "4. 📊 Посмотреть учебный план")

    def _show_main_menu(self, user_data: Dict[str, Any]) -> str:
        """Показывает главное меню"""
        return ("🎯 Главное меню\n\n"
               "Выбери, что тебя интересует:\n"
               "1. 📚 Узнать подробности о программе\n"
               "2. 🎯 Получить рекомендации по дисциплинам\n"
               "3. 🔍 Сравнить программы\n"
               "4. 📊 Посмотреть учебный план\n\n"
               "Напиши номер или опиши своими словами")

    def _show_program_info(self, user_data: Dict[str, Any]) -> str:
        """Показывает информацию о программе"""
        program_key = user_data.get('recommended_program', 'ai')
        if program_key not in self.programs_data:
            return "Информация о программе не найдена."
        
        program_data = self.programs_data[program_key]
        info = program_data.get('program_info', {})
        description = program_data.get('description', '')
        
        response = f"Информация о программе {program_key.upper()}\n\n"
        response += f"📖 Название: {info.get('title', 'Не указано')}\n"
        response += f"⏱️ Длительность: {info.get('duration', 'Не указано')}\n"
        response += f"🎓 Форма обучения: {info.get('study_form', 'Не указано')}\n"
        
        if description:
            # Обрезаем описание, если оно слишком длинное
            if len(description) > 300:
                description = description[:300] + "..."
            response += f"\n📝 Описание:\n{description}\n"
        
        response += "\nХочешь:\n"
        response += "1. 📚 Вернуться в главное меню\n"
        response += "2. 🎯 Получить рекомендации по дисциплинам\n"
        response += "3. 📊 Посмотреть учебный план\n\n"
        response += "Выбери вариант:"
        
        return response

    def _show_discipline_recommendations(self, user_data: Dict[str, Any]) -> str:
        """Показывает рекомендации по дисциплинам"""
        if self.gigachat and self.programs_data:
            # Используем GigaChat для персонализированных рекомендаций
            try:
                response = self.gigachat.get_discipline_recommendations(
                    user_data.get('background', ''),
                    user_data.get('interests', []),
                    user_data.get('recommended_program', 'ai'),
                    self.programs_data
                )
                
                response += "\n\nХочешь:\n"
                response += "1. 📚 Вернуться в главное меню\n"
                response += "2. 🔍 Сравнить программы\n"
                response += "3. 📊 Посмотреть учебный план\n\n"
                response += "Выбери вариант:"
                
                return response
                
            except Exception as e:
                print(f"Ошибка при получении рекомендаций от GigaChat: {e}")
                # Fallback на обычную систему
                return self._fallback_discipline_recommendations(user_data)
        else:
            return self._fallback_discipline_recommendations(user_data)

    def _fallback_discipline_recommendations(self, user_data: Dict[str, Any]) -> str:
        """Fallback рекомендации дисциплин без GigaChat"""
        if not self.recommendation_engine:
            return "Рекомендационная система недоступна."
        
        recommendations = self.recommendation_engine.recommend_disciplines(
            user_data.get('background', ''),
            user_data.get('interests', []),
            user_data.get('recommended_program', 'ai')
        )
        
        if not recommendations:
            return "К сожалению, не удалось найти подходящие дисциплины."
        
        response = "🎯 Рекомендуемые дисциплины:\n\n"
        
        for i, rec in enumerate(recommendations, 1):
            response += f"{i}. **{rec['name']}**\n"
            if rec.get('description'):
                response += f"   {rec['description']}\n"
            response += f"   📊 Релевантность: {rec['relevance_score']}/5\n"
            response += f"   💡 Причина: {rec['reason']}\n\n"
        
        response += "Хочешь:\n"
        response += "1. 📚 Вернуться в главное меню\n"
        response += "2. 🔍 Сравнить программы\n"
        response += "3. 📊 Посмотреть учебный план\n\n"
        response += "Выбери вариант:"
        
        return response

    def _show_program_comparison(self) -> str:
        """Показывает сравнение программ"""
        if not self.recommendation_engine:
            return "Рекомендационная система недоступна."
        
        comparison = self.recommendation_engine.get_program_comparison()
        
        response = "🔍 Сравнение программ\n\n"
        
        for program_key, features in comparison.items():
            program_name = self.programs_data[program_key]['program_info'].get('title', program_key.upper())
            response += f"**{program_name}**\n"
            response += f"📚 Направлений: {features['directions_count']}\n"
            response += f"🤖 ML/AI: {'✅' if features['has_ml'] or features['has_ai'] else '❌'}\n"
            response += f"📊 Работа с данными: {'✅' if features['has_data'] else '❌'}\n"
            response += f"💼 Карьерных позиций: {features['career_positions']}\n"
            response += f"🤝 Партнеров: {features['partners_count']}\n\n"
        
        response += "Хочешь:\n"
        response += "1. 📚 Вернуться в главное меню\n"
        response += "2. 🎯 Получить рекомендации по дисциплинам\n"
        response += "3. 📊 Посмотреть учебный план\n\n"
        response += "Выбери вариант:"
        
        return response

    def _show_curriculum(self, user_data: Dict[str, Any]) -> str:
        """Показывает учебный план"""
        program_key = user_data.get('recommended_program', 'ai')
        if program_key not in self.programs_data:
            return "Информация о программе не найдена."
        
        program_data = self.programs_data[program_key]
        curriculum = program_data.get('curriculum', [])
        
        if not curriculum:
            return "Учебный план не найден."
        
        response = f"📊 Учебный план программы {program_key.upper()}\n\n"
        
        for i, item in enumerate(curriculum, 1):
            if isinstance(item, dict):
                response += f"{i}. **{item.get('name', 'Не указано')}**\n"
                if item.get('description'):
                    response += f"   {item['description']}\n"
                if item.get('type'):
                    response += f"   Тип: {item['type']}\n"
                response += "\n"
        
        response += "Хочешь:\n"
        response += "1. 📚 Вернуться в главное меню\n"
        response += "2. 🎯 Получить рекомендации по дисциплинам\n"
        response += "3. 🔍 Сравнить программы\n\n"
        response += "Выбери вариант:"
        
        return response

    def get_gigachat_status(self) -> Dict[str, Any]:
        """Получает статус GigaChat интеграции"""
        status = {
            "enabled": self.use_gigachat,
            "type": self.gigachat_type,
            "connected": False,
            "details": {}
        }
        
        if self.gigachat:
            status["connected"] = True
            try:
                api_status = self.gigachat.get_api_status()
                status["details"] = api_status
            except Exception as e:
                status["details"]["error"] = str(e)
        
        return status

def main():
    """Основная функция для тестирования чат-бота"""
    # Проверяем, есть ли credentials для GigaChat
    use_gigachat = bool(os.getenv('GIGACHAT_CLIENT_ID') or os.getenv('GIGACHAT_API_KEY'))
    
    if use_gigachat:
        print("🤖 Чат-бот ИТМО с GigaChat запущен!")
        if os.getenv('GIGACHAT_CLIENT_ID'):
            print("🔐 Используется OAuth аутентификация")
        else:
            print("🔑 Используется API ключ аутентификация")
    else:
        print("🤖 Чат-бот ИТМО запущен в обычном режиме")
        print("Для активации GigaChat установите переменные:")
        print("  GIGACHAT_CLIENT_ID и GIGACHAT_CLIENT_SECRET (OAuth)")
        print("  или GIGACHAT_API_KEY (прямой ключ)")
    
    print("Напиши 'выход' для завершения\n")
    
    chatbot = ITMOChatbot(use_gigachat=use_gigachat)
    
    while True:
        user_input = input("Ты: ").strip()
        if user_input.lower() in ['выход', 'exit', 'quit']:
            print("До свидания! Удачи в поступлении в ИТМО! 🎓")
            break
        
        response = chatbot.process_message(user_input, "test_user")
        print(f"\n🤖 Бот: {response}\n")

if __name__ == "__main__":
    main() 