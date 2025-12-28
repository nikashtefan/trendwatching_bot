#!/bin/bash

# 🚀 Скрипт автоматической установки Startup Scout Bot
# Этот скрипт установит все зависимости и настроит окружение

set -e  # Остановка при ошибке

echo "🚀 Начинаем установку Startup Scout Bot..."
echo ""

# Определяем директорию скрипта
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "📁 Рабочая директория: $SCRIPT_DIR"
echo ""

# Проверяем Python
echo "🐍 Проверяем Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден. Установи Python 3.9+ и попробуй снова."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python версия: $PYTHON_VERSION"
echo ""

# Создаем виртуальное окружение
echo "📦 Создаем виртуальное окружение..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Виртуальное окружение создано"
else
    echo "ℹ️  Виртуальное окружение уже существует"
fi
echo ""

# Активируем виртуальное окружение
echo "🔌 Активируем виртуальное окружение..."
source venv/bin/activate
echo "✅ Виртуальное окружение активировано"
echo ""

# Обновляем pip
echo "⬆️  Обновляем pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✅ pip обновлен"
echo ""

# Устанавливаем зависимости
echo "📚 Устанавливаем зависимости..."
echo "   Это может занять 1-2 минуты..."
pip install -r requirements.txt
echo "✅ Все зависимости установлены"
echo ""

# Создаем необходимые директории
echo "📂 Создаем директории..."
mkdir -p data
mkdir -p logs
echo "✅ Директории созданы"
echo ""

echo "✅ Установка завершена успешно!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Следующий шаг: Настройка .env файла"
echo ""
echo "Я сейчас создам .env файл с твоими API ключами."
echo "Приготовь:"
echo "  1. Telegram Bot Token"
echo "  2. Telegram User ID"
echo "  3. Groq API Key"
echo "  4. Serper API Key"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"




