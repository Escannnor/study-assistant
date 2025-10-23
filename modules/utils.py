import os
import logging
from datetime import datetime
from config import INPUT_DIR, OUTPUT_DIR, TEMP_DIR, LOG_DIR, SUPPORTED_EXTENSIONS

def setup_logging():
    """Set up logging configuration"""
    ensure_directories()
    
    log_file = os.path.join(LOG_DIR, f"study_assistant_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def ensure_directories():
    """Create necessary directories if they don't exist"""
    for directory in [INPUT_DIR, OUTPUT_DIR, TEMP_DIR, LOG_DIR]:
        if not os.path.exists(directory):
            os.makedirs(directory)

def get_input_files():
    """Get list of supported files in the input directory"""
    ensure_directories()
    files = []
    
    for file in os.listdir(INPUT_DIR):
        file_path = os.path.join(INPUT_DIR, file)
        if (os.path.isfile(file_path) and 
            any(file.lower().endswith(ext) for ext in SUPPORTED_EXTENSIONS)):
            files.append(file_path)
    
    return files

def select_files_to_process(all_files):
    """Let user select which files to process"""
    if not all_files:
        return []
    
    print("\n📁 Files found in input folder:")
    for i, file_path in enumerate(all_files, 1):
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path) / 1024  # KB
        print(f"{i}. {file_name} ({file_size:.1f} KB)")
    
    print(f"{len(all_files) + 1}. Process all files")
    print(f"{len(all_files) + 2}. Cancel")
    
    while True:
        try:
            choice = input("\nSelect files to process (comma-separated numbers, or 'all'): ").strip()
            
            if choice.lower() == 'all':
                return all_files
            
            choices = [int(c.strip()) for c in choice.split(',')]
            
            selected_files = []
            for c in choices:
                if 1 <= c <= len(all_files):
                    selected_files.append(all_files[c-1])
                elif c == len(all_files) + 1:
                    return all_files
                elif c == len(all_files) + 2:
                    return []
                else:
                    print(f"Invalid choice: {c}")
            
            if selected_files:
                return selected_files
            else:
                print("No valid files selected. Please try again.")
                
        except ValueError:
            print("Please enter valid numbers separated by commas.")
        except Exception as e:
            print(f"Error: {e}")

def clean_temp_directory():
    """Clean up temporary files"""
    ensure_directories()
    for file in os.listdir(TEMP_DIR):
        file_path = os.path.join(TEMP_DIR, file)
        try:
            os.remove(file_path)
        except:
            pass

def save_results(results, filename=None):
    """Save processing results to JSON file"""
    import json
    ensure_directories()
    
    if filename is None:
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    output_path = os.path.join(OUTPUT_DIR, filename)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    return output_path