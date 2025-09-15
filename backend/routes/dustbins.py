"""
Dustbin Routes for Smart Waste Management Portal

This module handles dustbin registration, QR code generation, and management.
"""

import os
import uuid
from flask import Blueprint, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from werkzeug.utils import secure_filename

from models import db, Dustbin, WasteScan

dustbins_bp = Blueprint('dustbins', __name__)


@dustbins_bp.route('/', methods=['POST'])
@jwt_required()
def create_dustbin():
    """
    Create new dustbin with QR code generation.
    
    Expected JSON:
    {
        "location": "Library Building, Floor 2",
        "description": "Near the entrance",
        "dustbin_type": "recyclable",  // general, recyclable, organic
        "latitude": 40.7128,
        "longitude": -74.0060,
        "capacity": 100  // in liters
    }
    
    TODO: Add location validation
    TODO: Implement bulk dustbin creation
    TODO: Add dustbin capacity monitoring
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        location = data.get('location', '').strip()
        description = data.get('description', '').strip()
        dustbin_type = data.get('dustbin_type', 'general').strip()
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        capacity = data.get('capacity')
        
        # Basic validation
        if not location:
            return jsonify({'error': 'Location is required'}), 400
        
        if dustbin_type not in ['general', 'recyclable', 'organic']:
            return jsonify({'error': 'Invalid dustbin type'}), 400
        
        # Generate unique dustbin ID
        dustbin_id = str(uuid.uuid4())
        
        # Create dustbin record
        dustbin = Dustbin(
            id=dustbin_id,
            location=location,
            description=description,
            dustbin_type=dustbin_type,
            latitude=latitude,
            longitude=longitude,
            capacity=capacity
        )
        
        # Generate QR code
        try:
            base_url = request.host_url.rstrip('/')
            qr_path = current_app.qr_service.generate_qr_code(dustbin_id, base_url)
            dustbin.qr_code_path = qr_path
        except Exception as e:
            print(f"QR code generation failed: {str(e)}")
            # Continue without QR code - can be generated later
        
        db.session.add(dustbin)
        db.session.commit()
        
        return jsonify({
            'message': 'Dustbin created successfully',
            'dustbin': dustbin.to_dict(),
            'qr_code_url': current_app.qr_service.get_qr_code_url(qr_path, base_url) if dustbin.qr_code_path else None
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create dustbin: {str(e)}'}), 500


@dustbins_bp.route('/', methods=['GET'])
@jwt_required()
def list_dustbins():
    """
    List all dustbins with optional filtering.
    
    Query parameters:
    - type: Filter by dustbin type
    - active: Filter by active status (true/false)
    - location: Search by location (partial match)
    
    TODO: Add pagination for large datasets
    TODO: Implement advanced filtering options
    TODO: Add sorting capabilities
    """
    try:
        # Build query with filters
        query = Dustbin.query
        
        # Filter by type
        dustbin_type = request.args.get('type')
        if dustbin_type and dustbin_type in ['general', 'recyclable', 'organic']:
            query = query.filter(Dustbin.dustbin_type == dustbin_type)
        
        # Filter by active status
        active = request.args.get('active')
        if active is not None:
            is_active = active.lower() == 'true'
            query = query.filter(Dustbin.is_active == is_active)
        
        # Search by location
        location_search = request.args.get('location')
        if location_search:
            query = query.filter(Dustbin.location.ilike(f'%{location_search}%'))
        
        # Execute query
        dustbins = query.all()
        
        # Prepare response with QR code URLs
        base_url = request.host_url.rstrip('/')
        dustbins_data = []
        
        for dustbin in dustbins:
            dustbin_dict = dustbin.to_dict()
            if dustbin.qr_code_path:
                dustbin_dict['qr_code_url'] = current_app.qr_service.get_qr_code_url(
                    dustbin.qr_code_path, base_url
                )
            dustbins_data.append(dustbin_dict)
        
        return jsonify({
            'dustbins': dustbins_data,
            'total': len(dustbins_data)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to list dustbins: {str(e)}'}), 500


@dustbins_bp.route('/<dustbin_id>', methods=['GET'])
@jwt_required()
def get_dustbin(dustbin_id):
    """
    Get specific dustbin details.
    
    TODO: Add scan history summary
    TODO: Include nearby dustbins for navigation
    """
    try:
        dustbin = Dustbin.query.get(dustbin_id)
        if not dustbin:
            return jsonify({'error': 'Dustbin not found'}), 404
        
        # Prepare response with QR code URL
        base_url = request.host_url.rstrip('/')
        dustbin_dict = dustbin.to_dict()
        
        if dustbin.qr_code_path:
            dustbin_dict['qr_code_url'] = current_app.qr_service.get_qr_code_url(
                dustbin.qr_code_path, base_url
            )
        
        # Add recent scan statistics
        recent_scans = WasteScan.query.filter_by(dustbin_id=dustbin_id)\
            .order_by(WasteScan.timestamp.desc()).limit(10).all()
        
        dustbin_dict['recent_scans'] = [scan.to_dict() for scan in recent_scans]
        
        return jsonify({'dustbin': dustbin_dict}), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get dustbin: {str(e)}'}), 500


@dustbins_bp.route('/<dustbin_id>', methods=['PUT'])
@jwt_required()
def update_dustbin(dustbin_id):
    """
    Update dustbin information.
    
    TODO: Add change tracking for audit purposes
    TODO: Implement partial updates with PATCH method
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        dustbin = Dustbin.query.get(dustbin_id)
        if not dustbin:
            return jsonify({'error': 'Dustbin not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update fields if provided
        if 'location' in data:
            dustbin.location = data['location'].strip()
        
        if 'description' in data:
            dustbin.description = data['description'].strip()
        
        if 'dustbin_type' in data:
            if data['dustbin_type'] in ['general', 'recyclable', 'organic']:
                dustbin.dustbin_type = data['dustbin_type']
            else:
                return jsonify({'error': 'Invalid dustbin type'}), 400
        
        if 'latitude' in data:
            dustbin.latitude = data['latitude']
        
        if 'longitude' in data:
            dustbin.longitude = data['longitude']
        
        if 'capacity' in data:
            dustbin.capacity = data['capacity']
        
        if 'current_level' in data:
            dustbin.current_level = max(0, min(100, data['current_level']))
        
        if 'is_active' in data:
            dustbin.is_active = bool(data['is_active'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Dustbin updated successfully',
            'dustbin': dustbin.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update dustbin: {str(e)}'}), 500


@dustbins_bp.route('/<dustbin_id>', methods=['DELETE'])
@jwt_required()
def delete_dustbin(dustbin_id):
    """
    Delete dustbin (soft delete by marking as inactive).
    
    TODO: Implement hard delete option for admins
    TODO: Add cascade delete for related scans option
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        dustbin = Dustbin.query.get(dustbin_id)
        if not dustbin:
            return jsonify({'error': 'Dustbin not found'}), 404
        
        # Soft delete - mark as inactive
        dustbin.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Dustbin deactivated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete dustbin: {str(e)}'}), 500


@dustbins_bp.route('/<dustbin_id>/regenerate-qr', methods=['POST'])
@jwt_required()
def regenerate_qr_code(dustbin_id):
    """
    Regenerate QR code for dustbin.
    
    TODO: Add QR code version tracking
    TODO: Implement batch QR code regeneration
    """
    try:
        # Verify admin permissions
        claims = get_jwt()
        if claims.get('type') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        dustbin = Dustbin.query.get(dustbin_id)
        if not dustbin:
            return jsonify({'error': 'Dustbin not found'}), 404
        
        # Delete old QR code if exists
        if dustbin.qr_code_path:
            current_app.qr_service.delete_qr_code(dustbin.qr_code_path)
        
        # Generate new QR code
        base_url = request.host_url.rstrip('/')
        qr_path = current_app.qr_service.generate_qr_code(dustbin_id, base_url)
        dustbin.qr_code_path = qr_path
        
        db.session.commit()
        
        return jsonify({
            'message': 'QR code regenerated successfully',
            'qr_code_url': current_app.qr_service.get_qr_code_url(qr_path, base_url)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to regenerate QR code: {str(e)}'}), 500


@dustbins_bp.route('/qr/<filename>', methods=['GET'])
def serve_qr_code(filename):
    """
    Serve QR code image files.
    
    TODO: Add access control for QR code images
    TODO: Implement image caching headers
    """
    try:
        filename = secure_filename(filename)
        file_path = os.path.join(current_app.config['QR_CODES_FOLDER'], filename)
        
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='image/png')
        else:
            return jsonify({'error': 'QR code not found'}), 404
            
    except Exception as e:
        return jsonify({'error': f'Failed to serve QR code: {str(e)}'}), 500


@dustbins_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_dustbin_stats():
    """
    Get dustbin statistics for dashboard.
    
    TODO: Add time-based filtering for statistics
    TODO: Implement caching for expensive queries
    """
    try:
        total_dustbins = Dustbin.query.count()
        active_dustbins = Dustbin.query.filter_by(is_active=True).count()
        inactive_dustbins = total_dustbins - active_dustbins
        
        # Count by type
        general_count = Dustbin.query.filter_by(dustbin_type='general', is_active=True).count()
        recyclable_count = Dustbin.query.filter_by(dustbin_type='recyclable', is_active=True).count()
        organic_count = Dustbin.query.filter_by(dustbin_type='organic', is_active=True).count()
        
        # Total scans across all dustbins
        total_scans = WasteScan.query.count()
        
        return jsonify({
            'total_dustbins': total_dustbins,
            'active_dustbins': active_dustbins,
            'inactive_dustbins': inactive_dustbins,
            'dustbins_by_type': {
                'general': general_count,
                'recyclable': recyclable_count,
                'organic': organic_count
            },
            'total_scans': total_scans
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get dustbin stats: {str(e)}'}), 500
