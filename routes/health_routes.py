"""
Siddha Healthcare Guidance Platform - Health Routes
Flask Blueprint for Health Conditions, Medicine Encyclopedia, and Usage Guide
"""

import json
import os
from flask import Blueprint, render_template, abort, jsonify, request

# Create blueprints
health_bp = Blueprint('health', __name__, url_prefix='/health')
medicine_bp = Blueprint('medicine', __name__, url_prefix='/medicine')
maps_bp = Blueprint('maps', __name__, url_prefix='/maps')

# Get the base directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'siddha_content.json')


def load_siddha_data():
    """Load Siddha content from JSON file"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading Siddha data: {e}")
        return {"conditions": [], "medicines": [], "medicine_usage_guide": {}}


# ===================== HEALTH ROUTES =====================

@health_bp.route('/')
def health_index():
    """List all health conditions"""
    data = load_siddha_data()
    return render_template('health/index.html', conditions=data.get('conditions', []))


@health_bp.route('/<condition_name>')
def health_condition(condition_name):
    """Show details for a specific health condition"""
    data = load_siddha_data()
    conditions = data.get('conditions', [])
    
    # Find the condition by ID (slugified name)
    condition = None
    for c in conditions:
        if c.get('id', '').lower() == condition_name.lower():
            condition = c
            break
    
    if not condition:
        # Try to find by name
        for c in conditions:
            if c.get('name', '').lower().replace(' ', '-') == condition_name.lower():
                condition = c
                break
    
    if not condition:
        abort(404)
    
    # Get all conditions for the sidebar navigation
    all_conditions = conditions
    
    return render_template('health/condition.html', 
                           condition=condition, 
                           all_conditions=all_conditions)


@health_bp.route('/api/conditions')
def api_conditions():
    """API endpoint to get all conditions"""
    data = load_siddha_data()
    return jsonify(data.get('conditions', []))


@health_bp.route('/api/condition/<condition_name>')
def api_condition(condition_name):
    """API endpoint to get a specific condition"""
    data = load_siddha_data()
    conditions = data.get('conditions', [])
    
    for c in conditions:
        if c.get('id', '').lower() == condition_name.lower():
            return jsonify(c)
    
    return jsonify({"error": "Condition not found"}), 404


# ===================== MEDICINE ROUTES =====================

@medicine_bp.route('/')
def medicine_index():
    """List all medicines in the encyclopedia"""
    data = load_siddha_data()
    return render_template('medicine/index.html', medicines=data.get('medicines', []))


@medicine_bp.route('/<medicine_id>')
def medicine_detail(medicine_id):
    """Show detailed information about a specific medicine"""
    data = load_siddha_data()
    medicines = data.get('medicines', [])
    
    # Find the medicine by ID
    medicine = None
    for m in medicines:
        if m.get('id', '').lower() == medicine_id.lower():
            medicine = m
            break
    
    if not medicine:
        abort(404)
    
    # Get all medicines for sidebar navigation
    all_medicines = medicines
    
    return render_template('medicine/detail.html', 
                           medicine=medicine, 
                           all_medicines=all_medicines)


@medicine_bp.route('/api/all')
def api_medicines():
    """API endpoint to get all medicines"""
    data = load_siddha_data()
    return jsonify(data.get('medicines', []))


@medicine_bp.route('/api/<medicine_id>')
def api_medicine(medicine_id):
    """API endpoint to get a specific medicine"""
    data = load_siddha_data()
    medicines = data.get('medicines', [])
    
    for m in medicines:
        if m.get('id', '').lower() == medicine_id.lower():
            return jsonify(m)
    
    return jsonify({"error": "Medicine not found"}), 404


# ===================== MEDICINE USAGE GUIDE ROUTES =====================

@health_bp.route('/how-to-use')
def how_to_use():
    """Show medicine usage guide page"""
    data = load_siddha_data()
    usage_guide = data.get('medicine_usage_guide', {})
    return render_template('health/how_to_use.html', usage_guide=usage_guide)


@health_bp.route('/api/how-to-use')
def api_how_to_use():
    """API endpoint for medicine usage guide"""
    data = load_siddha_data()
    return jsonify(data.get('medicine_usage_guide', {}))


# ===================== MAP ROUTES =====================

@maps_bp.route('/hospitals')
def nearby_hospitals():
    """Show nearby Siddha hospitals page"""
    return render_template('maps/hospitals.html')


@maps_bp.route('/medical-shops')
def nearby_medical_shops():
    """Show nearby medical shops page"""
    return render_template('maps/medical_shops.html')


# ===================== API FOR MAPS =====================

@maps_bp.route('/api/config')
def map_config():
    """Get map configuration (API key should be set in environment)"""
    # In production, use environment variables
    api_key = os.environ.get('GOOGLE_MAPS_API_KEY', '')
    return jsonify({
        "api_key": api_key,
        "placeholder_key": "YOUR_GOOGLE_MAPS_API_KEY"
    })


# Register all blueprints with the main app
def register_blueprints(app):
    """Register all blueprints with the Flask app"""
    app.register_blueprint(health_bp)
    app.register_blueprint(medicine_bp)
    app.register_blueprint(maps_bp)
