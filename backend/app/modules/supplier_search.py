import random

SUPPLIERS_DB = {
    "IT-infrastructure": [
        {"name": "ТОО «ALSI»", "bin": "040540009407", "city": "Алматы", "phone": "+7 (727) 355-09-99", "email": "sales@alsi.kz", "rating": 4.8, "source": "goszakup"},
        {"name": "ТОО «Comportal»", "bin": "060640002893", "city": "Астана", "phone": "+7 (7172) 555-77-88", "email": "procurement@comportal.kz", "rating": 4.5, "source": "profit"},
        {"name": "ТОО «Amat-group»", "bin": "120840018432", "city": "Алматы", "phone": "+7 (727) 260-90-90", "email": "info@amat.kz", "rating": 4.2, "source": "goszakup"},
        {"name": "ТОО «DataLine Kazakhstan»", "bin": "071240034521", "city": "Астана", "phone": "+7 (7172) 44-55-66", "email": "sales@dataline.kz", "rating": 4.6, "source": "zerde"},
        {"name": "ТОО «Zerde Technologies»", "bin": "090340056712", "city": "Алматы", "phone": "+7 (727) 380-20-10", "email": "info@zerde-tech.kz", "rating": 4.3, "source": "profit"},
    ],
    "IT-software": [
        {"name": "ТОО «Soft Alliance»", "bin": "031140009870", "city": "Алматы", "phone": "+7 (727) 250-10-20", "email": "sales@softalliance.kz", "rating": 4.7, "source": "goszakup"},
        {"name": "ТОО «Digital Media»", "bin": "071040021345", "city": "Астана", "phone": "+7 (7172) 32-45-67", "email": "info@digitalmedia.kz", "rating": 4.4, "source": "profit"},
        {"name": "ТОО «Itech Solutions»", "bin": "090840045623", "city": "Алматы", "phone": "+7 (727) 273-18-90", "email": "sales@itech.kz", "rating": 4.1, "source": "zerde"},
        {"name": "ТОО «KazSoft»", "bin": "111040067890", "city": "Астана", "phone": "+7 (7172) 55-33-22", "email": "procurement@kazsoft.kz", "rating": 4.5, "source": "goszakup"},
    ],
    "IT-consulting": [
        {"name": "ТОО «Deloitte Kazakhstan»", "bin": "050340001230", "city": "Алматы", "phone": "+7 (727) 258-13-40", "email": "info@deloitte.kz", "rating": 4.9, "source": "profit"},
        {"name": "ТОО «EY Kazakhstan»", "bin": "060140004560", "city": "Алматы", "phone": "+7 (727) 258-59-60", "email": "info@ey.kz", "rating": 4.8, "source": "profit"},
        {"name": "ТОО «IT Outsource KZ»", "bin": "100740023456", "city": "Астана", "phone": "+7 (7172) 66-77-88", "email": "sales@itoutsource.kz", "rating": 4.3, "source": "goszakup"},
    ],
}

DEFAULT_SUPPLIERS = [
    {"name": "ТОО «KazProcurement»", "bin": "080540034567", "city": "Астана", "phone": "+7 (7172) 11-22-33", "email": "info@kazprocure.kz", "rating": 4.0, "source": "goszakup"},
    {"name": "ТОО «Central Asia Trade»", "bin": "091240056789", "city": "Алматы", "phone": "+7 (727) 290-11-22", "email": "sales@catrade.kz", "rating": 3.9, "source": "profit"},
    {"name": "ТОО «Eurasia Supply»", "bin": "110840078901", "city": "Шымкент", "phone": "+7 (725) 33-44-55", "email": "info@eurasia-supply.kz", "rating": 3.8, "source": "profit"},
]

def search_suppliers(okved_code: str, supplier_tag: str = "", location: str = None) -> list:
    pool = SUPPLIERS_DB.get(supplier_tag, DEFAULT_SUPPLIERS)
    
    results = []
    for s in pool:
        supplier = dict(s)
        supplier["okved_match"] = okved_code
        results.append(supplier)
    
    results.sort(key=lambda x: x["rating"], reverse=True)
    return results[:6]
