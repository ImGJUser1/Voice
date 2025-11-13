# features/computer_vision.py
import cv2
import pytesseract
from PIL import Image
import numpy as np
import os

class ComputerVision:
    """Computer vision capabilities for image analysis"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.face_cascade = None
        self.object_detector = None
        
    def initialize(self):
        """Initialize computer vision"""
        try:
            # Initialize face detection
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            print("✅ Computer Vision initialized")
        except Exception as e:
            print(f"❌ Computer Vision initialization failed: {e}")
            
    def extract_text_from_image(self, image_path):
        """Extract text from image using OCR"""
        try:
            if not os.path.exists(image_path):
                return "Image file not found"
                
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                return "Could not load image"
                
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply OCR
            text = pytesseract.image_to_string(gray)
            
            # Clean up text
            text = ' '.join(text.split())
            
            if text:
                # Store in memory
                self.assistant.memory.add_memory(
                    content=f"Text from image: {text}",
                    memory_type="ocr_result",
                    source=image_path
                )
                return text
            else:
                return "No text found in image"
                
        except Exception as e:
            return f"Text extraction failed: {str(e)}"
            
    def detect_faces(self, image_path):
        """Detect faces in image"""
        try:
            if not self.face_cascade:
                return "Face detection not available"
                
            image = cv2.imread(image_path)
            if image is None:
                return "Could not load image"
                
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            if len(faces) > 0:
                return f"Found {len(faces)} face(s) in the image"
            else:
                return "No faces detected"
                
        except Exception as e:
            return f"Face detection failed: {str(e)}"
            
    def describe_image(self, image_path):
        """Provide basic description of image"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                return "Could not load image"
                
            # Get basic image properties
            height, width, channels = image.shape
            size_kb = os.path.getsize(image_path) / 1024
            
            # Simple color analysis
            avg_color = np.mean(image, axis=(0, 1))
            color_desc = self.get_color_description(avg_color)
            
            description = f"Image: {width}x{height} pixels, {size_kb:.1f} KB, {color_desc}"
            
            # Try to extract text
            text = self.extract_text_from_image(image_path)
            if text and len(text) > 10 and "No text" not in text:
                description += f"\nContains text: {text[:100]}..."
                
            return description
            
        except Exception as e:
            return f"Image analysis failed: {str(e)}"
            
    def get_color_description(self, color_bgr):
        """Describe dominant color in image"""
        try:
            # Convert BGR to RGB
            color_rgb = color_bgr[::-1]  # Reverse BGR to RGB
            
            # Simple color categorization
            r, g, b = color_rgb
            
            if r > 200 and g > 200 and b > 200:
                return "bright/light"
            elif r < 50 and g < 50 and b < 50:
                return "dark"
            elif r > g and r > b:
                return "reddish"
            elif g > r and g > b:
                return "greenish"
            elif b > r and b > g:
                return "bluish"
            else:
                return "mixed colors"
                
        except:
            return "various colors"
            
    def can_handle(self, command):
        """Check if this module can handle the command"""
        vision_keywords = [
            'image', 'picture', 'photo', 'text in', 'read this',
            'face', 'detect', 'analyze', 'describe', 'what\'s in this'
        ]
        return any(keyword in command for keyword in vision_keywords)
        
    def handle_command(self, command):
        """Handle computer vision commands"""
        if 'text' in command and ('image' in command or 'picture' in command):
            return "I can extract text from images. Please provide the image path."
            
        elif 'face' in command and ('detect' in command or 'find' in command):
            return "I can detect faces in images. Please provide the image path."
            
        elif 'describe' in command and ('image' in command or 'picture' in command):
            return "I can describe images. Please provide the image path."
            
        return None
        
    def process_image_file(self, image_path, action):
        """Process image file based on action"""
        if not os.path.exists(image_path):
            return "Image file not found"
            
        if action == 'text':
            return self.extract_text_from_image(image_path)
        elif action == 'faces':
            return self.detect_faces(image_path)
        elif action == 'describe':
            return self.describe_image(image_path)
        else:
            return "Unknown image processing action"
            
    def shutdown(self):
        """Cleanup on shutdown"""
        pass