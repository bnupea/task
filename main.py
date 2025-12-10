from fastapi import FastAPI
from database import init_db
from routers import files
from services.file_service import ensure_storage_directory

app = FastAPI(
    title="Микросервис для хранения документов с версионированием, метаданными и базовым AI-анализом",
    description="Микросервис для хранения документов с версионированием, метаданными и базовым AI-анализом",
    version="1.0.0"
)

# Включить роутеры
app.include_router(files.router)


@app.on_event("startup")
async def startup_event():
    """Инициализировать базу данных и директорию для хранения при запуске"""
    init_db()
    ensure_storage_directory()
    print("База данных инициализирована и директория для хранения файлов обеспечена")


@app.get("/")
async def root():
    """Главный эндпоинт"""
    return {
        "message": "Микросервис для хранения документов с версионированием, метаданными и базовым AI-анализом",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Эндпоинт для проверки работоспособности"""
    return {"status": "healthy"}

