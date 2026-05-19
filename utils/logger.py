"""统一日志管理"""

import logging
import sys
from pathlib import Path

import colorlog


def setup_logger(name: str = "api_test") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = colorlog.ColoredFormatter(
        fmt=(
            "%(log_color)s%(asctime)s.%(msecs)03d"
            " [%(levelname).1s] %(name)s"
            " %(funcName)s:%(lineno)d%(reset)s"
            "  %(message)s"
        ),
        datefmt="%H:%M:%S",
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        },
    )

    handler = colorlog.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    # 文件日志
    log_dir = Path(__file__).resolve().parent.parent / "reports" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(
        log_dir / "test.log", encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
        )
    )
    logger.addHandler(file_handler)

    return logger


logger = setup_logger()
