from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from services.file_service import (
    create_file_record,
    save_file_to_storage,
    get_file_by_id,
    get_all_files,
    mock_ai_analysis,
    create_analysis,
    get_latest_analysis,
    get_next_version,
    get_files_by_version,
    get_files_by_name,
    get_file_by_name_and_version
)
from schemas import (
    FileUploadResponse,
    FileListResponse,
    AnalysisResponse
)
from typing import List, Optional

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    uploaded_by: int = 1,
    db: Session = Depends(get_db)
):
    """Загрузить файл с автоматическим версионированием"""
    try:
        # Прочитать содержимое файла
        file_content = await file.read()
        file_size = len(file_content)
        
        # Получить следующий номер версии перед сохранением
        version = get_next_version(db, file.filename)
        
        # Сохранить файл в директорию для хранения
        file_path = save_file_to_storage(file_content, file.filename, version)
        
        # Создать запись о файле в базе данных
        file_record = create_file_record(
            db=db,
            original_name=file.filename,
            file_path=file_path,
            size=file_size,
            version=version,
            uploaded_by=uploaded_by
        )
        
        return file_record
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при загрузке файла: {str(e)}"
        )


@router.get("", response_model=List[FileListResponse])
async def list_files(
    version: Optional[int] = None,
    file_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Получить все файлы с опциональной фильтрацией по версии и имени"""
    if version is not None and file_name is not None:
        # Получить конкретную версию конкретного файла
        file = get_file_by_name_and_version(db, file_name, version)
        if not file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Файл '{file_name}' версии {version} не найден"
            )
        return [FileListResponse(
            id=file.id,
            file_name=file.original_name,
            version=file.version,
            uploaded_at=file.uploaded_at,
            size=file.size
        )]
    elif version is not None:
        # Получить все файлы определенной версии
        files = get_files_by_version(db, version)
    elif file_name is not None:
        # Получить все версии файла по имени
        files = get_files_by_name(db, file_name)
    else:
        # Получить все файлы
        files = get_all_files(db)
    
    return [
        FileListResponse(
            id=file.id,
            file_name=file.original_name,
            version=file.version,
            uploaded_at=file.uploaded_at,
            size=file.size
        )
        for file in files
    ]


@router.post("/{file_id}/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_file(
    file_id: int,
    db: Session = Depends(get_db)
):
    """Выполнить mock-анализ файла"""
    # Get file from database
    file_record = get_file_by_id(db, file_id)
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл с id {file_id} не найден"
        )
    
    # Выполнить mock-анализ
    analysis_result = mock_ai_analysis(
        file_size=file_record.size,
        file_name=file_record.original_name,
        version=file_record.version
    )
    
    # Сохранить результат анализа
    analysis = create_analysis(db, file_id, analysis_result)
    
    return analysis


@router.get("/{file_id}/analysis", response_model=AnalysisResponse)
async def get_analysis(
    file_id: int,
    db: Session = Depends(get_db)
):
    """Получить результаты анализа для файла"""
    # Проверить, существует ли файл
    file_record = get_file_by_id(db, file_id)
    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл с id {file_id} не найден"
        )
    
    # Получить последний анализ
    analysis = get_latest_analysis(db, file_id)
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Анализ для файла с id {file_id} не найден"
        )
    
    return analysis


@router.get("/versions/{version}", response_model=List[FileListResponse])
async def get_files_by_version_endpoint(
    version: int,
    db: Session = Depends(get_db)
):
    """Получить все файлы определенной версии"""
    files = get_files_by_version(db, version)
    if not files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файлы версии {version} не найдены"
        )
    return [
        FileListResponse(
            id=file.id,
            file_name=file.original_name,
            version=file.version,
            uploaded_at=file.uploaded_at,
            size=file.size
        )
        for file in files
    ]


@router.get("/by-name/{file_name}", response_model=List[FileListResponse])
async def get_file_versions_by_name(
    file_name: str,
    db: Session = Depends(get_db)
):
    """Получить все версии файла по имени"""
    files = get_files_by_name(db, file_name)
    if not files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл '{file_name}' не найден"
        )
    return [
        FileListResponse(
            id=file.id,
            file_name=file.original_name,
            version=file.version,
            uploaded_at=file.uploaded_at,
            size=file.size
        )
        for file in files
    ]


@router.get("/by-name/{file_name}/version/{version}", response_model=FileListResponse)
async def get_specific_file_version(
    file_name: str,
    version: int,
    db: Session = Depends(get_db)
):
    """Получить конкретную версию файла по имени и версии"""
    file = get_file_by_name_and_version(db, file_name, version)
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл '{file_name}' версии {version} не найден"
        )
    return FileListResponse(
        id=file.id,
        file_name=file.original_name,
        version=file.version,
        uploaded_at=file.uploaded_at,
        size=file.size
    )

