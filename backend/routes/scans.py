"""
Scan Routes for Smart Waste Management Portal

This module handles waste disposal scan logging and tracking.
"""

from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func

from models import db, WasteScan, Dustbin, Student

scans_bp = Blueprint('scans', __name__)


@scans_bp.route('/', methods=['POST'])
@jwt_required()
def create_scan():
    """
    Log a new waste disposal scan.
    
    Expected JSON:
    {
        "dustbin_id": "uuid-string",
        "waste_type": "plastic",  // optional
        "estimated_weight": 0.5,  // optional, in kg
        "photo_path": "/path/to/photo"  // optional
    }
    
    TODO: Add photo upload handling
    TODO: Implement scan verification mechanisms
    TODO: Add geolocation validation
    """
    try:
        # FIX: Add debug logging
        current_app.logger.info(f"Scan creation request received from {request.remote_addr}")
        
        # Get current student
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        current_app.logger.info(f"JWT claims: {claims}, user_id: {current_user_id}")
        
        if claims.get('type') != 'student':
            current_app.logger.warning(f"Non-student access attempt: {claims.get('type')}")
            return jsonify({'error': 'Student access required'}), 403
        
        student = Student.query.get(int(current_user_id))
        if not student or not student.is_verified or not student.is_active:
            current_app.logger.warning(f"Invalid student: {current_user_id}, found: {student}")
            return jsonify({'error': 'Student not found or not verified'}), 404
        
        data = request.get_json()
        current_app.logger.info(f"Scan data: {data}")
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        dustbin_id = data.get('dustbin_id', '').strip()
        waste_type = data.get('waste_type', '').strip() if data.get('waste_type') else None
        estimated_weight = data.get('estimated_weight')
        photo_path = data.get('photo_path', '').strip() if data.get('photo_path') else None
        
        # Basic validation
        if not dustbin_id:
            return jsonify({'error': 'Dustbin ID is required'}), 400
        
        # Verify dustbin exists and is active
        dustbin = Dustbin.query.get(dustbin_id)
        if not dustbin:
            return jsonify({'error': 'Dustbin not found'}), 404
        
        if not dustbin.is_active:
            return jsonify({'error': 'Dustbin is not active'}), 400
        
        # Check for duplicate scans (prevent spam)
        # Allow only one scan per student per dustbin per minute
        one_minute_ago = datetime.utcnow() - timedelta(minutes=1)
        recent_scan = WasteScan.query.filter_by(
            dustbin_id=dustbin_id,
            student_id=student.id
        ).filter(WasteScan.timestamp > one_minute_ago).first()
        
        if recent_scan:
            return jsonify({'error': 'You have already scanned this dustbin recently. Please wait before scanning again.'}), 429
        
        # Calculate points (basic implementation)
        points_awarded = 1  # Base points
        if waste_type in ['recyclable', 'organic']:
            points_awarded = 2  # Bonus for eco-friendly waste
        
        # Get client information for tracking
        ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        user_agent = request.headers.get('User-Agent', '')
        
        # Create scan record
        scan = WasteScan(
            dustbin_id=dustbin_id,
            student_id=student.id,
            waste_type=waste_type,
            estimated_weight=estimated_weight,
            points_awarded=points_awarded,
            photo_path=photo_path,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        db.session.add(scan)
        db.session.commit()
        
        # FIX: Add success logging
        current_app.logger.info(f"Scan created successfully: ID={scan.id}, Student={student.id}, Dustbin={dustbin_id}, Points={points_awarded}")
        
        return jsonify({
            'message': 'Scan logged successfully',
            'scan': scan.to_dict(),
            'points_awarded': points_awarded
        }), 201
        
    except Exception as e:
        db.session.rollback()
        # FIX: Add error logging
        current_app.logger.error(f"Scan creation failed: {str(e)}")
        return jsonify({'error': f'Failed to create scan: {str(e)}'}), 500


@scans_bp.route('/', methods=['GET'])
@jwt_required()
def list_scans():
    """
    List scans with filtering options.
    
    Query parameters:
    - student_id: Filter by student (admin only)
    - dustbin_id: Filter by dustbin
    - start_date: Filter from date (YYYY-MM-DD)
    - end_date: Filter to date (YYYY-MM-DD)
    - limit: Number of results (default 50, max 200)
    - offset: Pagination offset
    
    TODO: Add advanced filtering by waste type
    TODO: Implement scan aggregation views
    TODO: Add CSV export functionality
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_type = claims.get('type')
        
        # Build base query
        query = WasteScan.query
        
        # Students can only see their own scans, admins can see all
        if user_type == 'student':
            query = query.filter(WasteScan.student_id == int(current_user_id))
        elif user_type != 'admin':
            return jsonify({'error': 'Access denied'}), 403
        
        # Apply filters
        student_id = request.args.get('student_id')
        if student_id and user_type == 'admin':
            query = query.filter(WasteScan.student_id == int(student_id))
        
        dustbin_id = request.args.get('dustbin_id')
        if dustbin_id:
            query = query.filter(WasteScan.dustbin_id == dustbin_id)
        
        # Date range filtering
        start_date = request.args.get('start_date')
        if start_date:
            try:
                start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
                query = query.filter(WasteScan.timestamp >= start_datetime)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        end_date = request.args.get('end_date')
        if end_date:
            try:
                end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
                query = query.filter(WasteScan.timestamp < end_datetime)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        # Pagination
        limit = min(int(request.args.get('limit', 50)), 200)
        offset = int(request.args.get('offset', 0))
        
        # Execute query with pagination
        total_scans = query.count()
        scans = query.order_by(WasteScan.timestamp.desc())\
                    .offset(offset)\
                    .limit(limit)\
                    .all()
        
        return jsonify({
            'scans': [scan.to_dict() for scan in scans],
            'total': total_scans,
            'limit': limit,
            'offset': offset
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to list scans: {str(e)}'}), 500


@scans_bp.route('/<int:scan_id>', methods=['GET'])
@jwt_required()
def get_scan(scan_id):
    """
    Get specific scan details.
    
    TODO: Add scan verification status
    TODO: Include related photos and metadata
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_type = claims.get('type')
        
        scan = WasteScan.query.get(scan_id)
        if not scan:
            return jsonify({'error': 'Scan not found'}), 404
        
        # Students can only see their own scans, admins can see all
        if user_type == 'student' and scan.student_id != int(current_user_id):
            return jsonify({'error': 'Access denied'}), 403
        elif user_type not in ['student', 'admin']:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({'scan': scan.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get scan: {str(e)}'}), 500


@scans_bp.route('/<int:scan_id>', methods=['PUT'])
@jwt_required()
def update_scan(scan_id):
    """
    Update scan information (admin only).
    
    TODO: Add scan verification workflow
    TODO: Implement change tracking for auditing
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        scan = WasteScan.query.get(scan_id)
        if not scan:
            return jsonify({'error': 'Scan not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'waste_type' in data:
            scan.waste_type = data['waste_type']
        
        if 'estimated_weight' in data:
            scan.estimated_weight = data['estimated_weight']
        
        if 'points_awarded' in data:
            scan.points_awarded = data['points_awarded']
        
        if 'is_verified' in data:
            scan.is_verified = bool(data['is_verified'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Scan updated successfully',
            'scan': scan.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update scan: {str(e)}'}), 500


@scans_bp.route('/<int:scan_id>', methods=['DELETE'])
@jwt_required()
def delete_scan(scan_id):
    """
    Delete scan record (admin only).
    
    TODO: Add soft delete option
    TODO: Implement scan deletion approval workflow
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        scan = WasteScan.query.get(scan_id)
        if not scan:
            return jsonify({'error': 'Scan not found'}), 404
        
        db.session.delete(scan)
        db.session.commit()
        
        return jsonify({'message': 'Scan deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete scan: {str(e)}'}), 500


@scans_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_scan_stats():
    """
    Get scan statistics for dashboard.
    
    TODO: Add time-based trend analysis
    TODO: Implement real-time statistics with caching
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_type = claims.get('type')
        
        # Base statistics
        stats = {}
        
        if user_type == 'student':
            # Student-specific statistics
            student_id = int(current_user_id)
            
            total_scans = WasteScan.query.filter_by(student_id=student_id).count()
            total_points = db.session.query(func.sum(WasteScan.points_awarded))\
                .filter_by(student_id=student_id).scalar() or 0
            
            # Last 30 days statistics
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_scans = WasteScan.query.filter_by(student_id=student_id)\
                .filter(WasteScan.timestamp >= thirty_days_ago).count()
            
            # Waste type breakdown
            waste_types = db.session.query(
                WasteScan.waste_type,
                func.count(WasteScan.id).label('count')
            ).filter_by(student_id=student_id)\
             .group_by(WasteScan.waste_type)\
             .all()
            
            stats = {
                'total_scans': total_scans,
                'total_points': total_points,
                'recent_scans_30_days': recent_scans,
                'waste_types': {wt[0] if wt[0] else 'unspecified': wt[1] for wt in waste_types}
            }
            
        elif user_type == 'admin':
            # Admin-wide statistics
            total_scans = WasteScan.query.count()
            total_points = db.session.query(func.sum(WasteScan.points_awarded)).scalar() or 0
            unique_students = db.session.query(func.count(func.distinct(WasteScan.student_id))).scalar()
            unique_dustbins = db.session.query(func.count(func.distinct(WasteScan.dustbin_id))).scalar()
            
            # Last 30 days statistics
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_scans = WasteScan.query.filter(WasteScan.timestamp >= thirty_days_ago).count()
            
            # Top waste types
            waste_types = db.session.query(
                WasteScan.waste_type,
                func.count(WasteScan.id).label('count')
            ).group_by(WasteScan.waste_type)\
             .order_by(func.count(WasteScan.id).desc())\
             .limit(5).all()
            
            # Daily scan counts for last 7 days
            daily_scans = []
            for i in range(7):
                day = datetime.utcnow() - timedelta(days=i)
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
            
            stats = {
                'total_scans': total_scans,
                'total_points': total_points,
                'unique_students': unique_students,
                'unique_dustbins': unique_dustbins,
                'recent_scans_30_days': recent_scans,
                'top_waste_types': {wt[0] if wt[0] else 'unspecified': wt[1] for wt in waste_types},
                'daily_scans_last_7_days': daily_scans
            }
        
        else:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get scan stats: {str(e)}'}), 500


@scans_bp.route('/recent', methods=['GET'])
@jwt_required()
def get_recent_scans():
    """
    Get recent scans for dashboard display.
    
    TODO: Add real-time updates via WebSocket
    TODO: Implement scan highlighting for achievements
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_type = claims.get('type')
        
        limit = min(int(request.args.get('limit', 10)), 50)
        
        # Build query based on user type
        if user_type == 'student':
            scans = WasteScan.query.filter_by(student_id=int(current_user_id))\
                .order_by(WasteScan.timestamp.desc())\
                .limit(limit).all()
        elif user_type == 'admin':
            scans = WasteScan.query.order_by(WasteScan.timestamp.desc())\
                .limit(limit).all()
        else:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({
            'recent_scans': [scan.to_dict() for scan in scans]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get recent scans: {str(e)}'}), 500
