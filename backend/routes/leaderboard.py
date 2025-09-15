"""
Leaderboard Routes for Smart Waste Management Portal

This module handles leaderboard generation and ranking display.
"""

from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, desc

from models import db, WasteScan, Student

leaderboard_bp = Blueprint('leaderboard', __name__)


@leaderboard_bp.route('/', methods=['GET'])
def get_leaderboard():
    """
    Get leaderboard rankings.
    
    Query parameters:
    - period: 'all', 'month', 'week' (default: 'month')
    - limit: Number of top entries (default: 50, max: 200)
    - student_id: Specific student position (optional)
    
    TODO: Add different ranking criteria (points, weight, frequency)
    TODO: Implement leaderboard caching for performance
    TODO: Add achievements and badges system
    """
    try:
        # Get query parameters
        period = request.args.get('period', 'month')
        limit = min(int(request.args.get('limit', 50)), 200)
        specific_student_id = request.args.get('student_id')
        
        # Determine time filter
        now = datetime.utcnow()
        start_date = None
        
        if period == 'week':
            start_date = now - timedelta(days=7)
        elif period == 'month':
            start_date = now - timedelta(days=30)
        elif period == 'year':
            start_date = now - timedelta(days=365)
        # 'all' period has no start_date filter
        
        # Build base query
        query = db.session.query(
            Student.id,
            Student.name,
            Student.email,
            func.count(WasteScan.id).label('scan_count'),
            func.sum(WasteScan.points_awarded).label('total_points'),
            func.sum(WasteScan.estimated_weight).label('total_weight')
        ).join(WasteScan, Student.id == WasteScan.student_id)\
         .filter(Student.is_active == True, Student.is_verified == True)
        
        # Apply time filter
        if start_date:
            query = query.filter(WasteScan.timestamp >= start_date)
        
        # Group by student and order by total points (or scan count as fallback)
        leaderboard_query = query.group_by(Student.id, Student.name, Student.email)\
                                 .order_by(desc('total_points'), desc('scan_count'))
        
        # Get top entries
        top_entries = leaderboard_query.limit(limit).all()
        
        # Format leaderboard data
        leaderboard = []
        for i, entry in enumerate(top_entries, 1):
            leaderboard.append({
                'rank': i,
                'student_id': entry.id,
                'name': entry.name,
                'email': entry.email,
                'scan_count': entry.scan_count,
                'total_points': entry.total_points or 0,
                'total_weight': float(entry.total_weight or 0),
                'average_weight_per_scan': float(entry.total_weight or 0) / entry.scan_count if entry.scan_count > 0 else 0
            })
        
        response = {
            'leaderboard': leaderboard,
            'period': period,
            'total_entries': len(leaderboard),
            'generated_at': now.isoformat()
        }
        
        # If specific student requested, find their position
        if specific_student_id:
            try:
                student_id = int(specific_student_id)
                
                # Get all entries to find position
                all_entries = leaderboard_query.all()
                student_position = None
                student_data = None
                
                for i, entry in enumerate(all_entries, 1):
                    if entry.id == student_id:
                        student_position = i
                        student_data = {
                            'rank': i,
                            'student_id': entry.id,
                            'name': entry.name,
                            'email': entry.email,
                            'scan_count': entry.scan_count,
                            'total_points': entry.total_points or 0,
                            'total_weight': float(entry.total_weight or 0),
                            'average_weight_per_scan': float(entry.total_weight or 0) / entry.scan_count if entry.scan_count > 0 else 0
                        }
                        break
                
                response['student_position'] = student_data
                
            except ValueError:
                pass  # Invalid student_id format, ignore
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get leaderboard: {str(e)}'}), 500


@leaderboard_bp.route('/my-position', methods=['GET'])
@jwt_required()
def get_my_position():
    """
    Get current student's leaderboard position.
    
    TODO: Add rank change tracking over time
    TODO: Implement position change notifications
    """
    try:
        # Verify student access
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims.get('type') != 'student':
            return jsonify({'error': 'Student access required'}), 403
        
        student_id = int(current_user_id)
        period = request.args.get('period', 'month')
        
        # Get student's position from leaderboard
        leaderboard_response = get_leaderboard()
        leaderboard_data = leaderboard_response[0].get_json()
        
        # Find student in leaderboard
        student_position = None
        for entry in leaderboard_data.get('leaderboard', []):
            if entry['student_id'] == student_id:
                student_position = entry
                break
        
        if not student_position:
            # Student not in top entries, calculate position manually
            return jsonify({
                'message': 'Not in top rankings for this period',
                'rank': None,
                'period': period
            }), 200
        
        return jsonify({
            'position': student_position,
            'period': period
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get position: {str(e)}'}), 500


@leaderboard_bp.route('/stats', methods=['GET'])
def get_leaderboard_stats():
    """
    Get general leaderboard statistics.
    
    TODO: Add trend analysis and growth metrics
    TODO: Implement competitive insights
    """
    try:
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
        
        # Build base query
        query = WasteScan.query
        if start_date:
            query = query.filter(WasteScan.timestamp >= start_date)
        
        # Calculate statistics
        total_scans = query.count()
        total_points = db.session.query(func.sum(WasteScan.points_awarded))\
            .filter(WasteScan.timestamp >= start_date if start_date else True)\
            .scalar() or 0
        total_weight = db.session.query(func.sum(WasteScan.estimated_weight))\
            .filter(WasteScan.timestamp >= start_date if start_date else True)\
            .scalar() or 0
        
        # Active participants
        active_students = db.session.query(func.count(func.distinct(WasteScan.student_id)))\
            .filter(WasteScan.timestamp >= start_date if start_date else True)\
            .scalar() or 0
        
        # Average scans per student
        avg_scans_per_student = total_scans / active_students if active_students > 0 else 0
        
        # Top performer stats
        top_performer = db.session.query(
            Student.name,
            func.count(WasteScan.id).label('scan_count'),
            func.sum(WasteScan.points_awarded).label('total_points')
        ).join(WasteScan, Student.id == WasteScan.student_id)\
         .filter(Student.is_active == True, Student.is_verified == True)
        
        if start_date:
            top_performer = top_performer.filter(WasteScan.timestamp >= start_date)
        
        top_performer = top_performer.group_by(Student.id, Student.name)\
                                   .order_by(desc('total_points'))\
                                   .first()
        
        return jsonify({
            'period': period,
            'total_scans': total_scans,
            'total_points': total_points,
            'total_weight': float(total_weight),
            'active_students': active_students,
            'average_scans_per_student': round(avg_scans_per_student, 2),
            'top_performer': {
                'name': top_performer.name if top_performer else None,
                'scan_count': top_performer.scan_count if top_performer else 0,
                'total_points': top_performer.total_points if top_performer else 0
            } if top_performer else None,
            'generated_at': now.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get leaderboard stats: {str(e)}'}), 500


@leaderboard_bp.route('/achievements', methods=['GET'])
@jwt_required()
def get_achievements():
    """
    Get student achievements and badges.
    
    TODO: Implement comprehensive achievement system
    TODO: Add milestone tracking and rewards
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims.get('type') != 'student':
            return jsonify({'error': 'Student access required'}), 403
        
        student_id = int(current_user_id)
        
        # Get student's scan statistics
        total_scans = WasteScan.query.filter_by(student_id=student_id).count()
        total_points = db.session.query(func.sum(WasteScan.points_awarded))\
            .filter_by(student_id=student_id).scalar() or 0
        total_weight = db.session.query(func.sum(WasteScan.estimated_weight))\
            .filter_by(student_id=student_id).scalar() or 0
        
        # Different waste types scanned
        waste_types = db.session.query(func.count(func.distinct(WasteScan.waste_type)))\
            .filter_by(student_id=student_id)\
            .filter(WasteScan.waste_type.isnot(None))\
            .scalar() or 0
        
        # Different dustbins used
        unique_dustbins = db.session.query(func.count(func.distinct(WasteScan.dustbin_id)))\
            .filter_by(student_id=student_id).scalar() or 0
        
        # Calculate achievements
        achievements = []
        
        # Scan-based achievements
        if total_scans >= 1:
            achievements.append({
                'id': 'first_scan',
                'title': 'First Steps',
                'description': 'Completed your first waste scan',
                'icon': '🌱',
                'unlocked': True
            })
        
        if total_scans >= 10:
            achievements.append({
                'id': 'regular_user',
                'title': 'Regular Recycler',
                'description': 'Completed 10 waste scans',
                'icon': '♻️',
                'unlocked': True
            })
        
        if total_scans >= 50:
            achievements.append({
                'id': 'eco_warrior',
                'title': 'Eco Warrior',
                'description': 'Completed 50 waste scans',
                'icon': '🌍',
                'unlocked': True
            })
        
        if total_scans >= 100:
            achievements.append({
                'id': 'green_champion',
                'title': 'Green Champion',
                'description': 'Completed 100 waste scans',
                'icon': '🏆',
                'unlocked': True
            })
        
        # Diversity achievements
        if waste_types >= 3:
            achievements.append({
                'id': 'waste_expert',
                'title': 'Waste Expert',
                'description': 'Scanned 3 different types of waste',
                'icon': '🎯',
                'unlocked': True
            })
        
        if unique_dustbins >= 5:
            achievements.append({
                'id': 'explorer',
                'title': 'Campus Explorer',
                'description': 'Used 5 different dustbins',
                'icon': '🗺️',
                'unlocked': True
            })
        
        # Points-based achievements
        if total_points >= 100:
            achievements.append({
                'id': 'point_collector',
                'title': 'Point Collector',
                'description': 'Earned 100 points',
                'icon': '💎',
                'unlocked': True
            })
        
        return jsonify({
            'achievements': achievements,
            'stats': {
                'total_scans': total_scans,
                'total_points': total_points,
                'total_weight': float(total_weight),
                'waste_types_tried': waste_types,
                'unique_dustbins_used': unique_dustbins
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get achievements: {str(e)}'}), 500


@leaderboard_bp.route('/weekly-challenge', methods=['GET'])
def get_weekly_challenge():
    """
    Get current weekly challenge information.
    
    TODO: Implement dynamic weekly challenges
    TODO: Add challenge progression tracking
    """
    try:
        # Calculate week start (Monday)
        now = datetime.utcnow()
        days_since_monday = now.weekday()
        week_start = now - timedelta(days=days_since_monday)
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=7)
        
        # Get weekly leaderboard
        weekly_leaders = db.session.query(
            Student.id,
            Student.name,
            func.count(WasteScan.id).label('scan_count'),
            func.sum(WasteScan.points_awarded).label('total_points')
        ).join(WasteScan, Student.id == WasteScan.student_id)\
         .filter(Student.is_active == True, Student.is_verified == True)\
         .filter(WasteScan.timestamp >= week_start)\
         .filter(WasteScan.timestamp < week_end)\
         .group_by(Student.id, Student.name)\
         .order_by(desc('total_points'))\
         .limit(10).all()
        
        # Challenge target (dynamic based on participation)
        total_weekly_scans = WasteScan.query.filter(
            WasteScan.timestamp >= week_start,
            WasteScan.timestamp < week_end
        ).count()
        
        return jsonify({
            'week_start': week_start.isoformat(),
            'week_end': week_end.isoformat(),
            'challenge_target': 'Be in top 10 weekly recyclers',
            'total_weekly_scans': total_weekly_scans,
            'weekly_leaders': [{
                'rank': i + 1,
                'student_id': leader.id,
                'name': leader.name,
                'scan_count': leader.scan_count,
                'total_points': leader.total_points or 0
            } for i, leader in enumerate(weekly_leaders)]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get weekly challenge: {str(e)}'}), 500
