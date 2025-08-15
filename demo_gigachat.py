#!/usr/bin/env python3
"""
Демонстрационный скрипт для чат-бота ИТМО с GigaChat
Показывает основные возможности системы с поддержкой OAuth
"""
import json
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

def demo_parser():
    """Демонстрирует работу парсера"""
    print("🔍 Демонстрация парсера ИТМО...")
    
    try:
        from parser import ITMOParser
        
        parser = ITMOParser()
        
        # Проверяем наличие HTML файлов
        html_files = ['ai_program.html', 'ai_product_program.html']
        missing_files = []
        
        for file in html_files:
            if not os.path.exists(file):
                missing_files.append(file)
        
        if missing_files:
            print(f"⚠️ Отсутствуют HTML файлы: {', '.join(missing_files)}")
            print("   Парсер будет работать с существующими данными")
        
        # Парсим программы
        programs_data = parser.parse_all_local_programs()
        
        if programs_data:
            print(f"✅ Парсер успешно обработал {len(programs_data)} программ")
            for program_key, data in programs_data.items():
                info = data.get('program_info', {})
                title = info.get('title', program_key.upper())
                print(f"   • {program_key}: {title}")
        else:
            print("❌ Парсер не смог получить данные")
            
    except ImportError:
        print("❌ Модуль parser недоступен")
    except Exception as e:
        print(f"❌ Ошибка парсера: {e}")

def demo_recommendations():
    """Демонстрирует работу рекомендательной системы"""
    print("\n🎯 Демонстрация рекомендательной системы...")
    
    try:
        from recommendations import RecommendationEngine
        
        # Загружаем данные о программах
        if os.path.exists('itmo_programs.json'):
            with open('itmo_programs.json', 'r', encoding='utf-8') as f:
                programs_data = json.load(f)
            
            engine = RecommendationEngine(programs_data)
            
            # Тестируем рекомендации
            test_background = "программирование"
            test_interests = ["машинное обучение", "разработка продуктов"]
            test_goals = ["работа в IT-компании", "развитие в области ИИ"]
            
            recommendation = engine.get_program_recommendation(
                test_background, test_interests, test_goals
            )
            
            print(f"✅ Рекомендация: {recommendation['recommended_program'].upper()}")
            print(f"   Объяснение: {recommendation['explanation'][:100]}...")
            
            # Тестируем рекомендации дисциплин
            disciplines = engine.recommend_disciplines(
                test_background, test_interests, 'ai'
            )
            
            if disciplines:
                print(f"   Рекомендуемые дисциплины: {len(disciplines)}")
                for i, disc in enumerate(disciplines[:3], 1):
                    print(f"     {i}. {disc['name']}")
        else:
            print("⚠️ Файл с данными не найден, пропускаем рекомендации")
            
    except ImportError:
        print("❌ Модуль recommendations недоступен")
    except Exception as e:
        print(f"❌ Ошибка рекомендаций: {e}")

def demo_chatbot():
    """Демонстрирует работу чат-бота"""
    print("\n🤖 Демонстрация чат-бота...")
    
    try:
        from chatbot import ITMOChatbot
        
        # Проверяем настройки GigaChat
        client_id = os.getenv('GIGACHAT_CLIENT_ID')
        client_secret = os.getenv('GIGACHAT_CLIENT_SECRET')
        api_key = os.getenv('GIGACHAT_API_KEY')
        
        if client_id and client_secret:
            print("🔐 Обнаружены OAuth credentials для GigaChat")
            use_gigachat = True
        elif api_key:
            print("🔑 Обнаружен API ключ для GigaChat")
            use_gigachat = True
        else:
            print("⚠️ GigaChat credentials не найдены, бот будет работать в обычном режиме")
            use_gigachat = False
        
        # Создаем чат-бот
        chatbot = ITMOChatbot(use_gigachat=use_gigachat)
        
        if chatbot.gigachat:
            if chatbot.gigachat_type == 'oauth':
                print("✅ GigaChat OAuth интеграция активна")
            else:
                print("✅ GigaChat API ключ интеграция активна")
            
            # Тестируем простой диалог
            test_messages = [
                "Привет!",
                "Мой бэкграунд - программирование",
                "Меня интересует машинное обучение и разработка продуктов",
                "Хочу работать в IT-компании и развиваться в области ИИ"
            ]
            
            print("\n📝 Тестирование диалога с GigaChat:")
            for i, message in enumerate(test_messages, 1):
                print(f"\n{i}. Пользователь: {message}")
                response = chatbot.process_message(message, "demo_user")
                print(f"   Бот: {response[:150]}...")
                
        else:
            print("⚠️ GigaChat не инициализирован")
            
        # Показываем статус
        gigachat_status = chatbot.get_gigachat_status()
        print(f"\n📊 Статус GigaChat:")
        print(f"   Включен: {gigachat_status['enabled']}")
        print(f"   Тип: {gigachat_status['type'] or 'Нет'}")
        print(f"   Подключен: {gigachat_status['connected']}")
        
    except ImportError:
        print("❌ Модуль chatbot недоступен")
    except Exception as e:
        print(f"❌ Ошибка чат-бота: {e}")

def check_dependencies():
    """Проверяет доступность зависимостей"""
    print("📦 Проверка зависимостей...")
    
    required_modules = [
        'requests', 'beautifulsoup4', 'pandas', 'numpy', 
        'scikit-learn', 'python-telegram-bot', 'python-dotenv'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module.replace('-', '_'))
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n⚠️ Отсутствуют модули: {', '.join(missing_modules)}")
        print("   Установите: pip install -r requirements.txt")
    else:
        print("\n✅ Все зависимости доступны")

def show_oauth_instructions():
    """Показывает инструкции по настройке OAuth"""
    print("\n🔐 Инструкции по настройке GigaChat OAuth:")
    print("\n1. Получите credentials на developers.sber.ru:")
    print("   - Зарегистрируйтесь и создайте проект")
    print("   - Скопируйте Client ID и Client Secret")
    
    print("\n2. Создайте файл .env:")
    print("   GIGACHAT_CLIENT_ID=your_client_id")
    print("   GIGACHAT_CLIENT_SECRET=your_client_secret")
    
    print("\n3. Протестируйте OAuth:")
    print("   python test_oauth_gigachat.py")
    
    print("\n4. Запустите демо:")
    print("   python demo_gigachat.py")

def main():
    """Основная функция демонстрации"""
    print("🚀 Демонстрация чат-бота для помощи абитуриентам ИТМО")
    print("=" * 70)
    
    # Проверяем зависимости
    check_dependencies()
    
    # Проверяем настройки GigaChat
    client_id = os.getenv('GIGACHAT_CLIENT_ID')
    client_secret = os.getenv('GIGACHAT_CLIENT_SECRET')
    api_key = os.getenv('GIGACHAT_API_KEY')
    
    if not (client_id or api_key):
        print("\n⚠️ GigaChat не настроен")
        show_oauth_instructions()
    else:
        print(f"\n✅ GigaChat настроен")
        if client_id:
            print("   Используется OAuth аутентификация")
        else:
            print("   Используется API ключ аутентификация")
    
    # Демонстрируем компоненты
    demo_parser()
    demo_recommendations()
    demo_chatbot()
    
    print("\n" + "=" * 70)
    print("🎉 Демонстрация завершена!")
    
    print("\n📋 Для запуска чат-бота используйте:")
    print("  python chatbot.py          # Консольная версия")
    print("  python telegram_bot.py     # Telegram-бот")
    
    print("\n🧪 Для тестирования:")
    if client_id:
        print("  python test_oauth_gigachat.py     # OAuth тест")
    else:
        print("  python test_gigachat_connection.py # API ключ тест")
    
    print("\n📚 Для получения справки:")
    print("  python chatbot.py --help")

if __name__ == "__main__":
    main() 