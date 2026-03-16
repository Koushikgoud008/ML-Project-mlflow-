import logging
import os
from datetime import datetime

# Create a naming convention for the log file based on the current time
LOG_FILE = f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"

# Define the path for the 'logs' folder
logs_dir = os.path.join(os.getcwd(), "logs")

# Make the directory if it doesn't exist
os.makedirs(logs_dir, exist_ok=True)

# Combine the folder path and the file name
LOG_FILE_PATH = os.path.join(logs_dir, LOG_FILE)

# Configure the logging setup
logging.basicConfig(
    filename=LOG_FILE_PATH,
    format="[ %(asctime)s ] %(lineno)d %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

if __name__ == "__main__":
    logging.info("Logging has started successfully.")