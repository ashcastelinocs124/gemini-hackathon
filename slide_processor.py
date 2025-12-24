import fitz  # PyMuPDF for PDF processing
import python-pptx
from pptx import Presentation
import os
from typing import List, Dict, Any
import logging

class SlideProcessor:
    """Process slides from PDF and PowerPoint files"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract text and structure from PDF slides"""
        try:
            doc = fitz.open(file_path)
            slides = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                slides.append({
                    'page_number': page_num + 1,
                    'text': text,
                    'type': 'pdf'
                })
            
            doc.close()
            return slides
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {file_path}: {str(e)}")
            return []
    
    def process_pptx(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract text and structure from PowerPoint slides"""
        try:
            prs = Presentation(file_path)
            slides = []
            
            for slide_num, slide in enumerate(prs.slides):
                slide_text = []
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        slide_text.append(shape.text)
                
                slides.append({
                    'slide_number': slide_num + 1,
                    'text': '\n'.join(slide_text),
                    'type': 'pptx'
                })
            
            return slides
            
        except Exception as e:
            self.logger.error(f"Error processing PPTX {file_path}: {str(e)}")
            return []
    
    def process_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Process either PDF or PPTX file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self.process_pdf(file_path)
        elif file_extension in ['.pptx', '.ppt']:
            return self.process_pptx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")