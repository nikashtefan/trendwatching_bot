#!/bin/bash

# 🔑 Скрипт создания .env файла с API ключами
# Этот скрипт интерактивно запросит все ключи и создаст .env файл

set -e

echo "🔑 Настройка API ключей для Startup Scout Bot"
echo ""
echo "Я задам тебе 4 вопроса и создам .env файл."
echo ""

# Проверяем существует ли уже .env
if [ -f ".env" ]; then
    echo "⚠️  Файл .env уже существует!"
    read -p "Перезаписать? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Отменено. Используй существующий .env файл."
        exit 0
    fi
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Запрашиваем Telegram Bot Token
echo "1️⃣  Telegram Bot Token"
echo "   Получен от @BotFather"
echo "   Формат: 1234567890:ABCdefGHIjklMNOpqrsTUVwxyz"
echo ""
read -p "   Введи токен: " TELEGRAM_BOT_TOKEN
echo ""

# Запрашиваем Telegram User ID
echo "2️⃣  Telegram User ID"
echo "   Получен от @userinfobot"
echo "   Формат: 123456789 (только цифры)"
echo ""
read -p "   Введи User ID: " USER_ID
echo ""

# Запрашиваем Groq API Key
echo "3️⃣  Groq API Key"
echo "   Получен на console.groq.com"
echo "   Формат: gsk_xxxxxxxxxxxxxxxxxxxxxxxx"
echo ""
read -p "   Введи Groq API Key: " GROQ_API_KEY
echo ""

# Запрашиваем Serper API Key
echo "4️⃣  Serper API Key"
echo "   Получен на serper.dev"
echo "   Формат: строка из букв и цифр"
echo ""
read -p "   Введи Serper API Key: " SERPER_API_KEY
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Создаем .env файл
cat > .env << EOF
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=$TELEGRAM_BOT_TOKEN
USER_ID=$USER_ID

# Database (SQLite by default)
DATABASE_URL=sqlite+aiosqlite:///startup_scout.db

# AI API Keys
GROQ_API_KEY=$GROQ_API_KEY

# Search API Keys
SERPER_API_KEY=$SERPER_API_KEY

# Logging
LOG_LEVEL=INFO
EOF

echo "✅ Файл .env создан успешно!"
echo ""
echo "📄 Содержимое .env:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
cat .env | sed 's/\(.*=\)\(.*\)/\1***скрыто***/g'
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🎉 Настройка завершена!"
echo ""
echo "Теперь можешь запустить бота:"
echo "  python bot.py"
echo ""




