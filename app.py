from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
import easyocr, fitz
from PIL import Image
import numpy as np
import io
import base64
from utils.data_extraction import *

app = FastAPI()
reader = easyocr.Reader(['en'], gpu=False)

class Base64Input(BaseModel):
    file_base64: str
    filename: str
    
@app.post("/convert-into-text")
async def ocr_base64(data: Base64Input):
    try:
        file_bytes = base64.b64decode(data.file_base64)
        text = ""

        if data.filename.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
            # Handle image
            image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
            result = reader.readtext(np.array(image), detail=0)
            text += " ".join(result)

        elif data.filename.lower().endswith(".pdf"):
            # Handle PDF
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page in doc:
                page_text = page.get_text()
                if page_text.strip():  # PDF has embedded text
                    text += page_text
                else:  # scanned PDF → OCR
                    pix = page.get_pixmap(dpi=200)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    ocr_lines = reader.readtext(np.array(img), detail=0)
                    text += " ".join(ocr_lines)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        license_details = extract_license_info(text)
        return {
            "text": text,
            "extracted_fields": license_details
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
