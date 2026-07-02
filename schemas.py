"""
schemas.py - Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

# ============================================
# REQUEST SCHEMAS
# ============================================

class StudentRecordCreate(BaseModel):
    """Schema for creating a new student record"""
    
    matric_number: str = Field(..., min_length=1, max_length=50)
    student_name: str = Field(..., min_length=1, max_length=200)
    course_code: str = Field(..., min_length=1, max_length=50)
    exam_date: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$')
    department: str = Field(..., min_length=1, max_length=100)
    level: str = Field(..., pattern=r'^\d{3}$|^100$|^200$|^300$|^400$|^500$|^600$')
    face_images: Optional[List[str]] = None  # List of base64 image strings
    
    @validator('matric_number')
    def validate_matric(cls, v):
        import re
        if not re.match(r'^\d{4}/\d{1,2}/[0-9A-Za-z]+$', v):
            raise ValueError('Matric number must be in format YYYY/X/XXXXX (e.g., 2024/4/101180CT)')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "matric_number": "2024/4/101180CT",
                "student_name": "John Oluwaseun Adebayo",
                "course_code": "CSC401",
                "exam_date": "2026-06-30",
                "department": "Computer Science",
                "level": "400",
                "face_images": ["data:image/jpeg;base64,..."]
            }
        }


class StudentRecordUpdate(BaseModel):
    """Schema for updating an existing student record"""
    
    matric_number: Optional[str] = Field(None, max_length=50)
    student_name: Optional[str] = Field(None, max_length=200)
    course_code: Optional[str] = Field(None, max_length=50)
    exam_date: Optional[str] = None
    department: Optional[str] = Field(None, max_length=100)
    level: Optional[str] = None
    face_images: Optional[List[str]] = None
    submitted: Optional[bool] = None
    booklet_number: Optional[str] = Field(None, max_length=50)


class FaceCaptureCreate(BaseModel):
    """Schema for creating a face capture"""
    
    student_record_id: int
    angle_label: Optional[str] = Field(None, max_length=50)
    image_data: str  # base64 image data
    capture_order: Optional[int] = None


# ============================================
# RESPONSE SCHEMAS
# ============================================

class StudentRecordResponse(BaseModel):
    """Schema for student record response"""
    
    id: int
    matric_number: str
    student_name: str
    course_code: str
    exam_date: str
    department: str
    level: str
    face_images: Optional[str] = None
    submitted: Optional[bool] = None
    booklet_number: Optional[str] = None
    created_at: str
    updated_at: str


class FaceCaptureResponse(BaseModel):
    """Schema for face capture response"""
    
    id: int
    student_record_id: int
    angle_label: Optional[str]
    image_data: str
    capture_order: Optional[int]
    created_at: str


class ApiResponse(BaseModel):
    """Standard API response wrapper"""
    
    success: bool
    message: str
    data: Optional[dict] = None
    errors: Optional[List[str]] = None


class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    
    total: int
    page: int
    per_page: int
    items: List[dict]