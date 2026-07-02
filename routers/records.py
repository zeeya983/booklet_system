"""
routers/records.py - CRUD endpoints for student records
"""

from flask import Blueprint, request, jsonify, current_app
from database import db
from models import StudentRecord, FaceCapture
from schemas import (
    StudentRecordCreate, 
    StudentRecordUpdate, 
    FaceCaptureCreate,
    ApiResponse
)
import json
from datetime import datetime

records_bp = Blueprint('records', __name__, url_prefix='/api/records')


# ============================================
# CREATE ENDPOINTS
# ============================================

@records_bp.route('/', methods=['POST'])
def create_record():
    """
    Create a new student record
    POST /api/records/
    """
    try:
        data = request.get_json()
        
        # Validate with Pydantic
        validated = StudentRecordCreate(**data)
        
        # Check for existing record
        existing = StudentRecord.query.filter_by(
            matric_number=validated.matric_number,
            course_code=validated.course_code
        ).first()
        
        if existing:
            return jsonify(ApiResponse(
                success=False,
                message="Record already exists for this matric number and course",
                errors=["Duplicate record found"]
            ).dict()), 409
        
        # Create new record
        new_record = StudentRecord(
            matric_number=validated.matric_number,
            student_name=validated.student_name,
            course_code=validated.course_code,
            exam_date=validated.exam_date,
            department=validated.department,
            level=validated.level,
            face_images=json.dumps(validated.face_images) if validated.face_images else None,
            submitted=False,
            booklet_number=None
        )
        
        db.session.add(new_record)
        db.session.flush()  # Get the ID without committing
        
        # Save individual face captures if provided
        if validated.face_images:
            for idx, img_data in enumerate(validated.face_images):
                # Determine angle label based on order
                angle_labels = ['front', 'right', 'left', 'up', 'down']
                angle = angle_labels[idx] if idx < len(angle_labels) else f'angle_{idx}'
                
                face_capture = FaceCapture(
                    student_record_id=new_record.id,
                    angle_label=angle,
                    image_data=img_data,
                    capture_order=idx
                )
                db.session.add(face_capture)
        
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message="Student record created successfully",
            data=new_record.to_dict()
        ).dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to create record",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/face-capture/', methods=['POST'])
def create_face_capture():
    """
    Add a face capture to an existing record
    POST /api/records/face-capture/
    """
    try:
        data = request.get_json()
        validated = FaceCaptureCreate(**data)
        
        # Check if student record exists
        student = StudentRecord.query.get(validated.student_record_id)
        if not student:
            return jsonify(ApiResponse(
                success=False,
                message="Student record not found"
            ).dict()), 404
        
        # Create face capture
        face_capture = FaceCapture(
            student_record_id=validated.student_record_id,
            angle_label=validated.angle_label,
            image_data=validated.image_data,
            capture_order=validated.capture_order
        )
        
        db.session.add(face_capture)
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message="Face capture added successfully",
            data=face_capture.to_dict()
        ).dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to add face capture",
            errors=[str(e)]
        ).dict()), 400


# ============================================
# RETRIEVE ENDPOINTS
# ============================================

@records_bp.route('/', methods=['GET'])
def get_all_records():
    """
    Get all student records with pagination
    GET /api/records/?page=1&per_page=20
    """
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        pagination = StudentRecord.query.order_by(
            StudentRecord.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'items': [record.to_dict() for record in pagination.items]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/latest', methods=['GET'])
def get_latest_records():
    """
    Get latest records (default: last 10)
    GET /api/records/latest?limit=10
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        
        records = StudentRecord.query.order_by(
            StudentRecord.created_at.desc()
        ).limit(limit).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve latest records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/<int:record_id>', methods=['GET'])
def get_record_by_id(record_id):
    """
    Get a single record by ID
    GET /api/records/{id}
    """
    try:
        record = StudentRecord.query.get(record_id)
        
        if not record:
            return jsonify(ApiResponse(
                success=False,
                message=f"Record with ID {record_id} not found"
            ).dict()), 404
        
        return jsonify(record.to_dict()), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve record",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/matric/<matric_number>', methods=['GET'])
def get_record_by_matric(matric_number):
    """
    Get records by matric number
    GET /api/records/matric/{matric_number}
    """
    try:
        records = StudentRecord.query.filter_by(
            matric_number=matric_number
        ).all()
        
        if not records:
            return jsonify(ApiResponse(
                success=False,
                message=f"No records found for matric number: {matric_number}"
            ).dict()), 404
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/course/<course_code>', methods=['GET'])
def get_records_by_course(course_code):
    """
    Get records by course code
    GET /api/records/course/{course_code}
    """
    try:
        records = StudentRecord.query.filter_by(
            course_code=course_code.upper()
        ).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/date/<exam_date>', methods=['GET'])
def get_records_by_date(exam_date):
    """
    Get records by exam date
    GET /api/records/date/{exam_date}
    """
    try:
        records = StudentRecord.query.filter_by(
            exam_date=exam_date
        ).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/course-date/', methods=['GET'])
def get_records_by_course_and_date():
    """
    Get records by both course code and date
    GET /api/records/course-date/?course=CSC401&date=2026-06-30
    """
    try:
        course = request.args.get('course', '').upper()
        date = request.args.get('date', '')
        
        if not course or not date:
            return jsonify(ApiResponse(
                success=False,
                message="Both course and date parameters are required"
            ).dict()), 400
        
        records = StudentRecord.query.filter_by(
            course_code=course,
            exam_date=date
        ).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/name/<student_name>', methods=['GET'])
def get_records_by_name(student_name):
    """
    Get records by student name (partial match)
    GET /api/records/name/{student_name}
    """
    try:
        records = StudentRecord.query.filter(
            StudentRecord.student_name.ilike(f'%{student_name}%')
        ).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve records",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/unsubmitted', methods=['GET'])
def get_unsubmitted_records():
    """
    Get records that have NOT been submitted (for Raspberry Pi)
    GET /api/records/unsubmitted
    """
    try:
        records = StudentRecord.query.filter_by(
            submitted=False
        ).all()
        
        return jsonify({
            'count': len(records),
            'records': [record.to_dict() for record in records]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve unsubmitted records",
            errors=[str(e)]
        ).dict()), 400


# ============================================
# UPDATE ENDPOINTS
# ============================================

@records_bp.route('/<int:record_id>', methods=['PUT'])
def update_record(record_id):
    """
    Update a record by ID
    PUT /api/records/{id}
    """
    try:
        data = request.get_json()
        validated = StudentRecordUpdate(**data)
        
        record = StudentRecord.query.get(record_id)
        if not record:
            return jsonify(ApiResponse(
                success=False,
                message=f"Record with ID {record_id} not found"
            ).dict()), 404
        
        # Update fields if provided
        if validated.matric_number is not None:
            record.matric_number = validated.matric_number
        if validated.student_name is not None:
            record.student_name = validated.student_name
        if validated.course_code is not None:
            record.course_code = validated.course_code
        if validated.exam_date is not None:
            record.exam_date = validated.exam_date
        if validated.department is not None:
            record.department = validated.department
        if validated.level is not None:
            record.level = validated.level
        if validated.face_images is not None:
            record.face_images = json.dumps(validated.face_images)
        if validated.submitted is not None:
            record.submitted = validated.submitted
        if validated.booklet_number is not None:
            record.booklet_number = validated.booklet_number
        
        # Update timestamp
        record.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message="Record updated successfully",
            data=record.to_dict()
        ).dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to update record",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/<int:record_id>/submit', methods=['PATCH'])
def update_submission_status(record_id):
    """
    Update submission status and booklet number (for Raspberry Pi)
    PATCH /api/records/{id}/submit
    Body: {"submitted": true, "booklet_number": "B001"}
    """
    try:
        data = request.get_json()
        
        record = StudentRecord.query.get(record_id)
        if not record:
            return jsonify(ApiResponse(
                success=False,
                message=f"Record with ID {record_id} not found"
            ).dict()), 404
        
        if 'submitted' in data:
            record.submitted = data['submitted']
        if 'booklet_number' in data:
            record.booklet_number = data['booklet_number']
        
        record.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message="Submission status updated successfully",
            data=record.to_dict()
        ).dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to update submission status",
            errors=[str(e)]
        ).dict()), 400


# ============================================
# DELETE ENDPOINTS
# ============================================

@records_bp.route('/<int:record_id>', methods=['DELETE'])
def delete_record(record_id):
    """
    Delete a record by ID
    DELETE /api/records/{id}
    """
    try:
        record = StudentRecord.query.get(record_id)
        
        if not record:
            return jsonify(ApiResponse(
                success=False,
                message=f"Record with ID {record_id} not found"
            ).dict()), 404
        
        # Also delete associated face captures
        FaceCapture.query.filter_by(student_record_id=record_id).delete()
        
        db.session.delete(record)
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message=f"Record with ID {record_id} deleted successfully"
        ).dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to delete record",
            errors=[str(e)]
        ).dict()), 400


@records_bp.route('/course/<course_code>', methods=['DELETE'])
def delete_records_by_course(course_code):
    """
    Delete all records for a course
    DELETE /api/records/course/{course_code}
    """
    try:
        records = StudentRecord.query.filter_by(course_code=course_code.upper()).all()
        
        if not records:
            return jsonify(ApiResponse(
                success=False,
                message=f"No records found for course: {course_code}"
            ).dict()), 404
        
        count = len(records)
        
        # Delete associated face captures first
        for record in records:
            FaceCapture.query.filter_by(student_record_id=record.id).delete()
        
        # Delete records
        StudentRecord.query.filter_by(course_code=course_code.upper()).delete()
        db.session.commit()
        
        return jsonify(ApiResponse(
            success=True,
            message=f"Deleted {count} records for course: {course_code}"
        ).dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify(ApiResponse(
            success=False,
            message="Failed to delete records",
            errors=[str(e)]
        ).dict()), 400