import logging
import os
from datetime import datetime

class Logger:
    def __init__(self, name, log_level: int = logging.INFO, log_dir: str = 'logs', log_file="log.log"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)

        os.makedirs(log_dir, exist_ok=True)

        if not log_file:
            log_file = os.path.join(log_dir, f"{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.log")
        else:
            log_file = os.path.join(log_dir, log_file)
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

        # File Handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)


        # Stream Handler
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)

        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(stream_handler)
    
    def get_logger(self):
        return self.logger