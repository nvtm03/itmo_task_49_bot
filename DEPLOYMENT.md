# 🚀 Инструкции по развертыванию чат-бота ИТМО

## 📋 Предварительные требования

- Python 3.8 или выше
- pip (менеджер пакетов Python)
- Доступ к интернету для парсинга сайтов
- Telegram аккаунт (для Telegram-бота)

## 🔧 Пошаговая установка

### 1. Клонирование проекта

```bash
git clone <repository-url>
cd itmo-chatbot
```

### 2. Создание виртуального окружения

```bash
# Создание виртуального окружения
python -m venv venv

# Активация в Windows
venv\Scripts\activate

# Активация в macOS/Linux
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка Telegram-бота

#### 4.1 Создание бота

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям:
   - Введите имя бота (например, "ИТМО Помощник")
   - Введите username бота (например, "itmo_helper_bot")
4. Сохраните полученный токен

#### 4.2 Настройка переменных окружения

```bash
# Создайте файл .env
cp env_example.txt .env

# Отредактируйте файл .env
nano .env  # или любой текстовый редактор
```

Вставьте ваш токен:
```
TELEGRAM_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

## 🚀 Запуск системы

### Вариант 1: Консольная версия

```bash
python chatbot.py
```

**Преимущества:**
- Простота запуска
- Не требует настройки Telegram
- Подходит для тестирования

**Использование:**
1. Запустите скрипт
2. Следуйте инструкциям в консоли
3. Введите "выход" для завершения

### Вариант 2: Telegram-бот

```bash
python telegram_bot.py
```

**Преимущества:**
- Удобный интерфейс
- Доступ с любого устройства
- Возможность использования несколькими пользователями

**Использование:**
1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Следуйте инструкциям бота

## 🧪 Тестирование

### Запуск демонстрации

```bash
python demo.py
```

Этот скрипт проверит:
- Установку зависимостей
- Работу парсера
- Рекомендательную систему
- Основной чат-бот

### Ручное тестирование

```bash
# Тест парсера
python -c "from parser import ITMOParser; p = ITMOParser(); print('Парсер работает')"

# Тест рекомендаций
python -c "from recommendations import RecommendationEngine; print('Рекомендации работают')"

# Тест чат-бота
python -c "from chatbot import ITMOChatbot; print('Чат-бот работает')"
```

## 🔍 Мониторинг и логи

### Включение логирования

```python
import logging
logging.basicConfig(level=logging.INFO)
```

### Проверка состояния

```bash
# Проверка процессов
ps aux | grep python

# Проверка логов (если настроены)
tail -f bot.log
```

## 🐳 Docker развертывание (опционально)

### Создание Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "telegram_bot.py"]
```

### Сборка и запуск

```bash
docker build -t itmo-chatbot .
docker run -d --name itmo-bot --env-file .env itmo-chatbot
```

## ☁️ Развертывание в облаке

### Heroku

1. Создайте `Procfile`:
```
worker: python telegram_bot.py
```

2. Создайте `runtime.txt`:
```
python-3.9.16
```

3. Разверните:
```bash
heroku create your-app-name
heroku config:set TELEGRAM_TOKEN=your_token
git push heroku main
```

### Google Cloud Platform

1. Создайте `app.yaml`:
```yaml
runtime: python39
entrypoint: python telegram_bot.py
```

2. Разверните:
```bash
gcloud app deploy
```

## 🔒 Безопасность

### Рекомендации

- Не публикуйте токен бота в открытом доступе
- Используйте HTTPS для веб-версии
- Ограничьте доступ к API
- Регулярно обновляйте зависимости

### Переменные окружения

```bash
# .env файл должен содержать
TELEGRAM_TOKEN=your_secret_token
DEBUG=False
LOG_LEVEL=INFO
```

## 📊 Производительность

### Оптимизация

- Кэширование данных программ
- Асинхронная обработка запросов
- Ограничение размера ответов
- Мониторинг использования памяти

### Мониторинг

```bash
# Проверка использования памяти
ps aux | grep python | grep telegram_bot

# Проверка логов
tail -f /var/log/telegram_bot.log
```

## 🚨 Устранение неполадок

### Частые проблемы

1. **Ошибка импорта модулей**
   ```bash
   pip install -r requirements.txt
   ```

2. **Неверный токен Telegram**
   - Проверьте файл .env
   - Убедитесь в правильности токена

3. **Ошибки парсинга**
   - Проверьте доступность сайтов ИТМО
   - Обновите User-Agent в parser.py

4. **Проблемы с зависимостями**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt --force-reinstall
   ```

### Логи ошибок

```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 📞 Поддержка

### Полезные команды

```bash
# Проверка версии Python
python --version

# Проверка установленных пакетов
pip list

# Проверка зависимостей
pip check

# Обновление пакетов
pip install --upgrade -r requirements.txt
```

### Контакты

При возникновении проблем:
1. Проверьте логи ошибок
2. Убедитесь в корректности настройки
3. Проверьте документацию
4. Создайте issue в репозитории

---

**Успешного развертывания! 🚀** 