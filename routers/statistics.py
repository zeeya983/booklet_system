"""
routers/statistics.py - Statistics endpoints
"""

from flask import Blueprint, jsonify
from database import db
from models import StudentRecord
from schemas import ApiResponse
from sqlalchemy import func

stats_bp = Blueprint('statistics', __name__, url_prefix='/api/stats')


@stats_bp.route('/', methods=['GET'])
def get_statistics():
    """
    Get overall statistics
    GET /api/stats/
    """
    try:
        total_records = StudentRecord.query.count()
        submitted_count = StudentRecord.query.filter_by(submitted=True).count()
        unsubmitted_count = StudentRecord.query.filter_by(submitted=False).count()
        
        # Get counts by course
        course_counts = db.session.query(
            StudentRecord.course_code,
            func.count(StudentRecord.id).label('count')
        ).group_by(StudentRecord.course_code).all()
        
        # Get counts by date
        date_counts = db.session.query(
            StudentRecord.exam_date,
            func.count(StudentRecord.id).label('count')
        ).group_by(StudentRecord.exam_date).all()
        
        return jsonify({
            'total_records': total_records,
            'submitted': submitted_count,
            'unsubmitted': unsubmitted_count,
            'by_course': [{'course': c[0], 'count': c[1]} for c in course_counts],
            'by_date': [{'date': d[0], 'count': d[1]} for d in date_counts]
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve statistics",
            errors=[str(e)]
        ).dict()), 400


@stats_bp.route('/course/<course_code>', methods=['GET'])
def get_course_statistics(course_code):
    """
    Get statistics for a specific course
    GET /api/stats/course/{course_code}
    """
    try:
        total = StudentRecord.query.filter_by(course_code=course_code.upper()).count()
        submitted = StudentRecord.query.filter_by(
            course_code=course_code.upper(),
            submitted=True
        ).count()
        unsubmitted = StudentRecord.query.filter_by(
            course_code=course_code.upper(),
            submitted=False
        ).count()
        
        return jsonify({
            'course_code': course_code.upper(),
            'total': total,
            'submitted': submitted,
            'unsubmitted': unsubmitted,
            'submission_rate': f"{(submitted/total*100):.1f}%" if total > 0 else "0%"
        }), 200
        
    except Exception as e:
        return jsonify(ApiResponse(
            success=False,
            message="Failed to retrieve course statistics",
            errors=[str(e)]
        ).dict()), 400