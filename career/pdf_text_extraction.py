
from pdfminer.high_level import extract_text

def extract_text_from_pdf(file_path):
    """
    Extracts text from a PDF file while preserving layout and formatting.
    
    Parameters:
        file_path (str): Path to the PDF file.
    
    Returns:
        str: Extracted text from the PDF.
    """
    text = extract_text(file_path)
    return text
