from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database import Database

CHOOSING_GOALS = 1
ADDING_GOALS = 2


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    Database.get_or_create_user(user.id, user.username, user.first_name)

    welcome_text = f"""
👋 Привет, {user.first_name}!

Я помогу тебе ставить цели и отслеживать их выполнение.

🎯 Основной функционал:
• 📅 Ежедневная постановка целей
• ⏰ Напоминания каждые 2 часа
• ✅ Отметка выполнения
• 🔥 Система стриков
• 🎁 Награды и уровни
• 📊 Подробная статистика

Команды:
/help - Справка
/goals - Добавить цели на сегодня
/stats - Показать статистику
/settings - Настройки
"""

    keyboard = [
        [InlineKeyboardButton("📅 Добавить цели", callback_data="add_goals")],
        [InlineKeyboardButton("📊 Статистика", callback_data="show_stats")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(welcome_text, reply_markup=reply_markup)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    help_text = """
📖 СПРАВКА ПО БОТУ

🎯 Основные функции:

1️⃣ ЦЕЛИ
Ежедневно в 6:00 тебе приходит напоминание добавить цели.
• Минимум 1 цель
• Максимум 10 целей
• Можно указать категорию

2️⃣ НАПОМИНАНИЯ
Каждые 2 часа (08:00, 10:00, 12:00, 14:00, 16:00, 18:00, 20:00)
Получишь список целей и сможешь отметить выполнение.

3️⃣ ДЕЙСТВИЯ
Каждое выполненное действие = +10 XP

4️⃣ СТРИК
Если выполнишь ≥4 действий в день → стрик +1
Если < 4 → стрик обнуляется

5️⃣ НАГРАДЫ
За 7 дней подряд:
• Награда 🎁
• Новая статистика

6️⃣ УРОВНИ
100 XP = Уровень 2
250 XP = Уровень 3
И т.д.

7️⃣ БЕСПЛАТНЫЙ ПРОПУСК
1 пропуск в неделю, не сбрасывает стрик

💡 КОМАНДЫ:
/start - Главное меню
/goals - Добавить/посмотреть цели
/stats - Статистика
/settings - Настройки
/help - Эта справка
"""
    await update.message.reply_text(help_text)


async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /settings"""
    user_id = update.effective_user.id
    user = Database.get_or_create_user(user_id, update.effective_user.username, update.effective_user.first_name)

    settings_text = f"""
⚙️ ТЕКУЩИЕ НАСТРОЙКИ

🕐 Время постановки целей: {user.goal_time_hour:02d}:{user.goal_time_minute:02d}
⏲️ Интервал напоминаний: каждые {user.reminder_interval} часов
🎯 Минимум действий в день: {user.min_actions_target}
🎁 Своя награда: {user.custom_reward or 'не установлена'}
"""

    keyboard = [
        [InlineKeyboardButton("🕐 Время целей", callback_data="set_goal_time")],
        [InlineKeyboardButton("⏲️ Интервал напоминаний", callback_data="set_reminder_interval")],
        [InlineKeyboardButton("🎯 Минимум действий", callback_data="set_min_actions")],
        [InlineKeyboardButton("🎁 Установить награду", callback_data="set_reward")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(settings_text, reply_markup=reply_markup)