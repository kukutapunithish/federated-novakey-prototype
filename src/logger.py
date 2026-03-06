import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime

def setup_logger(
    name: str = __name__,
    log_dir: str = "logs",
    log_level: int = logging.DEBUG,
    console: bool = True
) -> logging.Logger:
    """Configure a named logger with file + optional console output."""
    
    # Create logs directory
    log_dir_path = Path(log_dir)
    log_dir_path.mkdir(parents=True, exist_ok=True)
    
    # File name with timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = log_dir_path / f"novakey-fl_{timestamp}.log"
    
    # Create formatter
    formatter = logging.Formatter(
        "[%(asctime)s] %(name)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # File handler (rotating if needed later)
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)
    
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Avoid duplicate handlers
    if not logger.handlers:
        logger.addHandler(file_handler)
        
        if console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_handler.setLevel(logging.INFO)
            logger.addHandler(console_handler)
    
    return logger