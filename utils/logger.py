import logging
import os

# Папка для логов
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Конфигурация логгера
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "invite_bot.log"), encoding="utf-8"),
        logging.StreamHandler()  # вывод в консоль
    ]
)

logger = logging.getLogger(__name__)