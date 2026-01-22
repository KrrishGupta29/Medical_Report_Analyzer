import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io

def extract_text_from_file(file_bytes: bytes,filename: str)-> str:
    text=""
    if filename.endswith(".pdf"):
        pages=convert_from_bytes(file_bytes)
        for page in pages:
            text+=pytesseract.image_to_string(page)
    else:
        image=  Image.open(io.BytesIO(file_bytes))
        text= pytesseract.image_to_string(image)
    return text.strip()