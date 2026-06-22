from fastapi import FastAPI, UploadFile, File
from ocr import get_invoice_total

app = FastAPI()


@app.get("/")
def home():
    return {"message": "OCR API is running"}


@app.post("/analyze-invoice")
async def analyze_invoice(file: UploadFile = File(...)):

    try:
        # 1. اقرأ الصورة
        image_bytes = await file.read()

        # 2. احفظها مؤقتًا
        image_path = "temp.jpg"
        with open(image_path, "wb") as f:
            f.write(image_bytes)

        # 3. شغّل الـ AI
        result = get_invoice_total(image_path)

        # 4. رجّع النتيجة
        return {
            "total_invoice": result.total_invoice,
            "category": result.category
        }

    except Exception as e:
        return {
            "error": str(e)
        }