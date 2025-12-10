from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class File(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    original_name = Column(String, nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)
    path = Column(String, nullable=False, unique=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    size = Column(Integer, nullable=False)  # Размер в байтах
    uploaded_by = Column(Integer, nullable=False, default=1)

    # Связь с Analysis
    analyses = relationship("Analysis", back_populates="file", cascade="all, delete-orphan")


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    result = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связь с File
    file = relationship("File", back_populates="analyses")

