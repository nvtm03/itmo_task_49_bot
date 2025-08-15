#!/usr/bin/env python3
"""
Скрипт для тестирования подключения к GigaChat API
Помогает диагностировать проблемы с подключением
"""
import os
import sys
import requests
import json
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

def test_basic_connection():
    """Тестирует базовое подключение к GigaChat API"""
    print("🔍 Тестирование базового подключения к GigaChat...")
    
    # Проверяем наличие API ключа
    api_key = os.getenv('GIGACHAT_API_KEY')
    if not api_key:
        print("❌ GIGACHAT_API_KEY не найден в переменных окружения")
        print("Создайте файл .env и добавьте:")
        print("GIGACHAT_API_KEY=your_api_key_here")
        return False
    
    print(f"✅ API ключ найден: {api_key[:10]}...")
    
    # Проверяем формат API ключа
    if not api_key.startswith('Bearer '):
        print("⚠️ API ключ должен начинаться с 'Bearer '")
        print("Попробуйте добавить 'Bearer ' в начало ключа")
        api_key = f"Bearer {api_key}"
    
    # Тестируем разные эндпоинты
    endpoints = [
        "https://gigachat.devices.sberbank.ru/api/v1/chat/completions",
        "https://gigachat.devices.sberbank.ru/api/v1/models",
        "https://gigachat.devices.sberbank.ru/api/v1/health"
    ]
    
    for endpoint in endpoints:
        print(f"\n🌐 Тестирование эндпоинта: {endpoint}")
        try:
            headers = {
                "Authorization": api_key,
                "Content-Type": "application/json"
            }
            
            # Простой GET запрос для проверки доступности
            response = requests.get(endpoint, headers=headers, timeout=10)
            print(f"   Статус: {response.status_code}")
            print(f"   Заголовки: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("   ✅ Эндпоинт доступен")
            elif response.status_code == 401:
                print("   ❌ Ошибка авторизации - проверьте API ключ")
            elif response.status_code == 403:
                print("   ❌ Доступ запрещен - проверьте права доступа")
            elif response.status_code == 404:
                print("   ⚠️ Эндпоинт не найден - проверьте URL")
            else:
                print(f"   ⚠️ Неожиданный статус: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ Ошибка подключения - проверьте интернет")
        except requests.exceptions.Timeout:
            print("   ⏰ Таймаут подключения")
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
    
    return True

def test_chat_completion():
    """Тестирует API чата GigaChat"""
    print("\n💬 Тестирование API чата...")
    
    api_key = os.getenv('GIGACHAT_API_KEY')
    if not api_key.startswith('Bearer '):
        api_key = f"Bearer {api_key}"
    
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    
    # Тестируем разные модели
    models = [
        "GigaChat:latest",
        "GigaChat-Pro:latest",
        "GigaChat-Plus:latest"
    ]
    
    for model in models:
        print(f"\n🤖 Тестирование модели: {model}")
        
        try:
            headers = {
                "Authorization": api_key,
                "Content-Type": "application/json"
            }
            
            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": "Привет! Это тестовое сообщение."}
                ],
                "max_tokens": 100,
                "temperature": 0.7
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=30)
            print(f"   Статус: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    print(f"   ✅ Ответ получен: {content[:100]}...")
                else:
                    print("   ⚠️ Неожиданная структура ответа")
                    print(f"   Ответ: {result}")
            elif response.status_code == 400:
                print("   ❌ Ошибка запроса - проверьте параметры")
                try:
                    error = response.json()
                    print(f"   Детали: {error}")
                except:
                    print(f"   Текст ошибки: {response.text}")
            elif response.status_code == 401:
                print("   ❌ Ошибка авторизации")
            elif response.status_code == 429:
                print("   ⏰ Превышен лимит запросов")
            else:
                print(f"   ⚠️ Статус: {response.status_code}")
                print(f"   Ответ: {response.text[:200]}...")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ Ошибка подключения")
        except requests.exceptions.Timeout:
            print("   ⏰ Таймаут")
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")

def test_models_list():
    """Тестирует получение списка доступных моделей"""
    print("\n📋 Тестирование получения списка моделей...")
    
    api_key = os.getenv('GIGACHAT_API_KEY')
    if not api_key.startswith('Bearer '):
        api_key = f"Bearer {api_key}"
    
    url = "https://gigachat.devices.sberbank.ru/api/v1/models"
    
    try:
        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            try:
                models = response.json()
                if 'data' in models:
                    print("✅ Доступные модели:")
                    for model in models['data']:
                        print(f"   • {model.get('id', 'Неизвестно')}")
                else:
                    print("⚠️ Неожиданная структура ответа")
                    print(f"Ответ: {models}")
            except json.JSONDecodeError:
                print("❌ Ошибка парсинга JSON")
                print(f"Ответ: {response.text}")
        else:
            print(f"❌ Ошибка: {response.status_code}")
            print(f"Ответ: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def test_health_check():
    """Тестирует проверку здоровья API"""
    print("\n🏥 Тестирование проверки здоровья API...")
    
    api_key = os.getenv('GIGACHAT_API_KEY')
    if not api_key.startswith('Bearer '):
        api_key = f"Bearer {api_key}"
    
    url = "https://gigachat.devices.sberbank.ru/api/v1/health"
    
    try:
        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            try:
                health = response.json()
                print("✅ API здоров:")
                for key, value in health.items():
                    print(f"   {key}: {value}")
            except json.JSONDecodeError:
                print("✅ API отвечает (статус 200)")
        else:
            print(f"⚠️ Статус: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def show_troubleshooting_tips():
    """Показывает советы по устранению неполадок"""
    print("\n🔧 Советы по устранению неполадок:")
    print("\n1. Проверьте API ключ:")
    print("   - Убедитесь, что ключ скопирован полностью")
    print("   - Проверьте, что нет лишних пробелов")
    print("   - Ключ должен начинаться с 'Bearer '")
    
    print("\n2. Проверьте доступность API:")
    print("   - Убедитесь в стабильности интернет-соединения")
    print("   - Проверьте, не блокирует ли файрвол/прокси")
    print("   - Попробуйте открыть API в браузере")
    
    print("\n3. Проверьте настройки проекта:")
    print("   - Убедитесь, что проект активен в личном кабинете")
    print("   - Проверьте лимиты запросов")
    print("   - Убедитесь в правильности URL API")
    
    print("\n4. Альтернативные решения:")
    print("   - Попробуйте другой API ключ")
    print("   - Создайте новый проект в личном кабинете")
    print("   - Обратитесь в поддержку Сбера")

def main():
    """Основная функция тестирования"""
    print("🚀 Тестирование подключения к GigaChat API")
    print("=" * 60)
    
    # Базовое тестирование
    if not test_basic_connection():
        print("\n❌ Базовое подключение не удалось")
        show_troubleshooting_tips()
        return
    
    # Тестирование API чата
    test_chat_completion()
    
    # Тестирование списка моделей
    test_models_list()
    
    # Тестирование здоровья API
    test_health_check()
    
    print("\n" + "=" * 60)
    print("🎉 Тестирование завершено!")
    
    # Показываем советы по устранению неполадок
    show_troubleshooting_tips()
    
    print("\n📝 Для использования в чат-боте:")
    print("1. Убедитесь, что API ключ работает")
    print("2. Создайте файл .env с правильным ключом")
    print("3. Запустите: python demo_gigachat.py")

if __name__ == "__main__":
    main() 