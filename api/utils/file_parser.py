import io
import docx
from PyPDF2 import PdfReader

# Функция получения кол-ва страниц в документе
def get_pages_count(file_content: bytes, filename: str) -> int:
    ext = filename.split(".")[-1].lower()

    try:
        if ext == "pdf":
            reader = PdfReader(io.BytesIO(file_content))
            return len(reader.pages)

        elif ext == "docx":
            doc = docx.Document(io.BytesIO(file_content))
            paragraphs = len(doc.paragraphs)
            return max(1, paragraphs // 30 + (1 if paragraphs % 30 > 0 else 0))

        else:
            return 1

    except Exception as e:
        print(f"Ошибка при чтении файла {filename}: {e}")
        return 1