"""
models.py - SQLAlchemy database models
"""

from database import db
from datetime import datetime

class StudentRecord(db.Model):
    """Student sign-in record model"""
    
    __tablename__ = 'student_records'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # Student information (from frontend)
    matric_number = db.Column(db.String(50), nullable=False, index=True)
    student_name = db.Column(db.String(200), nullable=False, index=True)
    course_code = db.Column(db.String(50), nullable=False, index=True)
    exam_date = db.Column(db.String(20), nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False)
    level = db.Column(db.String(10), nullable=False)
    
    # Face images (stored as JSON array of base64 strings)
    face_images = db.Column(db.Text, nullable=True)  # JSON string of images
    
    # Additional fields (from requirements)
    submitted = db.Column(db.Boolean, default=False, nullable=True)
    booklet_number = db.Column(db.String(50), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship with face captures (if you want separate table)
    # face_captures = db.relationship('FaceCapture', backref='student', lazy=True)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'matric_number': self.matric_number,
            'student_name': self.student_name,
            'course_code': self.course_code,
            'exam_date': self.exam_date,
            'department': self.department,
            'level': self.level,
            'face_images': self.face_images,
            'submitted': self.submitted,
            'booklet_number': self.booklet_number,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f"<StudentRecord {self.matric_number} - {self.student_name}>"


# Optional: Separate table for face captures
class FaceCapture(db.Model):
    """Individual face capture model"""
    
    __tablename__ = 'face_captures'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_record_id = db.Column(db.Integer, db.ForeignKey('student_records.id'), nullable=False)
    angle_label = db.Column(db.String(50), nullable=True)  # front, right, left, etc.
    image_data = db.Column(db.Text, nullable=False)  # base64 image data
    capture_order = db.Column(db.Integer, nullable=True)  # order of capture
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_record_id': self.student_record_id,
            'angle_label': self.angle_label,
            'image_data': self.image_data[:100] + '...' if self.image_data else None,  # Truncated for display
            'capture_order': self.capture_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }