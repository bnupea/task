from sqlalchemy.orm import Session
from sqlalchemy import func
from models import File, Analysis
from typing import Optional
import os
import uuid
from pathlib import Path


def ensure_storage_directory():
    """Проверить, существует ли директория для хранения файлов"""
    storage_dir = Path("./storage")
    storage_dir.mkdir(exist_ok=True)
    return storage_dir


def get_next_version(db: Session, original_name: str) -> int:
    """Получить следующий номер версии для файла"""
    max_version = db.query(func.max(File.version)).filter(
        File.original_name == original_name
    ).scalar()
    return (max_version or 0) + 1


def save_file_to_storage(file_content: bytes, original_name: str, version: int) -> str:
    """Сохранить файл в директорию для хранения и вернуть путь"""
    storage_dir = ensure_storage_directory()
    
    # Создать уникальное имя файла: original_name_version_uuid.ext
    file_extension = Path(original_name).suffix
    file_stem = Path(original_name).stem
    unique_filename = f"{file_stem}_v{version}_{uuid.uuid4().hex[:8]}{file_extension}"
    
    file_path = storage_dir / unique_filename
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    return str(file_path)


def create_file_record(
    db: Session,
    original_name: str,
    file_path: str,
    size: int,
    version: int,
    uploaded_by: int = 1
) -> File:
    """Создать запись о файле в базе данных"""
    file_record = File(
        original_name=original_name,
        version=version,
        path=file_path,
        size=size,
        uploaded_by=uploaded_by
    )
    
    db.add(file_record)
    db.commit()
    db.refresh(file_record)
    return file_record


def get_file_by_id(db: Session, file_id: int) -> Optional[File]:
    """Получить файл по ID"""
    return db.query(File).filter(File.id == file_id).first()


def get_all_files(db: Session) -> list[File]:
    """Получить все файлы"""
    return db.query(File).order_by(File.uploaded_at.desc()).all()


def mock_ai_analysis(file_size: int, file_name: str, version: int) -> str:
    """Mock-функция AI-анализа на основе размера файла, типа и версии"""
    size_mb = file_size / (1024 * 1024)
    file_extension = Path(file_name).suffix.lower()
    
    # Определение типа файла
    file_type = "документ"
    if file_extension in ['.pdf']:
        file_type = "PDF-документ"
    elif file_extension in ['.docx', '.doc']:
        file_type = "Word-документ"
    elif file_extension in ['.png', '.jpg', '.jpeg']:
        file_type = "изображение"
    
    # Анализ на основе размера
    size_comment = ""
    if size_mb < 1:
        size_comment = "Файл относительно небольшой"
    elif size_mb < 5:
        size_comment = "Файл среднего размера"
    elif size_mb < 10:
        size_comment = "Файл большого размера"
    else:
        size_comment = "Очень большой файл"
    
    # Анализ версии
    version_comment = ""
    if version == 1:
        version_comment = ", это первая версия файла."
    elif version <= 3:
        version_comment = f", новое изменение (версия {version}) выглядит незначительным."
    else:
        version_comment = f", файл имеет множество версий (версия {version}), что указывает на активную работу над документом."
    
    return f"{size_comment} {file_type}{version_comment}"


def create_analysis(db: Session, file_id: int, result: str) -> Analysis:
    """Создать запись о анализе"""
    analysis = Analysis(
        file_id=file_id,
        result=result
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def get_latest_analysis(db: Session, file_id: int) -> Optional[Analysis]:
    """Получить последний анализ для файла"""
    return db.query(Analysis).filter(
        Analysis.file_id == file_id
    ).order_by(Analysis.created_at.desc()).first()


def get_files_by_version(db: Session, version: int) -> list[File]:
    """Получить все файлы определенной версии"""
    return db.query(File).filter(File.version == version).order_by(File.uploaded_at.desc()).all()


def get_files_by_name(db: Session, file_name: str) -> list[File]:
    """Получить все версии файла по имени"""
    return db.query(File).filter(File.original_name == file_name).order_by(File.version.desc()).all()


def get_file_by_name_and_version(db: Session, file_name: str, version: int) -> Optional[File]:
    """Получить конкретную версию файла по имени и версии"""
    return db.query(File).filter(
        File.original_name == file_name,
        File.version == version
    ).first()

