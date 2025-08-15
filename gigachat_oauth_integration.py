#!/usr/bin/env python3
"""
Правильная интеграция с GigaChat через OAuth
Использует двухэтапную аутентификацию: OAuth -> Access Token
"""
import os
import requests
import json
import time
import uuid
from typing import Dict, List, Any, Optional
import logging
from dotenv import load_dotenv

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GigaChatOAuthIntegration:
    """Интеграция с GigaChat через OAuth аутентификацию"""
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_expires_at = 0
        
        # OAuth endpoints
        self.oauth_url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        self.api_base_url = "https://gigachat.devices.sberbank.ru/api/v1"
        
        # Создаем сессию
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ITMO-Chatbot/1.0',
            'Accept': 'application/json'
        })
        
        # Получаем первый токен
        self._get_access_token()
    
    def _get_authorization_header(self) -> str:
        """Создает Basic Authorization header"""
        import base64
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    def _get_access_token(self) -> bool:
        """Получает access token через OAuth"""
        try:
            # Генерируем уникальный RqUID
            rq_uid = str(uuid.uuid4())
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json',
                'RqUID': rq_uid,
                'Authorization': self._get_authorization_header()
            }
            
            payload = {
                'scope': 'GIGACHAT_API_PERS'
            }
            
            logger.info("🔐 Получение access token через OAuth...")
            response = self.session.post(
                self.oauth_url,
                headers=headers,
                data=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    if 'access_token' in result:
                        self.access_token = result['access_token']
                        # Токен обычно действует 1 час, обновляем через 50 минут
                        self.token_expires_at = time.time() + (50 * 60)
                        
                        logger.info("✅ Access token получен успешно")
                        return True
                    else:
                        logger.error(f"❌ Access token не найден в ответе: {result}")
                        return False
                except json.JSONDecodeError:
                    logger.error(f"❌ Ошибка парсинга JSON ответа: {response.text}")
                    return False
            else:
                logger.error(f"❌ Ошибка OAuth: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Ошибка получения access token: {e}")
            return False
    
    def _ensure_valid_token(self) -> bool:
        """Проверяет и обновляет токен при необходимости"""
        if not self.access_token or time.time() >= self.token_expires_at:
            logger.info("🔄 Токен истек или отсутствует, обновляем...")
            return self._get_access_token()
        return True
    
    def _make_api_request(self, method: str, endpoint: str, data: Dict = None) -> Optional[requests.Response]:
        """Выполняет API запрос с автоматическим обновлением токена"""
        if not self._ensure_valid_token():
            return None
        
        url = f"{self.api_base_url}{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        
        if data:
            headers['Content-Type'] = 'application/json'
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, headers=headers, timeout=30)
            elif method.upper() == 'POST':
                response = self.session.post(url, headers=headers, json=data, timeout=30)
            else:
                logger.error(f"❌ Неподдерживаемый HTTP метод: {method}")
                return None
            
            # Если токен истек, пробуем обновить и повторить запрос
            if response.status_code == 401:
                logger.info("🔄 Токен истек, обновляем и повторяем запрос...")
                if self._get_access_token():
                    headers['Authorization'] = f'Bearer {self.access_token}'
                    if method.upper() == 'GET':
                        response = self.session.get(url, headers=headers, timeout=30)
                    else:
                        response = self.session.post(url, headers=headers, json=data, timeout=30)
            
            return response
            
        except Exception as e:
            logger.error(f"❌ Ошибка API запроса: {e}")
            return None
    
    def get_response(self, message: str, context: str = "", max_tokens: int = 1000) -> Optional[str]:
        """
        Получает ответ от GigaChat
        
        Args:
            message: Сообщение пользователя
            context: Контекст для бота
            max_tokens: Максимальное количество токенов
            
        Returns:
            Ответ от GigaChat или None в случае ошибки
        """
        try:
            # Формируем системный промпт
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
        
        response = self._make_api_request('POST', '/chat/completions', data)
        if not response:
            return None
        
        if response.status_code == 200:
            try:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content']
                else:
                    logger.warning(f"Неожиданная структура ответа от модели {model}")
                    return None
            except json.JSONDecodeError:
                logger.error(f"Ошибка парсинга JSON ответа от модели {model}")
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
        """Получает персонализированную рекомендацию программы"""
        context = self._format_programs_context(programs_data)
        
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
        """Получает рекомендации по дисциплинам"""
        if program_key not in programs_data:
            return "Программа не найдена."
        
        program_data = programs_data[program_key]
        curriculum = program_data.get('curriculum', [])
        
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
        """Отвечает на общие вопросы о программах ИТМО"""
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
            response = self._make_api_request('GET', '/models')
            if response and response.status_code == 200:
                logger.info("✅ GigaChat API доступен")
                return True
            else:
                logger.warning(f"⚠️ GigaChat API отвечает со статусом: {response.status_code if response else 'No response'}")
                return False
        except Exception as e:
            logger.error(f"❌ Ошибка тестирования подключения: {e}")
            return False
    
    def get_api_status(self) -> Dict[str, Any]:
        """Получает статус API GigaChat"""
        status = {
            "api_available": False,
            "models": [],
            "oauth_status": "unknown",
            "last_error": None
        }
        
        try:
            # Проверяем OAuth статус
            if self.access_token:
                status["oauth_status"] = "active"
            else:
                status["oauth_status"] = "inactive"
            
            # Проверяем модели
            response = self._make_api_request('GET', '/models')
            if response and response.status_code == 200:
                status["api_available"] = True
                try:
                    models_data = response.json()
                    if 'data' in models_data:
                        status["models"] = [model.get('id', 'unknown') for model in models_data['data']]
                except:
                    pass
            else:
                status["last_error"] = f"API status: {response.status_code if response else 'No response'}"
                
        except Exception as e:
            status["last_error"] = str(e)
        
        return status

# Функция для создания экземпляра интеграции
def create_gigachat_oauth_integration(client_id: str, client_secret: str) -> Optional[GigaChatOAuthIntegration]:
    """
    Создает экземпляр интеграции с GigaChat через OAuth
    
    Args:
        client_id: Client ID из личного кабинета
        client_secret: Client Secret из личного кабинета
        
    Returns:
        Экземпляр GigaChatOAuthIntegration или None в случае ошибки
    """
    try:
        integration = GigaChatOAuthIntegration(client_id, client_secret)
        
        # Тестируем подключение
        if integration.test_connection():
            logger.info("✅ Подключение к GigaChat через OAuth успешно установлено")
            return integration
        else:
            logger.error("❌ Не удалось установить подключение к GigaChat")
            return None
            
    except Exception as e:
        logger.error(f"Ошибка создания интеграции с GigaChat: {e}")
        return None 