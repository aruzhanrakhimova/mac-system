# МАЦ — Маркетинговый Анализ Цен

Система автоматизации маркетингового анализа цен для государственных закупок Казахстана.

## Что делает система

Автоматизирует 9 этапов процесса МАЦ:
1. Загрузка технической спецификации (.docx)
2. Определение кода ОКЭД (автоклассификация)
3. Поиск релевантных поставщиков
4. Подготовка запроса предложений (РПП)
5. Парсинг ответов поставщиков
6. Нормализация данных
7. Анализ и сравнение цен
8. Формирование шаблона МАЦ
9. Экспорт финального документа (Excel/PDF)

**Результат:** время подготовки МАЦ сокращается с 7-10 рабочих дней до 2-3 часов.

## Технологии

**Backend:** Python 3.9+, FastAPI, SQLAlchemy, SQLite  
**Frontend:** React 18, Vite, Recharts  

## Запуск

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
API доступен на http://localhost:8000  
Документация: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Приложение доступно на http://localhost:5173

## Структура проекта

```
mac-system/
├── backend/
│   ├── main.py              # FastAPI приложение
│   ├── requirements.txt
│   └── app/
│       ├── models.py        # SQLAlchemy модели
│       ├── schemas.py       # Pydantic схемы
│       ├── routers/         # API эндпоинты
│       └── modules/         # Бизнес-логика (9 модулей)
└── frontend/
    ├── src/
    │   ├── pages/           # Страницы приложения
    │   ├── components/      # Компоненты
    │   └── api.js           # HTTP клиент
    └── package.json
```
