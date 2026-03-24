"""
Kit Routes
REST API endpoints for Custom Medicine Kit Module
"""

from flask import Blueprint, request, jsonify
from services.kit_service import KitService

kit_bp = Blueprint('kit', __name__)


@kit_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Kit API is running'})


@kit_bp.route('/medicines', methods=['GET'])
def get_medicines():
    """Get all available medicines"""
    try:
        medicines = KitService.get_all_medicines()
        return jsonify({
            'success': True,
            'medicines': medicines
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/medicines/search', methods=['GET'])
def search_medicines():
    """Search medicines by name"""
    try:
        query = request.args.get('q', '')
        medicines = KitService.search_medicines(query)
        return jsonify({
            'success': True,
            'medicines': medicines
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/create', methods=['POST'])
def create_kit():
    """
    Create a new custom kit
    
    Input JSON:
    {
      "phone": "9876543210",
      "kit_name": "My BP Medicines",
      "items": [
        {"medicine_name": "Paracetamol", "quantity": 10},
        {"medicine_name": "Vitamin C", "quantity": 5}
      ]
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        phone = data.get('phone')
        kit_name = data.get('kit_name')
        items = data.get('items', [])
        
        if not phone:
            return jsonify({'success': False, 'message': 'Phone number is required'}), 400
        
        if not kit_name:
            return jsonify({'success': False, 'message': 'Kit name is required'}), 400
        
        if not items:
            return jsonify({'success': False, 'message': 'At least one medicine item is required'}), 400
        
        # Create kit
        kit = KitService.create_kit(phone, kit_name, items)
        
        return jsonify({
            'success': True,
            'message': 'Kit created successfully',
            'kit': kit
        }), 201
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/user/<phone>', methods=['GET'])
def get_user_kits(phone):
    """
    Get all kits for a user
    
    Returns all kits belonging to that phone number with medicines list.
    """
    try:
        if not phone:
            return jsonify({'success': False, 'message': 'Phone number is required'}), 400
        
        kits = KitService.get_user_kits(phone)
        
        return jsonify({
            'success': True,
            'phone': phone,
            'kits': kits,
            'count': len(kits)
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/<int:kit_id>', methods=['GET'])
def get_kit(kit_id):
    """Get a specific kit by ID"""
    try:
        kit = KitService.get_kit_by_id(kit_id)
        
        if not kit:
            return jsonify({'success': False, 'message': 'Kit not found'}), 404
        
        return jsonify({
            'success': True,
            'kit': kit
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/<int:kit_id>', methods=['PUT'])
def update_kit(kit_id):
    """
    Update a kit
    
    Input JSON:
    {
      "action": "add",  // or "remove", "update_quantity"
      "item": {
        "medicine_name": "Paracetamol",
        "quantity": 10,
        "frequency_per_day": 3
      }
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        action = data.get('action')
        item_data = data.get('item')
        
        if not action:
            return jsonify({'success': False, 'message': 'Action is required'}), 400
        
        if action not in ['add', 'remove', 'update_quantity']:
            return jsonify({'success': False, 'message': 'Invalid action'}), 400
        
        if action != 'remove' and not item_data:
            return jsonify({'success': False, 'message': 'Item data is required'}), 400
        
        kit = KitService.update_kit(kit_id, action, item_data)
        
        if not kit:
            return jsonify({'success': False, 'message': 'Kit not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Kit updated successfully',
            'kit': kit
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/<int:kit_id>', methods=['DELETE'])
def delete_kit(kit_id):
    """
    Delete a kit (soft delete)
    
    Sets is_active = false
    """
    try:
        success = KitService.delete_kit(kit_id)
        
        if not success:
            return jsonify({'success': False, 'message': 'Kit not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Kit deleted successfully'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@kit_bp.route('/<int:kit_id>/generate-order', methods=['POST'])
def generate_order(kit_id):
    """
    Generate order from kit
    
    Returns a structured medicine list that can be used by the order system.
    
    Response:
    {
      "kit_id": 3,
      "kit_name": "My BP Medicines",
      "user_phone": "9876543210",
      "medicines": [
        {"name": "Paracetamol", "quantity": 10},
        {"name": "Vitamin C", "quantity": 5}
      ],
      "total_items": 2
    }
    """
    try:
        result = KitService.generate_order_from_kit(kit_id)
        
        if not result:
            return jsonify({'success': False, 'message': 'Kit not found or inactive'}), 404
        
        return jsonify({
            'success': True,
            'order_data': result
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
