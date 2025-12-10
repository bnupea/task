# 📄 Сервис хранения документов с версионированием и AI-анализом

> Микросервис для хранения документов с поддержкой версионирования, метаданных и базового AI-анализа

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-red.svg)](https://www.sqlalchemy.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🚀 Возможности

- ✅ **Загрузка файлов** с автоматическим версионированием
- ✅ **Фильтрация по версиям** и именам файлов
- ✅ **AI-анализ документов** (mock-реализация)
- ✅ **RESTful API** с полной документацией
- ✅ **Docker поддержка** для легкого развертывания
- ✅ **SQLite/PostgreSQL** - гибкая настройка БД

## 🛠 Технологический стек

- **Python 3.10+** - язык программирования
- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с базой данных
- **SQLite** - база данных (легко переключается на PostgreSQL)
- **Pydantic** - валидация данных
- **Docker & Docker Compose** - контейнеризация

## 📁 Структура проекта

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

## ⚡ Быстрый старт

### Локальная установка

1. **Клонируйте репозиторий:**
```bash
git clone <repository-url>
cd test
```

2. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

3. **Запустите приложение:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: **http://localhost:8000**

### 🐳 Использование Docker (рекомендуется)

```bash
# Сборка и запуск
docker-compose up --build

# Запуск в фоновом режиме
docker-compose up -d

# Остановка
docker-compose down
```

## 📚 API Документация

После запуска приложения доступна интерактивная документация:

- 📖 **Swagger UI**: http://localhost:8000/docs
- 📘 **ReDoc**: http://localhost:8000/redoc

## 🔌 API Эндпоинты

### 1. 📤 Загрузка файла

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

---

### 2. 📋 Список файлов

**GET** `/files`

Возвращает список всех загруженных файлов с опциональной фильтрацией.

**Query параметры:**
- `version` (опционально): Фильтр по версии файла
- `file_name` (опционально): Фильтр по имени файла

**Примеры запросов:**

```bash
# Получить все файлы
curl -X GET "http://localhost:8000/files"

# Получить все файлы версии 2
curl -X GET "http://localhost:8000/files?version=2"

# Получить все версии файла "plan.pdf"
curl -X GET "http://localhost:8000/files?file_name=plan.pdf"

# Получить конкретную версию конкретного файла
curl -X GET "http://localhost:8000/files?version=3&file_name=plan.pdf"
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

---

### 3. 🔍 Фильтрация по версиям (отдельные endpoints)

#### 3.1. Получить все файлы определенной версии

**GET** `/files/versions/{version}`

```bash
curl -X GET "http://localhost:8000/files/versions/2"
```

#### 3.2. Получить все версии файла по имени

**GET** `/files/by-name/{file_name}`

```bash
curl -X GET "http://localhost:8000/files/by-name/plan.pdf"
```

#### 3.3. Получить конкретную версию файла

**GET** `/files/by-name/{file_name}/version/{version}`

```bash
curl -X GET "http://localhost:8000/files/by-name/plan.pdf/version/3"
```

---

### 4. 🤖 AI-анализ файла

**POST** `/files/{file_id}/analyze`

Выполняет mock-анализ файла на основе его размера, типа и версии.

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
  "result": "Файл относительно небольшой PDF-документ, новое изменение (версия 3) выглядит незначительным.",
  "created_at": "2024-01-15T10:35:00"
}
```

**Логика анализа:**
- Учитывает размер файла, тип (расширение) и версию
- Размер < 1 МБ: "Файл относительно небольшой"
- Размер < 5 МБ: "Файл среднего размера"
- Размер < 10 МБ: "Файл большого размера"
- Размер >= 10 МБ: "Очень большой файл"
- Анализирует версию файла для контекста изменений

---

### 5. 📊 Получение результатов анализа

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
  "result": "Файл относительно небольшой PDF-документ, новое изменение (версия 3) выглядит незначительным.",
  "created_at": "2024-01-15T10:35:00"
}
```

---

## ⚠️ Обработка ошибок

API возвращает стандартные HTTP коды статуса:

| Код | Описание |
|-----|----------|
| `200 OK` | Успешный запрос |
| `201 Created` | Ресурс успешно создан |
| `404 Not Found` | Файл или анализ не найдены |
| `500 Internal Server Error` | Внутренняя ошибка сервера |

**Пример ошибки:**
```json
{
  "detail": "Файл с id 999 не найден"
}
```

---

## 🗄️ Переключение на PostgreSQL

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

---

## ✨ Особенности реализации

- ✅ Асинхронные эндпоинты (`async def`)
- ✅ Автоматическое создание директории `./storage` при запуске
- ✅ Версионирование файлов с сохранением всех версий
- ✅ Гибкая фильтрация файлов по версиям и именам
- ✅ Mock-функция AI-анализа на основе размера, типа и версии файла
- ✅ Graceful error handling
- ✅ Готовность к переключению на PostgreSQL
- ✅ Docker и Docker Compose конфигурация
- ✅ Полная документация API (Swagger/ReDoc)

---

## 🔧 Разработка

### Структура базы данных

**Таблица `files`:**
| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer | Первичный ключ |
| `original_name` | String | Оригинальное имя файла |
| `version` | Integer | Версия файла |
| `path` | String | Путь к файлу на диске |
| `uploaded_at` | DateTime | Дата и время загрузки |
| `size` | Integer | Размер файла в байтах |
| `uploaded_by` | Integer | ID пользователя |

**Таблица `analyses`:**
| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer | Первичный ключ |
| `file_id` | Integer | Внешний ключ на таблицу `files` |
| `result` | Text | Результат анализа |
| `created_at` | DateTime | Дата и время создания анализа |

---

## 📝 Лицензия

MIT License

---

## 👤 Автор

Создано с ❤️ для управления документами с версионированием
#   t a s k  
 