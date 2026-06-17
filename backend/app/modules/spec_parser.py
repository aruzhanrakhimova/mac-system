import re
from typing import Optional

def parse_specification(file_bytes: bytes, filename: str = "") -> dict:
    """Parse Word document and extract procurement parameters."""
    result = {
        "purchase_id": "",
        "object_name": filename.replace(".docx", "").replace("_", " "),
        "title": filename.replace(".docx", "").replace("_", " "),
        "quantity": 1,
        "unit": "штука",
        "technical_requirements": {},
        "delivery_location": "Астана",
        "delivery_terms": "DDP",
        "payment_terms": "100% по факту поставки",
    }
    
    try:
        import io
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        
        all_text = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                all_text.append(text)
        
        full_text = "\n".join(all_text)
        
        # Extract purchase ID
        id_match = re.search(r"(?:№|#|номер закупки[:\s]+)(\d{5,10})", full_text, re.IGNORECASE)
        if id_match:
            result["purchase_id"] = id_match.group(1)
        
        # Extract object name from first meaningful heading
        for para in doc.paragraphs:
            if para.style.name.startswith("Heading") and para.text.strip():
                result["object_name"] = para.text.strip()
                result["title"] = para.text.strip()
                break
        
        if not result["object_name"] and all_text:
            result["object_name"] = all_text[0][:200]
            result["title"] = all_text[0][:200]
        
        # Extract quantity
        qty_match = re.search(r"количество[:\s]+(\d+)\s*(штук|шт|единиц|ед)?", full_text, re.IGNORECASE)
        if qty_match:
            result["quantity"] = float(qty_match.group(1))
            if qty_match.group(2):
                result["unit"] = qty_match.group(2)
        
        # Extract delivery location
        loc_match = re.search(r"(?:место поставки|адрес)[:\s]+([^\n]+)", full_text, re.IGNORECASE)
        if loc_match:
            result["delivery_location"] = loc_match.group(1).strip()[:200]
        
        # Extract payment terms
        pay_match = re.search(r"(?:условия оплаты|оплата)[:\s]+([^\n]+)", full_text, re.IGNORECASE)
        if pay_match:
            result["payment_terms"] = pay_match.group(1).strip()[:200]
        
        # Collect technical requirements
        tech_reqs = {}
        for i, text in enumerate(all_text):
            if ":" in text and len(text) < 200:
                parts = text.split(":", 1)
                if len(parts) == 2 and len(parts[0]) < 80:
                    tech_reqs[parts[0].strip()] = parts[1].strip()
        
        result["technical_requirements"] = tech_reqs if tech_reqs else {"Полный текст": full_text[:500]}
    
    except Exception as e:
        result["technical_requirements"] = {"Ошибка парсинга": str(e), "Файл": filename}
    
    return result
