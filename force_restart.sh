#!/bin/bash

# 🔥 Принудительный перезапуск бота
# Этот скрипт убивает ВСЕ подключения и запускает бота заново

set -e

echo "🔥 Принудительный перезапуск Startup Scout Bot"
echo ""

cd "$(dirname "$0")"

# Убиваем все процессы
echo "1️⃣ Убиваю все процессы бота..."
pkill -9 -f "python.*bot.py" 2>/dev/null || true
sleep 2

# Сбрасываем webhook
echo "2️⃣ Сбрасываю webhook..."
BOT_TOKEN=$(grep TELEGRAM_BOT_TOKEN .env | cut -d'=' -f2)
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/deleteWebhook?drop_pending_updates=true" > /dev/null
sleep 2

# Очищаем pending updates
echo "3️⃣ Очищаю pending updates..."
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getUpdates?offset=-1" > /dev/null
sleep 1

# Запускаем бота
echo "4️⃣ Запускаю бота..."
source venv/bin/activate
nohup python bot.py > bot_output.log 2>&1 &
sleep 5

# Проверяем статус
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

if tail -20 bot_output.log | grep -q "Бот запущен и готов"; then
    echo "✅ БОТ УСПЕШНО ЗАПУЩЕН!"
    echo ""
    echo "Теперь отправь боту /digest в Telegram"
else
    echo "❌ Ошибка при запуске. Смотри логи:"
    echo ""
    tail -30 bot_output.log
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"


