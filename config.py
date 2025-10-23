import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# File paths
INPUT_DIR = "input_files"
TEMP_DIR = "temp"
OUTPUT_DIR = "output"
LOG_DIR = "logs"

# Tesseract path
TESSERACT_PATH = os.getenv("TESSERACT_PATH")

# Processing settings
MAX_FILE_SIZE_MB = 10
SUPPORTED_EXTENSIONS = ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']