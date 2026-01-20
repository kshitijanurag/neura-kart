import logging
import sys
from datetime import datetime
from colorama import Fore, Back, Style, init

init(autoreset=True)


class Formatter(logging.Formatter):
    colors = {
        logging.DEBUG: Fore.GREEN,
        logging.INFO: Fore.BLUE,
        logging.WARNING: Fore.YELLOW,
        logging.ERROR: Fore.RED,
        logging.CRITICAL: Back.RED,
    }

    def formatTime(self, record):
        date = datetime.fromtimestamp(record.created)
        formatted = date.strftime("%d %A, %I:%M:%S %p")
        return formatted.lstrip("0")

    def format(self, record):
        level_color = self.colors.get(record.levelno, Fore.WHITE)
        colored_level = f"{level_color}{record.levelname}{Style.RESET_ALL}"

        timestamp = self.formatTime(record)
        colored_date = f"{Fore.BLUE}{timestamp}{Style.RESET_ALL}"

        return f"[{colored_date}] {colored_level} {record.getMessage()}"


def create_logger(name="Logger", level=logging.DEBUG):
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        handler.setFormatter(Formatter())
        logger.addHandler(handler)

    return logger
