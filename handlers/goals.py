from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database import Database

CATEGORY_SELECTION, GOAL_INPUT = range(2)


async def add_goals_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать добавление целей"""

    keyboard = [
        [InlineKeyboardButton("❤️ Здоровье", callback_data="cat_health")],
        [InlineKeyboardButton("💰 Деньги", callback_data="cat_money")],
        [InlineKeyboardButton("📚 Обучение", callback_data="cat_learning")],
        [InlineKeyboardButton("🎯 Другое", callback_data="cat_other")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        text="Какая категория цели? (Можешь добавить несколько целей разных категорий)",
        reply_markup=reply_markup
    )

    return CATEGORY_SELECTION


async def category_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Категория выбрана"""
    query = update.callback_query
    category_map = {
        'cat_health': 'health',
        'cat_money': 'money',
        'cat_learning': 'learning',
        'cat_other': 'other'
    }

    context.user_data['current_category'] = category_map[query.data]
    context.user_data['goals'] = context.user_data.get('goals', [])
    context.user_data['categories'] = context.user_data.get('categories', [])

    await query.answer()
    await query.edit_message_text(
        text=f"Напиши цель для категории '{context.user_data['current_category']}':\n\n(Или напиши /done для завершения)"
    )

    return GOAL_INPUT


async def goal_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить текст цели"""
    user_id = update.effective_user.id
    text = update.message.text

    if text.startswith('/done'):
        if not context.user_data.get('goals'):
            await update.message.reply_text("❌ Добавь хотя бы одну цель!")
            return GOAL_INPUT

        # Сохранить цели
        Database.add_goals(
            user_id,
            context.user_data['goals'],
            context.user_data['categories']
        )

        goals_text = "✅ Цели сохранены:\n\n"
        for i, goal in enumerate(context.user_data['goals'], 1):
            goals_text += f"{i}. {goal}\n"

        await update.message.reply_text(goals_text)

        # Очистить данные
        context.user_data.clear()

        return ConversationHandler.END

    if len(context.user_data.get('goals', [])) >= 10:
        await update.message.reply_text("❌ Максимум 10 целей в день!")
        return GOAL_INPUT

    context.user_data['goals'].append(text)
    context.user_data['categories'].append(context.user_data['current_category'])

    await update.message.reply_text(
        f"✅ Цель добавлена ({len(context.user_data['goals'])}/10)\n\n"
        f"Добавь ещё цель или напиши /done"
    )

    return GOAL_INPUT


async def show_today_goals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать цели на сегодня"""
    user_id = update.effective_user.id
    goals = Database.get_today_goals(user_id)

    if not goals:
        await update.message.reply_text("📭 На сегодня целей нет. Добавь с помощью /goals")
        return

    goals_text = "📅 Твои цели на сегодня:\n\n"

    keyboard = []
    for goal in goals:
        status = "✅" if goal.completed else "❌"
        goals_text += f"{status} {goal.goal_text}\n"

        button_text = "✅ Выполнено" if not goal.completed else "↩️ Отменить"
        keyboard.append([
            InlineKeyboardButton(
                button_text,
                callback_data=f"toggle_goal_{goal.id}"
            )
        ])

    keyboard.append([InlineKeyboardButton("➕ Добавить цель", callback_data="add_goals")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(goals_text, reply_markup=reply_markup)


async def toggle_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отметить/отменить выполнение цели"""
    query = update.callback_query
    goal_id = int(query.data.split('_')[2])
    user_id = query.from_user.id

    goal = Database.mark_goal_completed(goal_id)

    if goal and goal.completed:
        Database.add_xp(user_id, 10)
        await query.answer(f"✅ Цель отмечена! +10 XP")

    await query.answer()