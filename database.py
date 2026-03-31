from datetime import datetime, timedelta
from sqlalchemy import and_
from models import Session, User, DailyGoal, DailyAction, Reminder, Reward
from config import MIN_ACTIONS_PER_DAY, XP_PER_ACTION, XP_FOR_FULL_DAY
import pytz

tz = pytz.timezone('Europe/Moscow')


class Database:
    @staticmethod
    def get_or_create_user(user_id, username, first_name):
        session = Session()
        user = session.query(User).filter(User.user_id == user_id).first()

        if not user:
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name
            )
            session.add(user)
            session.commit()

        session.close()
        return user

    @staticmethod
    def add_goals(user_id, goals: list, categories: list = None):
        """Добавить цели на день"""
        session = Session()

        # Удалить старые цели за сегодня
        today = datetime.now(tz).date()
        session.query(DailyGoal).filter(
            and_(
                DailyGoal.user_id == user_id,
                DailyGoal.created_date >= datetime.combine(today, datetime.min.time())
            )
        ).delete()

        for i, goal in enumerate(goals):
            category = categories[i] if categories and i < len(categories) else "other"
            daily_goal = DailyGoal(
                user_id=user_id,
                goal_text=goal,
                category=category
            )
            session.add(daily_goal)

        session.commit()
        session.close()

    @staticmethod
    def get_today_goals(user_id):
        """Получить цели на сегодня"""
        session = Session()
        today = datetime.now(tz).date()

        goals = session.query(DailyGoal).filter(
            and_(
                DailyGoal.user_id == user_id,
                DailyGoal.created_date >= datetime.combine(today, datetime.min.time()),
                DailyGoal.created_date < datetime.combine(today + timedelta(days=1), datetime.min.time())
            )
        ).all()

        session.close()
        return goals

    @staticmethod
    def mark_goal_completed(goal_id):
        """Отметить цель как выполненную"""
        session = Session()
        goal = session.query(DailyGoal).filter(DailyGoal.id == goal_id).first()

        if goal:
            goal.completed = True
            goal.completed_at = datetime.now(tz)
            session.commit()

        session.close()
        return goal

    @staticmethod
    def get_today_progress(user_id):
        """Получить прогресс за сегодня"""
        session = Session()
        today = datetime.now(tz).date()

        goals = session.query(DailyGoal).filter(
            and_(
                DailyGoal.user_id == user_id,
                DailyGoal.created_date >= datetime.combine(today, datetime.min.time()),
                DailyGoal.created_date < datetime.combine(today + timedelta(days=1), datetime.min.time())
            )
        ).all()

        completed = sum(1 for g in goals if g.completed)
        total = len(goals)

        session.close()
        return completed, total

    @staticmethod
    def check_and_update_streak(user_id):
        """Проверить и обновить стрик"""
        session = Session()
        user = session.query(User).filter(User.user_id == user_id).first()

        if not user:
            session.close()
            return False

        completed, total = Database.get_today_progress(user_id)

        if completed >= MIN_ACTIONS_PER_DAY:
            user.current_streak += 1
            user.best_streak = max(user.best_streak, user.current_streak)

            # Добавить XP
            xp_gain = XP_FOR_FULL_DAY
            user.total_xp += xp_gain

            # Проверить уровень
            user.level = (user.total_xp // 100) + 1

            session.commit()
            session.close()
            return True
        else:
            user.current_streak = 0
            session.commit()
            session.close()
            return False

    @staticmethod
    def add_xp(user_id, amount):
        """Добавить XP пользователю"""
        session = Session()
        user = session.query(User).filter(User.user_id == user_id).first()

        if user:
            user.total_xp += amount
            user.level = (user.total_xp // 100) + 1
            session.commit()

        session.close()

    @staticmethod
    def get_user_stats(user_id):
        """Получить статистику пользователя"""
        session = Session()
        user = session.query(User).filter(User.user_id == user_id).first()

        if not user:
            session.close()
            return None

        # Статистика за неделю
        week_ago = datetime.now(tz) - timedelta(days=7)
        week_goals = session.query(DailyGoal).filter(
            and_(
                DailyGoal.user_id == user_id,
                DailyGoal.created_date >= week_ago
            )
        ).all()

        week_completed = sum(1 for g in week_goals if g.completed)
        week_total = len(week_goals)

        stats = {
            'current_streak': user.current_streak,
            'best_streak': user.best_streak,
            'total_xp': user.total_xp,
            'level': user.level,
            'week_completed': week_completed,
            'week_total': week_total,
            'percentage': (week_completed / week_total * 100) if week_total > 0 else 0
        }

        session.close()
        return stats

    @staticmethod
    def use_free_skip(user_id):
        """Использовать бесплатный пропуск"""
        session = Session()
        user = session.query(User).filter(User.user_id == user_id).first()

        if not user:
            session.close()
            return False

        # Проверить, сбросились ли пропуски на неделю
        if user.free_skips_reset_date < datetime.now(tz) - timedelta(days=7):
            user.free_skips_used = 0
            user.free_skips_reset_date = datetime.now(tz)

        if user.free_skips_used < 1:  # FREE_SKIPS_PER_WEEK = 1
            user.free_skips_used += 1
            session.commit()
            session.close()
            return True

        session.close()
        return False