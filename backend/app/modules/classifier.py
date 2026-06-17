OKVED_MAP = {
    "62.09": {
        "name": "Информационные технологии и ИТ-инфраструктура",
        "keywords": ["сервер", "server", "компьютер", "ноутбук", "принтер", "сканер", "монитор",
                     "сетевое", "коммутатор", "маршрутизатор", "хранилище", "storage", "rack",
                     "HPE", "Dell", "Cisco", "HP", "процессор", "память", "SSD", "NVMe"],
        "tag": "IT-infrastructure"
    },
    "62.01": {
        "name": "Разработка программного обеспечения",
        "keywords": ["программное обеспечение", "ПО", "software", "лицензия", "система управления",
                     "CRM", "ERP", "платформа", "разработка", "приложение", "модуль"],
        "tag": "IT-software"
    },
    "62.02": {
        "name": "ИТ-консультирование и услуги",
        "keywords": ["консультирование", "обслуживание", "техподдержка", "внедрение", "интеграция",
                     "обучение", "аудит", "услуги"],
        "tag": "IT-consulting"
    },
    "41.20": {
        "name": "Строительство зданий и сооружений",
        "keywords": ["строительство", "ремонт", "реконструкция", "здание", "сооружение",
                     "кровля", "фундамент", "отделка", "монтаж конструкций"],
        "tag": "construction"
    },
    "46.51": {
        "name": "Оптовая торговля оргтехникой и офисным оборудованием",
        "keywords": ["офисная мебель", "канцелярия", "оргтехника", "копировальное", "факс"],
        "tag": "office-supplies"
    },
    "86.10": {
        "name": "Медицинское оборудование и услуги",
        "keywords": ["медицинское", "оборудование клиника", "аппарат МРТ", "томограф",
                     "лабораторное", "фармацевтическое", "стерилизация"],
        "tag": "medical"
    },
    "35.11": {
        "name": "Электроэнергетика и энергетическое оборудование",
        "keywords": ["генератор", "трансформатор", "электрооборудование", "кабель",
                     "подстанция", "энергия", "ИБП", "UPS"],
        "tag": "energy"
    },
    "29.10": {
        "name": "Транспортные средства и автомобили",
        "keywords": ["автомобиль", "транспорт", "грузовик", "автобус", "специальная техника",
                     "погрузчик", "экскаватор"],
        "tag": "transport"
    },
}

def classify_okved(object_name: str, tech_reqs: str = "") -> dict:
    text = (object_name + " " + tech_reqs).lower()
    
    scores = {}
    for code, data in OKVED_MAP.items():
        score = sum(1 for kw in data["keywords"] if kw.lower() in text)
        if score > 0:
            scores[code] = score
    
    if not scores:
        return {
            "okved_code": "62.09",
            "okved_name": OKVED_MAP["62.09"]["name"],
            "supplier_tag": "IT-infrastructure",
            "confidence": 50,
        }
    
    best_code = max(scores, key=lambda c: scores[c])
    total_kw = len(OKVED_MAP[best_code]["keywords"])
    confidence = min(99, int((scores[best_code] / max(total_kw, 1)) * 200 + 50))
    
    return {
        "okved_code": best_code,
        "okved_name": OKVED_MAP[best_code]["name"],
        "supplier_tag": OKVED_MAP[best_code]["tag"],
        "confidence": confidence,
    }
