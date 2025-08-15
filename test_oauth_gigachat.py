#!/usr/bin/env python3
"""
Тестирование OAuth интеграции с GigaChat
Проверяет правильную двухэтапную аутентификацию
"""
import os
import sys
import requests
import json
import uuid
import base64
from dotenv import load_dotenv

load_dotenv()

def test_oauth_step():
    """Тестирует первый шаг - получение access token через OAuth"""
    print("🔐 Тестирование OAuth аутентификации...")
    
    # Проверяем наличие credentials
    client_id = os.getenv('GIGACHAT_CLIENT_ID')
    client_secret = os.getenv('GIGACHAT_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("❌ GIGACHAT_CLIENT_ID или GIGACHAT_CLIENT_SECRET не найдены")
        print("Создайте файл .env с содержимым:")
        print("GIGACHAT_CLIENT_ID=your_client_id_here")
        print("GIGACHAT_CLIENT_SECRET=your_client_secret_here")
        return None, None
    
    print(f"✅ Client ID найден: {client_id[:10]}...")
    print(f"✅ Client Secret найден: {client_secret[:10]}...")
    
    # Создаем Basic Authorization header
    credentials = f"{client_id}:{client_secret}"
    auth_header = base64.b64encode(credentials.encode()).decode()
    
    # Генерируем уникальный RqUID
    rq_uid = str(uuid.uuid4())
    
    # Тестируем OAuth endpoint
    oauth_url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': rq_uid,
        'Authorization': f'Basic {auth_header}'
    }
    
    payload = {
        'scope': 'GIGACHAT_API_PERS'
    }
    
    try:
        print(f"\n🌐 Отправка OAuth запроса...")
        print(f"URL: {oauth_url}")
        print(f"RqUID: {rq_uid}")
        
        response = requests.post(
            oauth_url,
            headers=headers,
            data=payload,
            timeout=30
        )
        
        print(f"Статус: {response.status_code}")
        print(f"Заголовки ответа: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print("✅ OAuth запрос успешен!")
                print(f"Ответ: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                if 'access_token' in result:
                    access_token = result['access_token']
                    print(f"✅ Access token получен: {access_token[:20]}...")
                    return access_token, result
                else:
                    print("❌ Access token не найден в ответе")
                    return None, result
                    
            except json.JSONDecodeError:
                print("❌ Ошибка парсинга JSON ответа")
                print(f"Текст ответа: {response.text}")
                return None, None
        else:
            print(f"❌ Ошибка OAuth: {response.status_code}")
            print(f"Ответ: {response.text}")
            return None, None
            
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения - проверьте интернет")
        return None, None
    except requests.exceptions.Timeout:
        print("⏰ Таймаут - OAuth сервер не отвечает")
        return None, None
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        return None, None

def test_api_with_token(access_token: str):
    """Тестирует второй шаг - использование access token для API запросов"""
    print(f"\n🤖 Тестирование API с access token...")
    
    if not access_token:
        print("❌ Access token не предоставлен")
        return False
    
    # Тестируем получение списка моделей
    api_url = "https://gigachat.devices.sberbank.ru/api/v1/models"
    
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {access_token}'
    }
    
    try:
        print(f"🌐 Запрос к API: {api_url}")
        
        response = requests.get(
            api_url,
            headers=headers,
            timeout=30
        )
        
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print("✅ API запрос успешен!")
                
                if 'data' in result and result['data']:
                    print(f"Доступные модели ({len(result['data'])}):")
                    for model in result['data'][:5]:  # Показываем первые 5
                        model_id = model.get('id', 'unknown')
                        model_name = model.get('name', 'Не указано')
                        print(f"  • {model_id} ({model_name})")
                else:
                    print("⚠️ Модели не найдены в ответе")
                    print(f"Ответ: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                return True
                
            except json.JSONDecodeError:
                print("❌ Ошибка парсинга JSON ответа API")
                print(f"Текст ответа: {response.text}")
                return False
        elif response.status_code == 401:
            print("❌ Ошибка авторизации - access token недействителен")
            return False
        elif response.status_code == 403:
            print("❌ Доступ запрещен - проверьте права доступа")
            return False
        else:
            print(f"⚠️ Неожиданный статус API: {response.status_code}")
            print(f"Ответ: {response.text[:200]}...")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения к API")
        return False
    except requests.exceptions.Timeout:
        print("⏰ Таймаут API")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка API: {e}")
        return False

def test_chat_completion(access_token: str):
    """Тестирует API чата"""
    print(f"\n💬 Тестирование API чата...")
    
    if not access_token:
        print("❌ Access token не предоставлен")
        return False
    
    api_url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    data = {
        "model": "GigaChat:latest",
        "messages": [
            {"role": "user", "content": "Привет! Это тестовое сообщение для проверки API."}
        ],
        "max_tokens": 100,
        "temperature": 0.7
    }
    
    try:
        print(f"🌐 Отправка тестового сообщения...")
        
        response = requests.post(
            api_url,
            headers=headers,
            json=data,
            timeout=30
        )
        
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print("✅ Чат API работает!")
                
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    print(f"Ответ GigaChat: {content[:100]}...")
                else:
                    print("⚠️ Неожиданная структура ответа чата")
                    print(f"Ответ: {json.dumps(result, indent=2, ensure_ascii=False)}")
                
                return True
                
            except json.JSONDecodeError:
                print("❌ Ошибка парсинга JSON ответа чата")
                return False
        else:
            print(f"⚠️ Статус чата API: {response.status_code}")
            print(f"Ответ: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка тестирования чата: {e}")
        return False

def show_setup_instructions():
    """Показывает инструкции по настройке"""
    print("\n📋 Инструкции по настройке:")
    print("\n1. Получите credentials на developers.sber.ru:")
    print("   - Зарегистрируйтесь и создайте проект")
    print("   - Скопируйте Client ID и Client Secret")
    
    print("\n2. Создайте файл .env:")
    print("   GIGACHAT_CLIENT_ID=your_client_id")
    print("   GIGACHAT_CLIENT_SECRET=your_client_secret")
    
    print("\n3. Запустите тест:")
    print("   python test_oauth_gigachat.py")
    
    print("\n4. Для использования в чат-боте:")
    print("   python demo_gigachat.py")

def main():
    """Основная функция тестирования"""
    print("🚀 Тестирование OAuth интеграции с GigaChat")
    print("=" * 60)
    
    # Шаг 1: OAuth аутентификация
    access_token, oauth_result = test_oauth_step()
    if not access_token:
        print("\n❌ OAuth аутентификация не удалась")
        show_setup_instructions()
        return
    
    # Шаг 2: Тестирование API с токеном
    api_ok = test_api_with_token(access_token)
    if not api_ok:
        print("\n❌ API недоступен с полученным токеном")
        return
    
    # Шаг 3: Тестирование чата
    chat_ok = test_chat_completion(access_token)
    if not chat_ok:
        print("\n❌ Чат API не работает")
        return
    
    print("\n" + "=" * 60)
    print("🎉 Все тесты пройдены успешно!")
    print("✅ OAuth аутентификация работает")
    print("✅ API доступен")
    print("✅ Чат API работает")
    
    print("\n📝 Теперь вы можете:")
    print("1. Использовать OAuth интеграцию в чат-боте")
    print("2. Запустить: python demo_gigachat.py")
    print("3. Или обновить существующий чат-бот")

if __name__ == "__main__":
    main() 