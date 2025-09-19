"""
Modelo de datos para Configuraciones de Food Trucks
"""

from datetime import datetime
from src.config.database import db


class Configuration(db.Model):
    """
    Modelo que representa una configuración específica de un food truck
    """
    __tablename__ = 'configurations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Relación con food truck
    foodtruck_id = db.Column(db.Integer, db.ForeignKey('foodtrucks.id'), nullable=False)
    
    # Información del cliente/proyecto
    client_name = db.Column(db.String(100))
    client_email = db.Column(db.String(100))
    project_reference = db.Column(db.String(50))
    
    # Estado de la configuración
    status = db.Column(db.String(20), default='draft')  # draft, in_review, approved, completed
    
    # Costos totales
    total_equipment_cost = db.Column(db.Float, default=0.0)
    total_installation_cost = db.Column(db.Float, default=0.0)
    total_cost = db.Column(db.Float, default=0.0)
    
    # Metadatos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    foodtruck = db.relationship('FoodTruck', back_populates='configurations')
    items = db.relationship('ConfigurationItem', back_populates='configuration', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Configuration {self.name}>'
    
    def calculate_totals(self):
        """Calcular los totales de la configuración"""
        total_equipment = sum(item.total_cost for item in self.items if item.total_cost)
        self.total_equipment_cost = total_equipment
        self.total_cost = self.total_equipment_cost + (self.total_installation_cost or 0)
        return self.total_cost
    
    def to_dict(self, include_items=False):
        """Convertir el modelo a diccionario para JSON"""
        result = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'foodtruck_id': self.foodtruck_id,
            'foodtruck': self.foodtruck.to_dict() if self.foodtruck else None,
            'client': {
                'name': self.client_name,
                'email': self.client_email,
                'project_reference': self.project_reference
            },
            'status': self.status,
            'costs': {
                'equipment': self.total_equipment_cost,
                'installation': self.total_installation_cost,
                'total': self.total_cost
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
        
        if include_items:
            result['items'] = [item.to_dict() for item in self.items]
            
        return result


class ConfigurationItem(db.Model):
    """
    Modelo que representa un equipamiento específico dentro de una configuración
    """
    __tablename__ = 'configuration_items'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Relaciones
    configuration_id = db.Column(db.Integer, db.ForeignKey('configurations.id'), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipment.id'), nullable=False)
    
    # Posición en el food truck (coordenadas 2D por ahora)
    position_x = db.Column(db.Float, nullable=False, default=0.0)
    position_y = db.Column(db.Float, nullable=False, default=0.0)
    position_z = db.Column(db.Float, default=0.0)  # Para futuras expansiones 3D
    
    # Rotación del equipamiento (en grados)
    rotation = db.Column(db.Float, default=0.0)
    
    # Información comercial específica de este item
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float)
    total_cost = db.Column(db.Float)
    
    # Notas específicas del item
    notes = db.Column(db.Text)
    
    # Metadatos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    configuration = db.relationship('Configuration', back_populates='items')
    equipment = db.relationship('Equipment', back_populates='configuration_items')
    
    def __repr__(self):
        return f'<ConfigurationItem {self.equipment.name if self.equipment else "Unknown"} in {self.configuration.name if self.configuration else "Unknown"}>'
    
    def calculate_total_cost(self):
        """Calcular el costo total del item"""
        if self.unit_price and self.quantity:
            self.total_cost = self.unit_price * self.quantity
        elif self.equipment and self.equipment.price and self.quantity:
            self.unit_price = self.equipment.price
            self.total_cost = self.unit_price * self.quantity
        return self.total_cost
    
    def to_dict(self):
        """Convertir el modelo a diccionario para JSON"""
        return {
            'id': self.id,
            'configuration_id': self.configuration_id,
            'equipment': self.equipment.to_dict() if self.equipment else None,
            'position': {
                'x': self.position_x,
                'y': self.position_y,
                'z': self.position_z,
                'rotation': self.rotation
            },
            'commercial': {
                'quantity': self.quantity,
                'unit_price': self.unit_price,
                'total_cost': self.total_cost
            },
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
