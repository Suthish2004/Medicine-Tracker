"""
Kit Service Layer
Business logic for Custom Medicine Kit Module
"""

from models import db, User, Medicine, Kit, KitItem
from datetime import datetime


class KitService:
    """Service class for kit operations"""
    
    @staticmethod
    def get_or_create_user(phone, name=None, email=None):
        """
        Get existing user or create new one by phone number
        """
        user = User.query.filter_by(phone=phone).first()
        if not user:
            user = User(phone=phone, name=name, email=email)
            db.session.add(user)
            db.session.commit()
        return user
    
    @staticmethod
    def create_kit(phone, kit_name, items):
        """
        Create a new kit for a user
        
        Args:
            phone: User phone number
            kit_name: Name of the kit
            items: List of dicts with medicine_name, quantity, frequency_per_day
        
        Returns:
            dict: Created kit with items
        """
        # Get or create user
        user = KitService.get_or_create_user(phone)
        
        # Create kit
        kit = Kit(
            user_phone=phone,
            kit_name=kit_name,
            is_active=True
        )
        db.session.add(kit)
        db.session.commit()  # Commit to get kit.id
        
        # Add items to kit
        for item in items:
            # Try to find medicine in database
            medicine = Medicine.query.filter_by(name=item.get('medicine_name')).first()
            
            kit_item = KitItem(
                kit_id=kit.id,
                medicine_id=medicine.id if medicine else None,
                medicine_name=item.get('medicine_name'),
                quantity=item.get('quantity', 1),
                frequency_per_day=item.get('frequency_per_day')
            )
            db.session.add(kit_item)
        
        db.session.commit()
        
        return kit.to_dict(include_items=True)
    
    @staticmethod
    def get_user_kits(phone):
        """
        Get all kits for a user
        
        Args:
            phone: User phone number
        
        Returns:
            list: List of kits with items
        """
        kits = Kit.query.filter_by(user_phone=phone, is_active=True).order_by(Kit.created_at.desc()).all()
        return [kit.to_dict(include_items=True) for kit in kits]
    
    @staticmethod
    def get_kit_by_id(kit_id):
        """
        Get a specific kit by ID
        
        Args:
            kit_id: Kit ID
        
        Returns:
            dict: Kit with items or None
        """
        kit = Kit.query.get(kit_id)
        if kit:
            return kit.to_dict(include_items=True)
        return None
    
    @staticmethod
    def update_kit(kit_id, action, item_data=None):
        """
        Update a kit - add, remove, or change quantity
        
        Args:
            kit_id: Kit ID
            action: 'add', 'remove', 'update_quantity'
            item_data: Dict with medicine details
        
        Returns:
            dict: Updated kit
        """
        kit = Kit.query.get(kit_id)
        if not kit:
            return None
        
        if action == 'add':
            # Add new medicine to kit
            medicine = Medicine.query.filter_by(name=item_data.get('medicine_name')).first()
            
            # Check if medicine already exists in kit
            existing_item = KitItem.query.filter_by(
                kit_id=kit_id, 
                medicine_name=item_data.get('medicine_name')
            ).first()
            
            if existing_item:
                # Update quantity
                existing_item.quantity += item_data.get('quantity', 1)
                existing_item.frequency_per_day = item_data.get('frequency_per_day')
            else:
                kit_item = KitItem(
                    kit_id=kit_id,
                    medicine_id=medicine.id if medicine else None,
                    medicine_name=item_data.get('medicine_name'),
                    quantity=item_data.get('quantity', 1),
                    frequency_per_day=item_data.get('frequency_per_day')
                )
                db.session.add(kit_item)
            
            db.session.commit()
        
        elif action == 'remove':
            # Remove medicine from kit
            medicine_name = item_data.get('medicine_name')
            kit_item = KitItem.query.filter_by(
                kit_id=kit_id,
                medicine_name=medicine_name
            ).first()
            
            if kit_item:
                db.session.delete(kit_item)
                db.session.commit()
        
        elif action == 'update_quantity':
            # Update quantity of a medicine
            medicine_name = item_data.get('medicine_name')
            new_quantity = item_data.get('quantity')
            
            kit_item = KitItem.query.filter_by(
                kit_id=kit_id,
                medicine_name=medicine_name
            ).first()
            
            if kit_item:
                kit_item.quantity = new_quantity
                if 'frequency_per_day' in item_data:
                    kit_item.frequency_per_day = item_data['frequency_per_day']
                db.session.commit()
        
        return kit.to_dict(include_items=True)
    
    @staticmethod
    def delete_kit(kit_id):
        """
        Soft delete a kit (set is_active = false)
        
        Args:
            kit_id: Kit ID
        
        Returns:
            bool: True if successful, False otherwise
        """
        kit = Kit.query.get(kit_id)
        if not kit:
            return False
        
        kit.is_active = False
        db.session.commit()
        return True
    
    @staticmethod
    def generate_order_from_kit(kit_id):
        """
        Generate order from kit - returns structured medicine list
        
        Args:
            kit_id: Kit ID
        
        Returns:
            dict: Kit info with medicines list for ordering
        """
        kit = Kit.query.get(kit_id)
        if not kit or not kit.is_active:
            return None
        
        medicines = []
        for item in kit.items:
            medicines.append({
                'name': item.medicine_name,
                'quantity': item.quantity,
                'frequency_per_day': item.frequency_per_day
            })
        
        return {
            'kit_id': kit.id,
            'kit_name': kit.kit_name,
            'user_phone': kit.user_phone,
            'medicines': medicines,
            'total_items': len(medicines)
        }
    
    @staticmethod
    def get_all_medicines():
        """
        Get all available medicines
        
        Returns:
            list: List of medicines
        """
        medicines = Medicine.query.all()
        return [med.to_dict() for med in medicines]
    
    @staticmethod
    def search_medicines(query):
        """
        Search medicines by name
        
        Args:
            query: Search query
        
        Returns:
            list: List of matching medicines
        """
        medicines = Medicine.query.filter(
            Medicine.name.ilike(f'%{query}%')
        ).all()
        return [med.to_dict() for med in medicines]
