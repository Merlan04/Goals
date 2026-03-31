from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters
)
from telegram import Update
import logging
from datetime import time
import pytz

from config import BOT_TOKEN, DAILY_GOAL_TIME, REMINDER_TIMES
from handlers import user_commands, goals, reminders
from database import Database

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Главная функция"""

    # Создать приложение
    app = Application.builder().token(BOT_TOKEN).build()

    # Диалоговый обработчик для добавления целей
    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(goals.add_goals_start, pattern="add_goals")
        ],
        states={
            goals.CATEGORY_SELECTION: [
                CallbackQueryHandler(goals.category_selected, pattern="^cat_")
            ],
            goals.GOAL_INPUT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, goals.goal_input)
            ],
        },
        fallbacks=[],
    )

    # Обработчики команд
    app.add_handler(CommandHandler("start", user_commands.start))
    app.add_handler(CommandHandler("help", user_commands.help_command))
    app.add_handler(CommandHandler("settings", user_commands.settings))
    app.add_handler(CommandHandler("goals", goals.show_today_goals))
    app.add_handler(CommandHandler("stats", lambda u, c: show_stats(u, c)))

    # Диалоговый обработчик
    app.add_handler(conv_handler)

    # Обработчики кнопок
    app.add_handler(CallbackQueryHandler(goals.toggle_goal, pattern="^toggle_goal_"))

    # Джобы для напоминаний
    job_queue = app.job_queue

    # Ежедневное напоминание о целях (6:00)
    tz = pytz.timezone('Europe/Moscow')
    job_queue.run_daily(
        reminders.send_daily_goal_reminder,
        time(DAILY_GOAL_TIME[0], DAILY_GOAL_TIME[1]),
        tzinfo=tz
    )

    # Напоминания каждые 2 часа
    for hour in REMINDER_TIMES:
        job_queue.run_daily(
            reminders.send_reminder,
            time(hour, 0),
            tzinfo=tz
        )

    # Проверка выполнения дня (23:59)
    job_queue.run_daily(
        reminders.check_daily_completion,
        time(23, 59),
        tzinfo=tz
    )

    # Запуск бота
    logger.info("🚀 Бот запущен!")
    app.run_polling()


async def show_stats(update: Update, context):
    """Показать статистику"""
    user_id = update.effective_user.id
    stats = Database.get_user_stats(user_id)

    if not stats:
        await update.message.reply_text("📭 Нет данных")
        return

    stats_text = f"""
📊 ТВОЯ СТАТИСТИКА

🔥 Текущий стрик: {stats['current_streak']} дней
🏆 Лучший стрик: {stats['best_streak']} дней
⭐ Всего XP: {stats['total_xp']}
📈 Уровень: {stats['level']}

📈 НЕДЕЛЯ:
✅ Выполнено: {stats['week_completed']}/{stats['week_total']}
📊 Процент: {stats['percentage']:.1f}%
"""

    await update.message.reply_text(stats_text)


if __name__ == "__main__":
    main()