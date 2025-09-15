"""
Admin Routes for Smart Waste Management Portal

This module handles administrative functions and dashboard.
"""

import csv
import io
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, desc
from werkzeug.utils import secure_filename

from models import db, Student, Dustbin, WasteScan, Admin

admin_bp = Blueprint('admin', __name__)


def require_admin():
    """Decorator helper to ensure admin access."""
    claims = get_jwt()
    if claims.get('type') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    return None


@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """
    Get admin dashboard statistics.
    
    TODO: Add real-time metrics with caching
    TODO: Implement dashboard customization
    TODO: Add alert notifications for admin
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        # Time periods for comparison
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        seven_days_ago = now - timedelta(days=7)
        twenty_four_hours_ago = now - timedelta(hours=24)
        
        # User statistics
        total_students = Student.query.count()
        active_students = Student.query.filter_by(is_active=True, is_verified=True).count()
        new_students_30d = Student.query.filter(Student.created_at >= thirty_days_ago).count()
        
        # Dustbin statistics
        total_dustbins = Dustbin.query.count()
        active_dustbins = Dustbin.query.filter_by(is_active=True).count()
        dustbins_by_type = db.session.query(
            Dustbin.dustbin_type,
            func.count(Dustbin.id).label('count')
        ).filter_by(is_active=True).group_by(Dustbin.dustbin_type).all()
        
        # Scan statistics
        total_scans = WasteScan.query.count()
        scans_30d = WasteScan.query.filter(WasteScan.timestamp >= thirty_days_ago).count()
        scans_7d = WasteScan.query.filter(WasteScan.timestamp >= seven_days_ago).count()
        scans_24h = WasteScan.query.filter(WasteScan.timestamp >= twenty_four_hours_ago).count()
        
        # Top performers
        top_students = db.session.query(
            Student.name,
            Student.email,
            func.count(WasteScan.id).label('scan_count'),
            func.sum(WasteScan.points_awarded).label('total_points')
        ).join(WasteScan, Student.id == WasteScan.student_id)\
         .filter(Student.is_active == True, Student.is_verified == True)\
         .filter(WasteScan.timestamp >= thirty_days_ago)\
         .group_by(Student.id, Student.name, Student.email)\
         .order_by(desc('total_points'))\
         .limit(5).all()
        
        # Most used dustbins
        top_dustbins = db.session.query(
            Dustbin.location,
            Dustbin.dustbin_type,
            func.count(WasteScan.id).label('scan_count')
        ).join(WasteScan, Dustbin.id == WasteScan.dustbin_id)\
         .filter(WasteScan.timestamp >= thirty_days_ago)\
         .group_by(Dustbin.id, Dustbin.location, Dustbin.dustbin_type)\
         .order_by(desc('scan_count'))\
         .limit(5).all()
        
        # Daily scan trend for last 7 days
        daily_scans = []
        for i in range(7):
            day = now - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            count = WasteScan.query.filter(
                WasteScan.timestamp >= day_start,
                WasteScan.timestamp < day_end
            ).count()
            
            daily_scans.append({
                'date': day_start.strftime('%Y-%m-%d'),
                'count': count
            })
        
        daily_scans.reverse()  # Show chronologically
        
        return jsonify({
            'user_stats': {
                'total_students': total_students,
                'active_students': active_students,
                'new_students_30d': new_students_30d,
                'verification_rate': (active_students / total_students * 100) if total_students > 0 else 0
            },
            'dustbin_stats': {
                'total_dustbins': total_dustbins,
                'active_dustbins': active_dustbins,
                'dustbins_by_type': {dt[0]: dt[1] for dt in dustbins_by_type}
            },
            'scan_stats': {
                'total_scans': total_scans,
                'scans_30d': scans_30d,
                'scans_7d': scans_7d,
                'scans_24h': scans_24h,
                'daily_trend': daily_scans
            },
            'top_performers': [{
                'name': student.name,
                'email': student.email,
                'scan_count': student.scan_count,
                'total_points': student.total_points or 0
            } for student in top_students],
            'top_dustbins': [{
                'location': dustbin.location,
                'type': dustbin.dustbin_type,
                'scan_count': dustbin.scan_count
            } for dustbin in top_dustbins],
            'generated_at': now.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get dashboard: {str(e)}'}), 500


@admin_bp.route('/students', methods=['GET'])
@jwt_required()
def list_students():
    """
    List all students with filtering and pagination.
    
    TODO: Add student activity monitoring
    TODO: Implement student communication tools
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        # Query parameters
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', 50)), 200)
        search = request.args.get('search', '').strip()
        is_verified = request.args.get('verified')
        is_active = request.args.get('active')
        
        # Build query
        query = Student.query
        
        if search:
            query = query.filter(
                (Student.name.ilike(f'%{search}%')) |
                (Student.email.ilike(f'%{search}%'))
            )
        
        if is_verified is not None:
            verified = is_verified.lower() == 'true'
            query = query.filter(Student.is_verified == verified)
        
        if is_active is not None:
            active = is_active.lower() == 'true'
            query = query.filter(Student.is_active == active)
        
        # Execute paginated query
        students = query.order_by(Student.created_at.desc())\
                       .paginate(page=page, per_page=per_page, error_out=False)
        
        # Add scan counts for each student
        students_data = []
        for student in students.items:
            student_dict = student.to_dict()
            scan_count = WasteScan.query.filter_by(student_id=student.id).count()
            points = db.session.query(func.sum(WasteScan.points_awarded))\
                .filter_by(student_id=student.id).scalar() or 0
            
            student_dict['scan_count'] = scan_count
            student_dict['total_points'] = points
            students_data.append(student_dict)
        
        return jsonify({
            'students': students_data,
            'pagination': {
                'page': page,
                'pages': students.pages,
                'per_page': per_page,
                'total': students.total,
                'has_next': students.has_next,
                'has_prev': students.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to list students: {str(e)}'}), 500


@admin_bp.route('/students/<int:student_id>', methods=['PUT'])
@jwt_required()
def update_student(student_id):
    """
    Update student information and status.
    
    TODO: Add student notification for status changes
    TODO: Implement student account recovery options
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'name' in data:
            student.name = data['name'].strip()
        
        if 'phone' in data:
            student.phone = data['phone'].strip() if data['phone'] else None
        
        if 'is_verified' in data:
            student.is_verified = bool(data['is_verified'])
        
        if 'is_active' in data:
            student.is_active = bool(data['is_active'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Student updated successfully',
            'student': student.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update student: {str(e)}'}), 500


@admin_bp.route('/export/scans', methods=['GET'])
@jwt_required()
def export_scans():
    """
    Export scan data as CSV.
    
    TODO: Add Excel export format
    TODO: Implement scheduled export reports
    TODO: Add data filtering options for export
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        # Query parameters for filtering
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        dustbin_id = request.args.get('dustbin_id')
        student_id = request.args.get('student_id')
        
        # Build query
        query = db.session.query(
            WasteScan.id,
            WasteScan.timestamp,
            Student.name.label('student_name'),
            Student.email.label('student_email'),
            Dustbin.location.label('dustbin_location'),
            Dustbin.dustbin_type,
            WasteScan.waste_type,
            WasteScan.estimated_weight,
            WasteScan.points_awarded,
            WasteScan.is_verified
        ).join(Student, WasteScan.student_id == Student.id)\
         .join(Dustbin, WasteScan.dustbin_id == Dustbin.id)
        
        # Apply filters
        if start_date:
            try:
                start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
                query = query.filter(WasteScan.timestamp >= start_datetime)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        if end_date:
            try:
                end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
                query = query.filter(WasteScan.timestamp < end_datetime)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        if dustbin_id:
            query = query.filter(WasteScan.dustbin_id == dustbin_id)
        
        if student_id:
            query = query.filter(WasteScan.student_id == int(student_id))
        
        # Execute query
        scans = query.order_by(WasteScan.timestamp.desc()).all()
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Scan ID', 'Timestamp', 'Student Name', 'Student Email',
            'Dustbin Location', 'Dustbin Type', 'Waste Type',
            'Estimated Weight (kg)', 'Points Awarded', 'Verified'
        ])
        
        # Write data
        for scan in scans:
            writer.writerow([
                scan.id,
                scan.timestamp.isoformat(),
                scan.student_name,
                scan.student_email,
                scan.dustbin_location,
                scan.dustbin_type,
                scan.waste_type or '',
                scan.estimated_weight or '',
                scan.points_awarded,
                'Yes' if scan.is_verified else 'No'
            ])
        
        # Prepare file for download
        output.seek(0)
        file_data = io.BytesIO()
        file_data.write(output.getvalue().encode('utf-8'))
        file_data.seek(0)
        
        filename = f"waste_scans_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return send_file(
            file_data,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': f'Failed to export scans: {str(e)}'}), 500


@admin_bp.route('/export/leaderboard', methods=['GET'])
@jwt_required()
def export_leaderboard():
    """
    Export leaderboard data as CSV.
    
    TODO: Add different ranking criteria exports
    TODO: Implement automated report generation
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        period = request.args.get('period', 'month')
        
        # Determine time filter
        now = datetime.utcnow()
        start_date = None
        
        if period == 'week':
            start_date = now - timedelta(days=7)
        elif period == 'month':
            start_date = now - timedelta(days=30)
        elif period == 'year':
            start_date = now - timedelta(days=365)
        
        # Build leaderboard query
        query = db.session.query(
            Student.id,
            Student.name,
            Student.email,
            func.count(WasteScan.id).label('scan_count'),
            func.sum(WasteScan.points_awarded).label('total_points'),
            func.sum(WasteScan.estimated_weight).label('total_weight')
        ).join(WasteScan, Student.id == WasteScan.student_id)\
         .filter(Student.is_active == True, Student.is_verified == True)
        
        if start_date:
            query = query.filter(WasteScan.timestamp >= start_date)
        
        leaderboard = query.group_by(Student.id, Student.name, Student.email)\
                          .order_by(desc('total_points'), desc('scan_count'))\
                          .all()
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Rank', 'Student ID', 'Name', 'Email', 'Scan Count',
            'Total Points', 'Total Weight (kg)', 'Avg Weight per Scan'
        ])
        
        # Write data
        for i, entry in enumerate(leaderboard, 1):
            avg_weight = (entry.total_weight or 0) / entry.scan_count if entry.scan_count > 0 else 0
            writer.writerow([
                i,
                entry.id,
                entry.name,
                entry.email,
                entry.scan_count,
                entry.total_points or 0,
                round(entry.total_weight or 0, 2),
                round(avg_weight, 2)
            ])
        
        # Prepare file for download
        output.seek(0)
        file_data = io.BytesIO()
        file_data.write(output.getvalue().encode('utf-8'))
        file_data.seek(0)
        
        filename = f"leaderboard_{period}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return send_file(
            file_data,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': f'Failed to export leaderboard: {str(e)}'}), 500


@admin_bp.route('/analytics', methods=['GET'])
@jwt_required()
def get_analytics():
    """
    Get detailed analytics for admin dashboard.
    
    TODO: Add predictive analytics
    TODO: Implement custom date range analytics
    TODO: Add waste impact calculations
    """
    try:
        admin_check = require_admin()
        if admin_check:
            return admin_check
        
        # Time ranges for analysis
        now = datetime.utcnow()
        periods = {
            '7d': now - timedelta(days=7),
            '30d': now - timedelta(days=30),
            '90d': now - timedelta(days=90),
            '1y': now - timedelta(days=365)
        }
        
        analytics = {}
        
        # Scan trends by period
        scan_trends = {}
        for period_name, start_date in periods.items():
            count = WasteScan.query.filter(WasteScan.timestamp >= start_date).count()
            scan_trends[period_name] = count
        
        analytics['scan_trends'] = scan_trends
        
        # User engagement trends
        engagement_trends = {}
        for period_name, start_date in periods.items():
            active_users = db.session.query(func.count(func.distinct(WasteScan.student_id)))\
                .filter(WasteScan.timestamp >= start_date).scalar() or 0
            engagement_trends[period_name] = active_users
        
        analytics['engagement_trends'] = engagement_trends
        
        # Waste type distribution (last 30 days)
        waste_distribution = db.session.query(
            WasteScan.waste_type,
            func.count(WasteScan.id).label('count')
        ).filter(WasteScan.timestamp >= periods['30d'])\
         .group_by(WasteScan.waste_type)\
         .all()
        
        analytics['waste_type_distribution'] = {
            wt[0] if wt[0] else 'unspecified': wt[1] for wt in waste_distribution
        }
        
        # Dustbin usage analysis
        dustbin_usage = db.session.query(
            Dustbin.dustbin_type,
            func.count(WasteScan.id).label('scan_count'),
            func.avg(WasteScan.points_awarded).label('avg_points')
        ).join(WasteScan, Dustbin.id == WasteScan.dustbin_id)\
         .filter(WasteScan.timestamp >= periods['30d'])\
         .group_by(Dustbin.dustbin_type)\
         .all()
        
        analytics['dustbin_usage'] = {
            usage.dustbin_type: {
                'scan_count': usage.scan_count,
                'avg_points': round(float(usage.avg_points), 2)
            } for usage in dustbin_usage
        }
        
        # Peak hours analysis (last 7 days)
        hourly_scans = db.session.query(
            func.extract('hour', WasteScan.timestamp).label('hour'),
            func.count(WasteScan.id).label('count')
        ).filter(WasteScan.timestamp >= periods['7d'])\
         .group_by(func.extract('hour', WasteScan.timestamp))\
         .order_by('hour')\
         .all()
        
        analytics['peak_hours'] = {
            int(hour.hour): hour.count for hour in hourly_scans
        }
        
        return jsonify({
            'analytics': analytics,
            'generated_at': now.isoformat(),
            'period_ranges': {k: v.isoformat() for k, v in periods.items()}
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get analytics: {str(e)}'}), 500


@admin_bp.route('/create-admin', methods=['POST'])
@jwt_required()
def create_admin():
    """
    Create new admin user (super admin only).
    
    TODO: Add admin role hierarchy
    TODO: Implement admin invitation system
    """
    try:
        # Check if current user is super admin
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        current_admin = Admin.query.get(int(current_user_id))
        if not current_admin or current_admin.role != 'super_admin':
            return jsonify({'error': 'Super admin access required'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email', '').strip().lower()
        name = data.get('name', '').strip()
        password = data.get('password', '')
        role = data.get('role', 'admin').strip()
        
        # Validation
        if not email or not name or not password:
            return jsonify({'error': 'Email, name, and password are required'}), 400
        
        if role not in ['admin', 'super_admin']:
            return jsonify({'error': 'Invalid role'}), 400
        
        # Check if admin already exists
        existing_admin = Admin.query.filter_by(email=email).first()
        if existing_admin:
            return jsonify({'error': 'Admin with this email already exists'}), 400
        
        # Create new admin
        new_admin = Admin(
            email=email,
            name=name,
            role=role,
            created_by=current_admin.id
        )
        new_admin.set_password(password)
        
        db.session.add(new_admin)
        db.session.commit()
        
        return jsonify({
            'message': 'Admin created successfully',
            'admin': new_admin.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create admin: {str(e)}'}), 500
