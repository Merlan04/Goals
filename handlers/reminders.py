from telegram.ext import Application, ContextTypes
from datetime import datetime, timedelta
import pytz
from database import Database
from config import REMINDER_TIMES

tz = pytz.timezone('Europe/Moscow')


async def send_daily_goal_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Отправить напоминание о постановке целей (6:00)"""
    # Получить всех пользователей
    # В реальном приложении нужно хранить список пользователей
    users = Database.get_all_users()

    for user in users:
        try:
            await context.bot.send_message(
                chat_id=user.user_id,
                text="📅 Время постановить цели на сегодня!\n\nНапиши /goals"
            )
        except Exception as e:
            print(f"Ошибка отправки сообщения пользователю {user.user_id}: {e}")


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    """Отправить напоминание о целях (каждые 2 часа)"""
    users = Database.get_all_users()

    for user in users:
        goals = Database.get_today_goals(user.user_id)

        if not goals:
            continue

        completed, total = Database.get_today_progress(user.user_id)

        reminder_text = f"""
⏰ НАПОМИНАНИЕ ({datetime.now(tz).strftime('%H:%M')})

Твои цели на сегодня:

"""

        keyboard = []
        for i, goal in enumerate(goals, 1):
            status = "✅" if goal.completed else "⬜"
            reminder_text += f"{i}. {status} {goal.goal_text}\n"

            if not goal.completed:
                keyboard.append([
                    InlineKeyboardButton(
                        f"✅ {i}",
                        callback_data=f"quick_complete_{goal.id}"
                    )
                ])

        reminder_text += f"\n📊 Прогресс: {completed}/{total}"

        try:
            from telegram import InlineKeyboardMarkup
            reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None

            await context.bot.send_message(
                chat_id=user.user_id,
                text=reminder_text,
                reply_markup=reply_markup
            )
        except Exception as e:
            print(f"Ошибка отправки напоминания пользователю {user.user_id}: {e}")


async def check_daily_completion(context: ContextTypes.DEFAULT_TYPE):
    """Проверить выполнение дня (в 23:59)"""
    users = Database.get_all_users()

    for user in users:
        completed, total = Database.get_today_progress(user.user_id)

        if completed >= 4:  # MIN_ACTIONS_PER_DAY
            await context.bot.send_message(
                chat_id=user.user_id,
                text=f"""
🔥 ДЕНЬ ВЫПОЛНЕН!

✅ Ты выполнил {completed} действий

🏆 Стрик: {user.current_streak + 1} дней!
⭐ XP: +50
"""
            )
        else:
            await context.bot.send_message(
                chat_id=user.user_id,
                text=f"""
❌ ДЕНЬ НЕ ВЫПОЛНЕН

Ты выполнил только {completed}/4 действий

💪 Завтра сильнее! Стрик обнулен.
"""
            )

        Database.check_and_update_streak(user.user_id)