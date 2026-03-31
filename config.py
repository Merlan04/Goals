import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
BOT_TOKEN = os.getenv("BOT_TOKEN", "your_token_here")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///goals_bot.db"
)

# Settings
DAILY_GOAL_TIME = (6, 0)  # часы, минуты
REMINDER_TIMES = [8, 10, 12, 14, 16, 18, 20]  # часы
MIN_ACTIONS_PER_DAY = 4
MAX_GOALS_PER_DAY = 10
FREE_SKIPS_PER_WEEK = 1
XP_PER_ACTION = 10
XP_FOR_FULL_DAY = 50

# Timezone
TIMEZONE = "Europe/Moscow"