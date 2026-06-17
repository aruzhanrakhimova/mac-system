import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def _header_style(ws, row, cols, text, color="1A56DB"):
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = Font(bold=True, color="FFFFFF", size=12)
    cell.fill = PatternFill("solid", fgColor=color)
    cell.alignment = Alignment(horizontal="center")
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)

def generate_excel_report(procurement: dict, suppliers: list, responses: list, analysis: dict) -> bytes:
    wb = Workbook()

    # ── Sheet 1: Summary ──────────────────────────────────────────
    ws1 = wb.active
    ws1.title = "МАЦ - Сводка"
    ws1.column_dimensions["A"].width = 30
    ws1.column_dimensions["B"].width = 50

    _header_style(ws1, 1, 2, "МАРКЕТИНГОВЫЙ АНАЛИЗ ЦЕН", "0F2340")

    info = [
        ("Предмет закупки:", procurement.get("object_name", "")),
        ("Номер закупки:", procurement.get("purchase_id", "")),
        ("Место поставки:", procurement.get("delivery_location", "")),
        ("Условия поставки:", procurement.get("delivery_terms", "")),
        ("Условия оплаты:", procurement.get("payment_terms", "")),
        ("ОКЭД:", f"{procurement.get('okved_code', '')} — {procurement.get('okved_name', '')}"),
        ("Количество поставщиков:", analysis.get("suppliers_count", 0)),
        ("Лучший поставщик:", analysis.get("best_supplier_name", "")),
        ("Экономия:", f"{analysis.get('savings_absolute', 0):,.0f} тг ({analysis.get('savings_percent', 0):.1f}%)"),
    ]
    for i, (k, v) in enumerate(info, start=3):
        ws1.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws1.cell(row=i, column=2, value=str(v))

    # ── Sheet 2: Price Comparison ─────────────────────────────────
    ws2 = wb.create_sheet("Сравнение цен")
    headers = ["Поставщик", "Город", "Цена за ед. (тг)", "Кол-во", "Сумма (тг)",
               "Доставка (тг)", "НДС (тг)", "Итого (тг)", "Разница (тг)", "Разница (%)", "Место"]

    for col, h in enumerate(headers, 1):
        c = ws2.cell(row=2, column=col, value=h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1A56DB")
        c.alignment = Alignment(horizontal="center")
        ws2.column_dimensions[get_column_letter(col)].width = 16

    _header_style(ws2, 1, len(headers), "ТАБЛИЦА СРАВНЕНИЯ ПРЕДЛОЖЕНИЙ", "0F2340")

    green = PatternFill("solid", fgColor="D1FAE5")
    yellow = PatternFill("solid", fgColor="FEF9C3")

    sup_map = {s["id"]: s for s in suppliers}

    for i, r in enumerate(analysis.get("comparison", []), start=3):
        sup = sup_map.get(r["supplier_id"], {})
        fill = green if r["rank"] == 1 else (yellow if r["rank"] == 2 else None)
        row_data = [
            r["supplier_name"], sup.get("city", ""),
            r["unit_price"], r["quantity"], r["subtotal"],
            r["delivery_cost"], r["vat_amount"], r["total"],
            r["price_difference"], r["price_difference_percent"], r["rank"],
        ]
        for col, val in enumerate(row_data, 1):
            c = ws2.cell(row=i, column=col, value=val)
            if fill:
                c.fill = fill

    # ── Sheet 3: Quality Criteria ─────────────────────────────────
    ws3 = wb.create_sheet("Качественные критерии")
    _header_style(ws3, 1, 6, "АНАЛИЗ КАЧЕСТВЕННЫХ КРИТЕРИЕВ", "0F2340")

    q_headers = ["Поставщик", "Срок поставки (дн.)", "Гарантия (лет)", "Поддержка 24/7", "Условия оплаты", "Рейтинг"]
    for col, h in enumerate(q_headers, 1):
        c = ws3.cell(row=2, column=col, value=h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1A56DB")
        ws3.column_dimensions[get_column_letter(col)].width = 22

    for i, r in enumerate(analysis.get("comparison", []), start=3):
        sup = sup_map.get(r["supplier_id"], {})
        row_data = [
            r["supplier_name"], r["delivery_days"], r["warranty_years"],
            "Да ✓" if r["support_24_7"] else "Нет",
            r.get("payment_terms", ""), sup.get("rating", ""),
        ]
        for col, val in enumerate(row_data, 1):
            ws3.cell(row=i, column=col, value=val)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
