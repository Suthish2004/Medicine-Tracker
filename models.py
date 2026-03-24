"""
Custom Medicine Kit Module Models
SQLAlchemy ORM for Monthly Medicine Refill Platform
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    """User model identified by phone number, email, or username"""
    __tablename__ = 'kit_users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=True, index=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=True)  # For password login
    avatar_url = db.Column(db.String(500), nullable=True)  # Profile picture
    email_verified = db.Column(db.Boolean, default=False)
    email_verification_token = db.Column(db.String(255), nullable=True)
    password_reset_token = db.Column(db.String(255), nullable=True)
    remember_token = db.Column(db.String(255), nullable=True)
    
    # Medical info
    disease = db.Column(db.Text, nullable=True)
    allergy = db.Column(db.Text, nullable=True)
    blood_group = db.Column(db.String(10), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    kits = db.relationship('Kit', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'phone': self.phone,
            'username': self.username,
            'name': self.name,
            'email': self.email,
            'avatar_url': self.avatar_url,
            'email_verified': self.email_verified,
            'disease': self.disease,
            'allergy': self.allergy,
            'blood_group': self.blood_group,
            'age': self.age,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class Medicine(db.Model):
    """Medicine model for available medicines"""
    __tablename__ = 'medicines'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), unique=True, nullable=False, index=True)
    category = db.Column(db.String(50), default='general')  # 'general' or 'siddha'
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    kit_items = db.relationship('KitItem', backref='medicine', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description
        }


class Kit(db.Model):
    """Kit model - represents a user's personal medicine kit"""
    __tablename__ = 'kits'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_phone = db.Column(db.String(20), db.ForeignKey('kit_users.phone'), nullable=False, index=True)
    kit_name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    items = db.relationship('KitItem', backref='kit', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_items=False):
        result = {
            'id': self.id,
            'user_phone': self.user_phone,
            'kit_name': self.kit_name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }
        if include_items:
            result['items'] = [item.to_dict() for item in self.items]
        return result


class KitItem(db.Model):
    """KitItem model - medicines in a kit"""
    __tablename__ = 'kit_items'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    kit_id = db.Column(db.Integer, db.ForeignKey('kits.id'), nullable=False, index=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicines.id'), nullable=True)  # Nullable for custom names
    medicine_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    frequency_per_day = db.Column(db.Integer)  # Optional
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'kit_id': self.kit_id,
            'medicine_id': self.medicine_id,
            'medicine_name': self.medicine_name,
            'quantity': self.quantity,
            'frequency_per_day': self.frequency_per_day
        }


class Prescription(db.Model):
    """Prescription model - stores scanned prescriptions with extracted medicines"""
    __tablename__ = 'prescriptions'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('kit_users.id'), nullable=False, index=True)
    medicines_json = db.Column(db.Text, nullable=False)  # Stores JSON array of medicines
    image_filename = db.Column(db.String(255))  # Optional - stores uploaded image filename
    ocr_confidence = db.Column(db.Float)  # OCR engine confidence score (0-1)
    notes = db.Column(db.Text)  # Doctor's additional notes
    status = db.Column(db.String(50), default='pending')  # 'pending', 'approved', 'rejected'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref='prescriptions', lazy=True)
    
    def to_dict(self, include_medicines=True):
        import json
        return {
            'id': self.id,
            'user_id': self.user_id,
            'medicines': json.loads(self.medicines_json) if include_medicines else None,
            'image_filename': self.image_filename,
            'ocr_confidence': self.ocr_confidence,
            'notes': self.notes,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


def seed_medicines():
    """Pre-seed sample medicines"""
    sample_medicines = [
        {'name': 'Paracetamol', 'category': 'general', 'description': 'For fever and mild pain relief'},
        {'name': 'Vitamin C', 'category': 'general', 'description': 'Immune system support'},
        {'name': 'Amoxicillin', 'category': 'general', 'description': 'Antibiotic for bacterial infections'},
        {'name': 'Ibuprofen', 'category': 'general', 'description': 'Pain reliever and anti-inflammatory'},
        {'name': 'Aspirin', 'category': 'general', 'description': 'Pain reliever, fever reducer, anti-inflammatory'},
        {'name': 'Siddha Nilavembu Kudineer', 'category': 'siddha', 'description': 'Traditional Siddha medicine for fever and viral infections'},
        {'name': 'Siddha Thalisathi Chooranam', 'category': 'siddha', 'description': 'Traditional Siddha medicine for respiratory health'},
        {'name': 'Siddha Kaba Sura Kudineer', 'category': 'siddha', 'description': 'For cough and cold'},
        {'name': 'Siddha Amukkara Chooranam', 'category': 'siddha', 'description': 'For digestive health'},
        {'name': 'Siddha Chandanadi Thailam', 'category': 'siddha', 'description': 'External application for skin conditions'},
    ]
    
    for med_data in sample_medicines:
        existing = Medicine.query.filter_by(name=med_data['name']).first()
        if not existing:
            medicine = Medicine(**med_data)
            db.session.add(medicine)
    
    db.session.commit()
