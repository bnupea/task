from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class FileUploadResponse(BaseModel):
    id: int
    original_name: str
    version: int
    path: str
    uploaded_at: datetime
    size: int
    uploaded_by: int

    class Config:
        from_attributes = True


class FileListResponse(BaseModel):
    id: int
    file_name: str
    version: int
    uploaded_at: datetime
    size: int

    class Config:
        from_attributes = True


class AnalysisRequest(BaseModel):
    pass  # Нет входных данных для анализа


class AnalysisResponse(BaseModel):
    id: int
    file_id: int
    result: str
    created_at: datetime

    class Config:
        from_attributes = True

