#!/usr/bin/env python3
"""
Быстрая проверка подключения к GigaChat
Простой скрипт для диагностики проблем
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

def quick_test():
    """Быстрый тест подключения"""
    print("🚀 Быстрая проверка GigaChat...")
    
    # Проверяем API ключ
    api_key = os.getenv('GIGACHAT_API_KEY')
    if not api_key:
        print("❌ GIGACHAT_API_KEY не найден")
        print("Создайте файл .env с содержимым:")
        print("GIGACHAT_API_KEY=your_key_here")
        return
    
    print(f"✅ API ключ найден: {api_key[:20]}...")
    
    # Форматируем ключ
    if not api_key.startswith('Bearer '):
        api_key = f"Bearer {api_key}"
    
    # Тестируем простой запрос
    try:
        headers = {
            "Authorization": api_key,
            "Content-Type": "application/json"
        }
        
        # Проверяем доступность API
        print("\n🌐 Проверка доступности API...")
        response = requests.get(
            "https://gigachat.devices.sberbank.ru/api/v1/models",
            headers=headers,
            timeout=10
        )
        
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API доступен!")
            try:
                models = response.json()
                if 'data' in models and models['data']:
                    print(f"Доступные модели: {len(models['data'])}")
                    for model in models['data'][:3]:
                        print(f"  • {model.get('id', 'unknown')}")
                else:
                    print("⚠️ Модели не найдены в ответе")
            except:
                print("⚠️ Не удалось разобрать ответ")
        elif response.status_code == 401:
            print("❌ Ошибка авторизации - проверьте API ключ")
        elif response.status_code == 403:
            print("❌ Доступ запрещен - проверьте права")
        else:
            print(f"⚠️ Неожиданный статус: {response.status_code}")
            print(f"Ответ: {response.text[:200]}...")
            
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения - проверьте интернет")
    except requests.exceptions.Timeout:
        print("⏰ Таймаут - API не отвечает")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    print("\n💡 Если есть проблемы:")
    print("1. Запустите полный тест: python test_gigachat_connection.py")
    print("2. Проверьте API ключ на developers.sber.ru")
    print("3. Убедитесь, что проект активен")

if __name__ == "__main__":
    quick_test() 