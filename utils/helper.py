"""Helper utility module for DSS Rekomendasi Jalur Karier.

This module provides logging configuration and basic file system utilities.
"""

import logging
import os
from typing import Optional


def setup_logger(name: str = "dss_recommender", log_level: int = logging.INFO) -> logging.Logger:
    """Configures and returns a standard logger for the application.

    Args:
        name (str): The name of the logger. Defaults to "dss_recommender".
        log_level (int): The logging level. Defaults to logging.INFO.

    Returns:
        logging.Logger: The configured logger instance.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(log_level)
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
    return logger


# Initialize a default package logger
logger = setup_logger()


def ensure_directory_exists(directory_path: str) -> None:
    """Creates a directory if it does not already exist.

    Args:
        directory_path (str): The path to the directory.
    """
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
        logger.info("Created directory: %s", directory_path)
    else:
        logger.debug("Directory already exists: %s", directory_path)


def get_file_path(filename: str, directory: str = "datasets") -> Optional[str]:
    """Resolves and checks the existence of a file in a given directory.

    Args:
        filename (str): The name of the file.
        directory (str): The directory containing the file. Defaults to "datasets".

    Returns:
        Optional[str]: The absolute path to the file if it exists, otherwise None.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_path = os.path.join(base_dir, directory, filename)
    if os.path.exists(target_path):
        return target_path
    logger.warning("File not found: %s", target_path)
    return None


