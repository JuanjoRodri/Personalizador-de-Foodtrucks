"""
Modelo de datos para Equipamientos
"""

from datetime import datetime
from src.config.database import db


class EquipmentCategory(db.Model):
    """
    Categorías de equipamientos (ej: Cocina, Refrigeración, Mobiliario)
    """
    __tablename__ = 'equipment_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))  # Nombre del icono (ej: 'kitchen', 'fridge')
    color = db.Column(db.String(7), default='#007BFF')  # Color de la categoría
    
    # Metadatos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    equipment = db.relationship('Equipment', back_populates='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<EquipmentCategory {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'color': self.color,
            'is_active': self.is_active
        }


class Equipment(db.Model):
    """
    Modelo que representa equipamientos disponibles para los food trucks
    """
    __tablename__ = 'equipment'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Información de categoría
    category_id = db.Column(db.Integer, db.ForeignKey('equipment_categories.id'), nullable=False)
    
    # Dimensiones del equipamiento
    width = db.Column(db.Float, nullable=False)   # Ancho en metros
    height = db.Column(db.Float, nullable=False)  # Alto en metros
    depth = db.Column(db.Float, nullable=False)   # Profundidad en metros
    weight = db.Column(db.Float)  # Peso en kg
    
    # Información visual
    image_url = db.Column(db.String(255))
    model_3d_url = db.Column(db.String(255))  # URL del modelo 3D si está disponible
    
    # Información técnica
    power_consumption = db.Column(db.Float)  # Consumo eléctrico en watts
    voltage = db.Column(db.String(20))       # Voltaje requerido
    has_water_connection = db.Column(db.Boolean, default=False)
    has_gas_connection = db.Column(db.Boolean, default=False)
    
    # Información comercial
    price = db.Column(db.Float)
    brand = db.Column(db.String(50))
    model = db.Column(db.String(50))
    
    # Restricciones de colocación
    requires_ventilation = db.Column(db.Boolean, default=False)
    can_stack = db.Column(db.Boolean, default=False)
    min_clearance = db.Column(db.Float, default=0.1)  # Espacio mínimo alrededor en metros
    
    # Metadatos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    category = db.relationship('EquipmentCategory', back_populates='equipment')
    configuration_items = db.relationship('ConfigurationItem', back_populates='equipment')
    
    def __repr__(self):
        return f'<Equipment {self.name}>'
    
    def to_dict(self):
        """Convertir el modelo a diccionario para JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category.to_dict() if self.category else None,
            'dimensions': {
                'width': self.width,
                'height': self.height,
                'depth': self.depth,
                'weight': self.weight
            },
            'visual': {
                'image_url': self.image_url,
                'model_3d_url': self.model_3d_url
            },
            'technical': {
                'power_consumption': self.power_consumption,
                'voltage': self.voltage,
                'has_water_connection': self.has_water_connection,
                'has_gas_connection': self.has_gas_connection
            },
            'commercial': {
                'price': self.price,
                'brand': self.brand,
                'model': self.model
            },
            'placement': {
                'requires_ventilation': self.requires_ventilation,
                'can_stack': self.can_stack,
                'min_clearance': self.min_clearance
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
