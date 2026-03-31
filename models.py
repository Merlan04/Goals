from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL

Base = declarative_base()
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True)
    username = Column(String(100))
    first_name = Column(String(100))

    # Настройки
    goal_time_hour = Column(Integer, default=6)
    goal_time_minute = Column(Integer, default=0)
    reminder_interval = Column(Integer, default=2)  # часы
    min_actions_target = Column(Integer, default=4)

    # Статистика
    current_streak = Column(Integer, default=0)
    best_streak = Column(Integer, default=0)
    total_xp = Column(Integer, default=0)
    level = Column(Integer, default=1)

    # Пропуски
    free_skips_used = Column(Integer, default=0)
    free_skips_reset_date = Column(DateTime, default=datetime.utcnow)

    # Награды
    custom_reward = Column(Text, default="")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DailyGoal(Base):
    __tablename__ = "daily_goals"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    goal_text = Column(Text)
    category = Column(String(50), default="other")  # health, money, learning, other
    completed = Column(Boolean, default=False)
    created_date = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)


class DailyAction(Base):
    __tablename__ = "daily_actions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    action_date = Column(DateTime, default=datetime.utcnow)
    goals_done = Column(Integer, default=0)  # количество выполненных действий
    was_reminder_answered = Column(Boolean, default=False)
    skipped = Column(Boolean, default=False)  # использован бесплатный пропуск
    day_completed = Column(Boolean, default=False)  # >= MIN_ACTIONS_PER_DAY
    xp_earned = Column(Integer, default=0)


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    reminder_hour = Column(Integer)
    reminder_minute = Column(Integer, default=0)
    is_sent = Column(Boolean, default=False)
    sent_at = Column(DateTime)
    reminder_date = Column(DateTime, default=datetime.utcnow)
    was_answered = Column(Boolean, default=False)


class Reward(Base):
    __tablename__ = "rewards"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    reward_text = Column(Text)
    streak_required = Column(Integer)  # 7, 30, 100 и т.д.
    unlocked = Column(Boolean, default=False)
    unlocked_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


# Создание таблиц
Base.metadata.create_all(engine)
