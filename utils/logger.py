"""
Logger setup for Crypto AI Automator
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

def setup_logger(name='crypto_ai_automator'):
    """
    Setup logger configuration
    
    Args:
        name (str): Logger name
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logs directory
    project_root = Path(__file__).parent.parent
    log_dir = project_root / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    # Log file path - SINGLE logs directory
    log_file = log_dir / 'crypto_automator.log'
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Set level
    logger.setLevel(logging.INFO)
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )
    
    # File handler with rotation
    try:
        file_handler = RotatingFileHandler(
            filename=log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not setup file logging: {e}")
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    logger.info(f"Logger initialized. Log file: {log_file}")
    return logger

def get_module_logger(module_name):
    """
    Get a logger for a specific module
    
    Args:
        module_name (str): Module name
        
    Returns:
        logging.Logger: Module-specific logger
    """
    return logging.getLogger(f'crypto_ai_automator.{module_name}')

# Initialize main logger if running directly
if __name__ == '__main__':
    logger = setup_logger()
    logger.info("Logger setup test")
    logger.warning("This is a warning")
    logger.error("This is an error")
    logger.debug("This is debug (should not appear)")
else:
    # Create default logger when imported
    logger = setup_logger()