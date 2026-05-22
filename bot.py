import asyncio
import random
from datetime import datetime
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler

# ============================================
# НАСТРОЙКИ (ЗАМЕНИ НА СВОИ!)
# ============================================
BOT_TOKEN = "8803348727:AAEUwCWP8HcH1pbbT9fLXzPi190NWaJh7aU"
CHAT_ID = "8108563824"  # Твой Telegram ID (куда отправлять сообщения и логи)
MAIN_WEBAPP_LINK = "https://outs1d3333.github.io/index.html/"

# ============================================
# ФЛАГ ДЛЯ ОСТАНОВКИ РАССЫЛКИ
# ============================================
running = False

# ============================================
# СПИСОК СООБЩЕНИЙ (10 штук)
# ============================================
MESSAGES = [
    "🎡 *ТВОЙ ШАНС НА КРУПНЫЙ ПРИЗ* 🎡\n\nКаждые 5–9 круток рулетки выпадает iPhone или крупная сумма денег. Попробуй удачу!",
    "💰 *ДЖЕКПОТ МОЖЕТ БЫТЬ ТВОИМ* 💰\n\nУчаствуй в розыгрыше реальных призов: iPhone, MacBook, Tesla, квартира и миллион рублей.",
    "🎁 *В РУЛЕТКУ ДОБАВЛЕНЫ ПОДАРКИ* 🎁\n\niPhone, MacBook, Apple Watch, Tesla, квартира, джекпот. Крути и выигрывай!",
    "💎 *РЕАЛЬНЫЕ ВЫИГРЫШИ КАЖДЫЙ ДЕНЬ* 💎\n\nТысячи пользователей уже получили призы. Следующий можешь быть ты.",
    "⚡ *ВЫСОКИЙ ШАНС НА ВЫИГРЫШ* ⚡\n\nСпециальный период: вероятность крупного приза увеличена. Не пропусти!",
    "🏆 *ЛЕГЕНДАРНЫЕ ПРИЗЫ ЖДУТ* 🏆\n\nЗабери iPhone 16 Pro, MacBook M4, Apple Watch Ultra 2 или Tesla Model 3.",
    "⌚ *APPLE WATCH ULTRA 2 В РОЗЫГРЫШЕ* ⌚\n\nСтильные часы ждут владельца. Всего 50 рублей за крутку.",
    "💻 *MACBOOK PRO M4 – ТВОЙ ПОТЕНЦИАЛЬНЫЙ ПРИЗ* 💻\n\nВыполняй задания, крути рулетку и забирай ноутбук.",
    "🚗 *TESLA MODEL 3 РАЗЫГРЫВАЕТСЯ* 🚗\n\nЭлектромобиль может стать твоим. Просто покрути рулетку.",
    "🏠 *КВАРТИРА В МОСКВЕ* 🏠\n\nГлавный приз для самого удачливого. А вдруг это ты?"
]

# ============================================
# КЛАВИАТУРА С ОДНОЙ КНОПКОЙ (синяя ссылка)
# ============================================
def get_keyboard():
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 ЗАБРАТЬ ПРИЗ 🎁", url=MAIN_WEBAPP_LINK)]
    ])
    return keyboard

# ============================================
# ОТПРАВКА ЛОГА (в личку админу)
# ============================================
async def send_log(bot, event_type, details):
    try:
        log_text = f"📋 *ЛОГ СОБЫТИЯ*\n━━━━━━━━━━━━━━━━━━━━\n📌 *Тип:* {event_type}\n🕐 *Время:* {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n📝 *Детали:* {details}"
        await bot.send_message(chat_id=CHAT_ID, text=log_text, parse_mode="Markdown")
    except Exception as e:
        print(f"Ошибка отправки лога: {e}")

# ============================================
# КОМАНДА /start
# ============================================
async def start(update, context):
    global running
    user = update.effective_user
    user_name = user.first_name or "Пользователь"
    user_username = f"@{user.username}" if user.username else "нет username"
    user_id = user.id

    # Отправляем приветствие пользователю
    await update.message.reply_text(
        f"🎲 *БОНУСНЫЙ РОЗЫГРЫШ ЗАПУЩЕН* 🎲\n\nПривет, {user_name}! Я буду присылать тебе сообщения с шансом на крупный выигрыш. Следи за уведомлениями!",
        reply_markup=get_keyboard(),
        parse_mode="Markdown"
    )

    # Логируем запуск рассылки админу
    await send_log(context.bot, "🟢 ЗАПУСК РАССЫЛКИ",
                   f"👤 *Имя:* {user_name}\n🆔 *ID:* `{user_id}`\n📛 *Юзернейм:* {user_username}")

    # Активируем рассылку
    running = True
    # Запускаем фоновую задачу (цикл)
    asyncio.create_task(send_loop(context.bot))

# ============================================
# КОМАНДА /stop
# ============================================
async def stop(update, context):
    global running
    user = update.effective_user
    user_name = user.first_name or "Пользователь"
    user_username = f"@{user.username}" if user.username else "нет username"
    user_id = user.id

    running = False
    await update.message.reply_text("⏹️ Рассылка остановлена. Больше сообщений не будет.")

    # Логируем остановку админу
    await send_log(context.bot, "🔴 ОСТАНОВКА РАССЫЛКИ",
                   f"👤 *Имя:* {user_name}\n🆔 *ID:* `{user_id}`\n📛 *Юзернейм:* {user_username}")

# ============================================
# ЦИКЛ РАССЫЛКИ (1 сообщение в час)
# ============================================
async def send_loop(bot):
    global running
    while running:
        # Выбираем случайное сообщение
        msg_text = random.choice(MESSAGES)
        # Добавляем призыв в конце
        full_text = f"{msg_text}\n\n👇 *Нажми на кнопку, чтобы забрать свой приз!*"
        try:
            await bot.send_message(
                chat_id=CHAT_ID,
                text=full_text,
                reply_markup=get_keyboard(),
                parse_mode="Markdown",
                disable_web_page_preview=True
            )
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Отправлено сообщение")
        except Exception as e:
            print(f"Ошибка отправки: {e}")
        # Ждём 1 час (3600 секунд)
        await asyncio.sleep(3600)

# ============================================
# ЗАПУСК БОТА
# ============================================
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop))
    print("🚀 Бот запущен. Рассылка не активна до команды /start")
    app.run_polling()

if __name__ == "__main__":
    main()