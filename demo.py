#!/usr/bin/env python3
"""
Демонстрационный скрипт для чат-бота ИТМО
Показывает основные возможности системы
"""

import json
import sys
from pathlib import Path

def demo_parser():
    """Демонстрация работы парсера"""
    print("🔍 Демонстрация парсера ИТМО...")
    
    try:
        from parser import ITMOParser
        
        parser = ITMOParser()
        print("✅ Парсер создан успешно")
        
        # Парсим одну программу для демонстрации
        print("\n📡 Парсинг программы AI...")
        ai_data = parser.parse_program_page("https://abit.itmo.ru/program/master/ai")
        
        if ai_data:
            print("✅ Данные успешно получены")
            print(f"📚 Найдено дисциплин: {len(ai_data.get('curriculum', []))}")
            print(f"📝 Описание: {len(ai_data.get('description', ''))} символов")
        else:
            print("❌ Не удалось получить данные")
            
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        print("Убедитесь, что установлены все зависимости")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def demo_recommendations():
    """Демонстрация рекомендательной системы"""
    print("\n🎯 Демонстрация рекомендательной системы...")
    
    try:
        # Создаем тестовые данные
        test_data = {
            'ai': {
                'curriculum': [
                    {'name': 'Машинное обучение', 'type': 'обязательная', 'semester': '1', 'credits': '6'},
                    {'name': 'Глубокое обучение', 'type': 'обязательная', 'semester': '2', 'credits': '6'},
                    {'name': 'Анализ данных', 'type': 'по выбору', 'semester': '1', 'credits': '4'},
                    {'name': 'Компьютерное зрение', 'type': 'по выбору', 'semester': '2', 'credits': '4'}
                ],
                'description': 'Программа по искусственному интеллекту и машинному обучению'
            },
            'ai_product': {
                'curriculum': [
                    {'name': 'Разработка продуктов', 'type': 'обязательная', 'semester': '1', 'credits': '6'},
                    {'name': 'UX/UI дизайн', 'type': 'обязательная', 'semester': '1', 'credits': '4'},
                    {'name': 'Аналитика продуктов', 'type': 'по выбору', 'semester': '2', 'credits': '4'},
                    {'name': 'Метрики и KPI', 'type': 'по выбору', 'semester': '2', 'credits': '3'}
                ],
                'description': 'Программа по разработке продуктов на базе ИИ'
            }
        }
        
        from recommendations import RecommendationEngine
        
        engine = RecommendationEngine(test_data)
        print("✅ Рекомендательная система создана")
        
        # Тестируем рекомендации
        background = "программирование, математика"
        interests = ["машинное обучение", "разработка"]
        goals = ["исследование", "работа в IT"]
        
        print(f"\n📊 Тестовые данные:")
        print(f"Бэкграунд: {background}")
        print(f"Интересы: {', '.join(interests)}")
        print(f"Цели: {', '.join(goals)}")
        
        # Рекомендация программы
        program_rec = engine.get_program_recommendation(background, interests, goals)
        print(f"\n🏆 Рекомендуемая программа: {program_rec['recommended_program']}")
        print(f"Объяснение:\n{program_rec['explanation']}")
        
        # Рекомендации дисциплин
        discipline_recs = engine.recommend_disciplines(background, interests)
        print(f"\n🎯 Рекомендуемые дисциплины:")
        for i, rec in enumerate(discipline_recs[:3], 1):
            print(f"{i}. {rec['name']} (релевантность: {rec['relevance_score']})")
            
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def demo_chatbot():
    """Демонстрация работы чат-бота"""
    print("\n🤖 Демонстрация чат-бота...")
    
    try:
        from chatbot import ITMOChatbot
        
        # Создаем бота с тестовыми данными
        chatbot = ITMOChatbot()
        print("✅ Чат-бот создан")
        
        # Тестируем диалог
        test_messages = [
            "привет",
            "программирование, математика",
            "машинное обучение, анализ данных",
            "исследование, работа в IT",
            "1"
        ]
        
        print("\n💬 Тестовый диалог:")
        user_id = "demo_user"
        
        for i, message in enumerate(test_messages, 1):
            print(f"\n👤 Сообщение {i}: {message}")
            response = chatbot.process_message(message, user_id)
            print(f"🤖 Ответ: {response[:100]}...")
            
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def check_dependencies():
    """Проверка зависимостей"""
    print("🔧 Проверка зависимостей...")
    
    required_packages = [
        'requests', 'beautifulsoup4', 'pandas', 'numpy', 
        'scikit-learn', 'python-telegram-bot', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Отсутствуют пакеты: {', '.join(missing_packages)}")
        print("Установите их командой: pip install -r requirements.txt")
    else:
        print("\n✅ Все зависимости установлены")

def main():
    """Главная функция демонстрации"""
    print("🚀 Демонстрация чат-бота для помощи абитуриентам ИТМО")
    print("=" * 60)
    
    # Проверяем зависимости
    check_dependencies()
    
    # Демонстрируем компоненты
    demo_parser()
    demo_recommendations()
    demo_chatbot()
    
    print("\n" + "=" * 60)
    print("🎉 Демонстрация завершена!")
    print("\nДля запуска чат-бота используйте:")
    print("  python chatbot.py          # Консольная версия")
    print("  python telegram_bot.py     # Telegram-бот")
    print("\nДля получения справки:")
    print("  python chatbot.py --help")

if __name__ == "__main__":
    main() 