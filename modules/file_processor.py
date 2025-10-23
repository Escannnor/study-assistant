import os
import PyPDF2
from pdf2image import convert_from_path
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import cv2
import numpy as np
from config import TESSERACT_PATH, TEMP_DIR

# Set Tesseract path
if TESSERACT_PATH and os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

class FileProcessor:
    def __init__(self):
        self.math_patterns = [
            r'\$[^$]+\$', r'\\\(.*\\\)', r'\\\[.*\\\]',
            r'[a-zA-Z]=[0-9+\-*/^()]+', r'[0-9+\-*/^=()]{5,}',
            r'(sin|cos|tan|log|ln|derivative|integral|limit|sum|prod|theorem|proof|equation)'
        ]
    
    def extract_content_from_file(self, file_path):
        """Extract content from various file types"""
        if file_path.lower().endswith('.pdf'):
            return self.process_pdf(file_path)
        elif file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
            return self.process_image(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
    
    def process_pdf(self, pdf_path):
        """Process PDF files - try text extraction first, then OCR if needed"""
        text = ""
        try:
            # Try text extraction first
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # If text extraction didn't work well, use OCR
            if len(text.strip()) < 100:
                images = convert_from_path(pdf_path)
                for i, image in enumerate(images):
                    image_path = os.path.join(TEMP_DIR, f"temp_page_{i}.png")
                    image.save(image_path, "PNG")
                    page_text = pytesseract.image_to_string(Image.open(image_path))
                    text += page_text + "\n"
                    os.remove(image_path)
                    
        except Exception as e:
            raise Exception(f"PDF processing error: {e}")
        
        return text
    
    def process_image(self, image_path):
        """Process image files using enhanced OCR"""
        try:
            # Enhanced preprocessing
            processed_image = self.enhance_image_for_ocr(image_path)
            
            # Extract text with different configurations for better results
            configs = [
                '--psm 6',  # Assume uniform block of text
                '--psm 11',  # Sparse text
                '--psm 12'   # Sparse text with OSD
            ]
            
            best_text = ""
            for config in configs:
                try:
                    text = pytesseract.image_to_string(processed_image, config=config)
                    if len(text) > len(best_text):
                        best_text = text
                except:
                    continue
            
            return best_text
            
        except Exception as e:
            raise Exception(f"Image processing error: {e}")
    
    def enhance_image_for_ocr(self, image_path):
        """Enhance image quality for better OCR results"""
        try:
            image = Image.open(image_path).convert('L')
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            
            # Remove noise
            image = image.filter(ImageFilter.MedianFilter())
            
            # Convert to numpy array for OpenCV processing
            img_array = np.array(image)
            
            # Apply adaptive thresholding
            binary = cv2.adaptiveThreshold(
                img_array, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            return Image.fromarray(binary)
            
        except Exception as e:
            # Fallback to basic processing
            return Image.open(image_path).convert('L')
    
    def detect_equations(self, text):
        """Detect mathematical equations in text - improved version"""
        import re
        
        equations = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            # More conservative equation detection
            if self.is_mathematical(line) and self.is_likely_equation(line):
                equations.append({
                    'line_number': i,
                    'content': line,
                    'confidence': self.math_confidence(line)
                })
        
        return equations
    
    def is_mathematical(self, text):
        """Check if text contains mathematical content"""
        import re
        
        if not text.strip():
            return False
        
        # Check for mathematical patterns
        math_score = 0
        for pattern in self.math_patterns:
            if re.search(pattern, text):
                math_score += 1
        
        # Check for mathematical symbols density
        math_symbols = re.findall(r'[+\-*/^=(){}[\]∑∫∂∆∇∏]', text)
        symbol_density = len(math_symbols) / max(1, len(text.split()))
        
        return math_score >= 2 or symbol_density > 0.3
    
    def is_likely_equation(self, text):
        """More conservative check for actual equations"""
        import re
        
        # Skip very short lines
        if len(text) < 5:
            return False
        
        # Skip lines that are mostly text
        word_count = len(text.split())
        math_symbol_count = len(re.findall(r'[+\-*/^=(){}[\]∑∫∂∆∇∏]', text))
        
        # Require reasonable math symbol density
        if math_symbol_count == 0:
            return False
            
        symbol_density = math_symbol_count / len(text)
        if symbol_density < 0.1:  # At least 10% math symbols
            return False
        
        # Check for common non-equation patterns
        non_equation_patterns = [
            r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*$',  # Title case lines
            r'^[0-9\.\s]+$',  # Just numbers and dots (page numbers)
            r'^[A-Z\s]+$',  # All caps (headings)
        ]
        
        for pattern in non_equation_patterns:
            if re.match(pattern, text):
                return False
        
        return True
    
    def math_confidence(self, text):
        """Calculate confidence that text is mathematical - improved"""
        import re
        
        math_symbols = re.findall(r'[+\-*/^=(){}[\]∑∫∂∆∇∏]', text)
        symbol_ratio = len(math_symbols) / max(1, len(text))
        
        pattern_matches = sum(1 for pattern in self.math_patterns if re.search(pattern, text))
        
        # More conservative confidence calculation
        confidence = min(1.0, (symbol_ratio * 3 + pattern_matches * 0.2))
        
        # Penalize text-heavy content
        word_count = len(text.split())
        if word_count > 10:  # Very text-heavy lines are less likely to be equations
            confidence *= 0.5
        
        return confidence