# Сервис хранения документов с версионированием и AI-анализом

Микросервис для хранения документов с поддержкой версионирования, метаданных и базового AI-анализа.

## Технологический стек

- **Python 3.10+**
- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с базой данных
- **SQLite** - база данных (легко переключается на PostgreSQL)
- **Pydantic** - валидация данных
- **Docker & Docker Compose** - контейнеризация

## Структура проекта

```
.
├── main.py              # Точка входа приложения
├── database.py          # Настройка базы данных
├── models.py            # SQLAlchemy модели
├── schemas.py           # Pydantic схемы
├── routers/             # API роутеры
│   ├── __init__.py
│   └── files.py         # Эндпоинты для работы с файлами
├── services/            # Бизнес-логика
│   ├── __init__.py
│   └── file_service.py  # Сервис для работы с файлами
├── storage/             # Директория для хранения файлов (создается автоматически)
├── requirements.txt     # Зависимости Python
├── Dockerfile           # Docker образ
├── docker-compose.yml   # Docker Compose конфигурация
└── README.md            # Документация
```

## Установка зависимостей

### Локальная установка

```bash
pip install -r requirements.txt
```

### Использование Docker (рекомендуется)

```bash
docker-compose up --build
```

## Запуск приложения

### Локальный запуск

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите приложение:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: http://localhost:8000

### Запуск с Docker

```bash
# Сборка и запуск
docker-compose up --build

# Запуск в фоновом режиме
docker-compose up -d

# Остановка
docker-compose down
```

## API Документация

После запуска приложения доступна интерактивная документация:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Эндпоинты

### 1. Загрузка файла

**POST** `/files/upload`

Загружает файл с автоматическим версионированием.

**Параметры:**
- `file` (form-data): Файл для загрузки (PDF, DOCX, PNG и т.д.)
- `uploaded_by` (query, опционально): ID пользователя (по умолчанию: 1)

**Пример запроса:**
```bash
curl -X POST "http://localhost:8000/files/upload?uploaded_by=1" \
  -F "file=@document.pdf"
```

**Пример ответа:**
```json
{
  "id": 1,
  "original_name": "document.pdf",
  "version": 1,
  "path": "./storage/document_v1_a1b2c3d4.pdf",
  "uploaded_at": "2024-01-15T10:30:00",
  "size": 1024000,
  "uploaded_by": 1
}
```

**Логика версионирования:**
- Если файл с таким же `original_name` уже существует, создается новая версия (версия = максимальная версия + 1)
- Если файл новый, версия = 1
- Старые версии сохраняются на диске и в базе данных

### 2. Список файлов

**GET** `/files`

Возвращает список всех загруженных файлов.

**Пример запроса:**
```bash
curl -X GET "http://localhost:8000/files"
```

**Пример ответа:**
```json
[
  {
    "id": 1,
    "file_name": "document.pdf",
    "version": 2,
    "uploaded_at": "2024-01-15T11:00:00",
    "size": 1024000
  },
  {
    "id": 2,
    "file_name": "document.pdf",
    "version": 1,
    "uploaded_at": "2024-01-15T10:30:00",
    "size": 1024000
  }
]
```

### 3. AI-анализ файла

**POST** `/files/{file_id}/analyze`

Выполняет мок-анализ файла на основе его размера.

**Параметры:**
- `file_id` (path): ID файла

**Пример запроса:**
```bash
curl -X POST "http://localhost:8000/files/1/analyze"
```

**Пример ответа:**
```json
{
  "id": 1,
  "file_id": 1,
  "result": "Маленький файл, выглядит чистым.",
  "created_at": "2024-01-15T10:35:00"
}
```

**Логика анализа:**
- Размер < 1 МБ: "Маленький файл, выглядит чистым."
- Размер < 5 МБ: "Средний по размеру файл, стандартный обзор завершен."
- Размер < 10 МБ: "Большой файл, необходим подробный обзор."
- Размер >= 10 МБ: "Очень большой файл, необходим расширенный анализ."

### 4. Получение результатов анализа

**GET** `/files/{file_id}/analysis`

Возвращает сохраненные результаты анализа для файла.

**Параметры:**
- `file_id` (path): ID файла

**Пример запроса:**
```bash
curl -X GET "http://localhost:8000/files/1/analysis"
```

**Пример ответа:**
```json
{
  "id": 1,
  "file_id": 1,
  "result": "Маленький файл, выглядит чистым.",
  "created_at": "2024-01-15T10:35:00"
}
```

## Обработка ошибок

API возвращает стандартные HTTP коды статуса:

- `200 OK` - успешный запрос
- `201 Created` - ресурс успешно создан
- `404 Not Found` - файл или анализ не найдены
- `500 Internal Server Error` - внутренняя ошибка сервера

**Пример ошибки:**
```json
{
  "detail": "Файл с id 999 не найден"
}
```

## Переключение на PostgreSQL

Для переключения на PostgreSQL измените переменную окружения `DATABASE_URL`:

```bash
# В docker-compose.yml
environment:
  - DATABASE_URL=postgresql://user:password@postgres:5432/dbname

# Или локально
export DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

Также убедитесь, что установлен драйвер PostgreSQL:
```bash
pip install psycopg2-binary
```

## Особенности реализации

- ✅ Асинхронные эндпоинты (`async def`)
- ✅ Автоматическое создание директории `./storage` при запуске
- ✅ Версионирование файлов с сохранением всех версий
- ✅ Мок-функция AI-анализа на основе размера файла
- ✅ Graceful error handling
- ✅ Готовность к переключению на PostgreSQL
- ✅ Docker и Docker Compose конфигурация

## Разработка

### Структура базы данных

**Таблица `files`:**
- `id` - первичный ключ
- `original_name` - оригинальное имя файла
- `version` - версия файла
- `path` - путь к файлу на диске
- `uploaded_at` - дата и время загрузки
- `size` - размер файла в байтах
- `uploaded_by` - ID пользователя

**Таблица `analyses`:**
- `id` - первичный ключ
- `file_id` - внешний ключ на таблицу `files`
- `result` - результат анализа
- `created_at` - дата и время создания анализа

## Лицензия

MIT

#   t e s t _ t a s k  
 