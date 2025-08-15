import requests
import json
import time
from typing import Dict, List, Any, Optional
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GigaChatIntegration:
    """Интеграция с GigaChat API от Сбера"""
    
    def __init__(self, api_key: str, base_url: str = "https://gigachat.devices.sberbank.ru/api/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        
        # Проверяем и форматируем API ключ
        if not self.api_key.startswith('Bearer '):
            self.api_key = f"Bearer {self.api_key}"
        
        self.session.headers.update({
            "Authorization": self.api_key,
            "Content-Type": "application/json",
            "User-Agent": "ITMO-Chatbot/1.0"
        })
        
        # Тестируем подключение при инициализации
        self._test_initial_connection()
        
    def _test_initial_connection(self):
        """Тестирует подключение при инициализации"""
        try:
            # Проверяем доступность API
            response = self.session.get(f"{self.base_url}/models", timeout=10)
            if response.status_code == 200:
                logger.info("✅ GigaChat API доступен")
            else:
                logger.warning(f"⚠️ GigaChat API отвечает со статусом: {response.status_code}")
        except Exception as e:
            logger.warning(f"⚠️ Не удалось проверить подключение к GigaChat: {e}")
        
    def get_response(self, message: str, context: str = "", max_tokens: int = 1000) -> Optional[str]:
        """
        Получает ответ от GigaChat
        
        Args:
            message: Сообщение пользователя
            context: Контекст для бота (информация о программах ИТМО)
            max_tokens: Максимальное количество токенов в ответе
            
        Returns:
            Ответ от GigaChat или None в случае ошибки
        """
        try:
            # Формируем системный промпт с контекстом
            system_prompt = self._create_system_prompt(context)
            
            # Пробуем разные модели
            models_to_try = [
                "GigaChat:latest",
                "GigaChat-Pro:latest", 
                "GigaChat-Plus:latest"
            ]
            
            for model in models_to_try:
                try:
                    response = self._try_model(model, system_prompt, message, max_tokens)
                    if response:
                        return response
                except Exception as e:
                    logger.warning(f"Модель {model} не сработала: {e}")
                    continue
            
            logger.error("Все модели GigaChat недоступны")
            return None
                
        except Exception as e:
            logger.error(f"Неожиданная ошибка при работе с GigaChat: {e}")
            return None
    
    def _try_model(self, model: str, system_prompt: str, message: str, max_tokens: int) -> Optional[str]:
        """Пробует получить ответ от конкретной модели"""
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7,
            "top_p": 0.9,
            "stream": False
        }
        
        response = self.session.post(
            f"{self.base_url}/chat/completions",
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                logger.warning(f"Неожиданная структура ответа от модели {model}")
                return None
        elif response.status_code == 400:
            logger.warning(f"Ошибка запроса к модели {model}: {response.text}")
            return None
        elif response.status_code == 401:
            logger.error(f"Ошибка авторизации для модели {model}")
            return None
        elif response.status_code == 429:
            logger.warning(f"Превышен лимит запросов для модели {model}")
            return None
        else:
            logger.warning(f"Неожиданный статус {response.status_code} для модели {model}")
            return None
    
    def _create_system_prompt(self, context: str) -> str:
        """Создает системный промпт для GigaChat"""
        base_prompt = """Ты - дружелюбный и полезный помощник для абитуриентов магистратуры ИТМО. 
Твоя задача - помогать абитуриентам разобраться с выбором программы, учебным планом и планированием карьеры.

Ты должен:
1. Отвечать на вопросы о магистерских программах ИТМО
2. Помогать с выбором дисциплин и планированием обучения
3. Давать рекомендации на основе интересов и целей абитуриента
4. Объяснять сложные концепции простым языком
5. Быть дружелюбным и поддерживающим

Стиль общения: дружелюбный, профессиональный, но неформальный. Используй эмодзи для оживления диалога.
Отвечай на русском языке, если пользователь не просит иначе.

Контекст о программах ИТМО:
{context}

Помни: ты помогаешь будущим студентам сделать важный выбор в их жизни. Будь терпеливым и полезным!"""
        
        return base_prompt.format(context=context or "Информация о программах загружается...")
    
    def get_program_recommendation(self, background: str, interests: List[str], 
                                 goals: List[str], programs_data: Dict[str, Any]) -> str:
        """
        Получает персонализированную рекомендацию программы от GigaChat
        
        Args:
            background: Бэкграунд пользователя
            interests: Интересы пользователя
            goals: Цели пользователя
            programs_data: Данные о программах ИТМО
            
        Returns:
            Персонализированная рекомендация
        """
        # Формируем контекст с данными о программах
        context = self._format_programs_context(programs_data)
        
        # Создаем запрос для рекомендации
        prompt = f"""Пользователь с бэкграундом: {background}
Интересы: {', '.join(interests)}
Цели: {', '.join(goals)}

На основе этой информации порекомендуй подходящую магистерскую программу ИТМО. 
Объясни, почему именно эта программа подходит, какие возможности она дает для достижения целей пользователя.

Дай конкретные рекомендации по дисциплинам и карьерным перспективам."""

        response = self.get_response(prompt, context)
        return response or "К сожалению, не удалось получить персонализированную рекомендацию."

    def get_discipline_recommendations(self, background: str, interests: List[str], 
                                     program_key: str, programs_data: Dict[str, Any]) -> str:
        """
        Получает рекомендации по дисциплинам от GigaChat
        
        Args:
            background: Бэкграунд пользователя
            interests: Интересы пользователя
            program_key: Ключ программы
            programs_data: Данные о программах ИТМО
            
        Returns:
            Рекомендации по дисциплинам
        """
        if program_key not in programs_data:
            return "Программа не найдена."
        
        program_data = programs_data[program_key]
        curriculum = program_data.get('curriculum', [])
        
        # Формируем контекст с учебным планом
        context = f"""Учебный план программы {program_key.upper()}:
{self._format_curriculum_context(curriculum)}"""
        
        prompt = f"""Пользователь с бэкграундом: {background}
Интересы: {', '.join(interests)}

Проанализируй учебный план и порекомендуй 5-7 наиболее подходящих дисциплин.
Для каждой дисциплины объясни:
1. Почему она подходит именно этому пользователю
2. Как она связана с его интересами
3. Какие навыки она даст
4. Как она поможет в достижении целей

Будь конкретным и полезным!"""

        response = self.get_response(prompt, context)
        return response or "К сожалению, не удалось получить рекомендации по дисциплинам."

    def answer_general_question(self, question: str, programs_data: Dict[str, Any]) -> str:
        """
        Отвечает на общие вопросы о программах ИТМО
        
        Args:
            question: Вопрос пользователя
            programs_data: Данные о программах ИТМО
            
        Returns:
            Ответ на вопрос
        """
        context = self._format_programs_context(programs_data)
        
        prompt = f"""Пользователь задал вопрос: {question}

Ответь на этот вопрос, используя информацию о программах ИТМО. 
Будь полезным, информативным и дружелюбным. Если нужно, задай уточняющие вопросы."""

        response = self.get_response(prompt, context)
        return response or "К сожалению, не удалось получить ответ на ваш вопрос."

    def _format_programs_context(self, programs_data: Dict[str, Any]) -> str:
        """Форматирует данные о программах для контекста"""
        context_parts = []
        
        for program_key, program_data in programs_data.items():
            info = program_data.get('program_info', {})
            description = program_data.get('description', '')
            career = program_data.get('career_info', {})
            partners = program_data.get('partners', [])
            
            program_context = f"""
Программа: {info.get('title', program_key.upper())}
Институт: {info.get('institute', 'Не указано')}
Длительность: {info.get('duration', 'Не указано')}
Форма обучения: {info.get('study_form', 'Не указано')}

Описание: {description[:500]}{'...' if len(description) > 500 else ''}

Карьерные возможности: {career.get('description', 'Не указано')}
Доступные позиции: {', '.join(career.get('positions', []))}

Партнеры: {', '.join(partners) if partners else 'Не указано'}
"""
            context_parts.append(program_context)
        
        return "\n".join(context_parts)
    
    def _format_curriculum_context(self, curriculum: List[Dict[str, Any]]) -> str:
        """Форматирует учебный план для контекста"""
        if not curriculum:
            return "Учебный план не доступен"
        
        curriculum_parts = []
        for item in curriculum:
            if isinstance(item, dict):
                name = item.get('name', 'Не указано')
                description = item.get('description', '')
                item_type = item.get('type', 'Дисциплина')
                
                curriculum_parts.append(f"• {name} ({item_type})")
                if description:
                    curriculum_parts.append(f"  {description[:100]}{'...' if len(description) > 100 else ''}")
        
        return "\n".join(curriculum_parts)
    
    def test_connection(self) -> bool:
        """Тестирует подключение к GigaChat API"""
        try:
            # Проверяем доступность API
            response = self.session.get(f"{self.base_url}/models", timeout=10)
            if response.status_code == 200:
                logger.info("✅ GigaChat API доступен")
                return True
            else:
                logger.warning(f"⚠️ GigaChat API отвечает со статусом: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Ошибка тестирования подключения: {e}")
            return False
    
    def get_api_status(self) -> Dict[str, Any]:
        """Получает статус API GigaChat"""
        status = {
            "api_available": False,
            "models": [],
            "health": "unknown",
            "last_error": None
        }
        
        try:
            # Проверяем модели
            response = self.session.get(f"{self.base_url}/models", timeout=10)
            if response.status_code == 200:
                status["api_available"] = True
                try:
                    models_data = response.json()
                    if 'data' in models_data:
                        status["models"] = [model.get('id', 'unknown') for model in models_data['data']]
                except:
                    pass
            
            # Проверяем здоровье API
            try:
                health_response = self.session.get(f"{self.base_url}/health", timeout=10)
                if health_response.status_code == 200:
                    status["health"] = "healthy"
                else:
                    status["health"] = f"status_{health_response.status_code}"
            except:
                status["health"] = "unreachable"
                
        except Exception as e:
            status["last_error"] = str(e)
        
        return status

# Функция для создания экземпляра интеграции
def create_gigachat_integration(api_key: str) -> Optional[GigaChatIntegration]:
    """
    Создает экземпляр интеграции с GigaChat
    
    Args:
        api_key: API ключ для GigaChat
        
    Returns:
        Экземпляр GigaChatIntegration или None в случае ошибки
    """
    try:
        integration = GigaChatIntegration(api_key)
        
        # Тестируем подключение
        if integration.test_connection():
            logger.info("✅ Подключение к GigaChat успешно установлено")
            return integration
        else:
            logger.error("❌ Не удалось установить подключение к GigaChat")
            return None
            
    except Exception as e:
        logger.error(f"Ошибка создания интеграции с GigaChat: {e}")
        return None 