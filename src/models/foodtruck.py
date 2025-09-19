"""
Modelo de datos para Food Trucks
"""

from datetime import datetime
from src.config.database import db


class FoodTruck(db.Model):
    """
    Modelo que representa un Food Truck base
    """
    __tablename__ = 'foodtrucks'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    
    # Dimensiones del food truck
    length = db.Column(db.Float, nullable=False)  # Longitud en metros
    width = db.Column(db.Float, nullable=False)   # Ancho en metros  
    height = db.Column(db.Float, nullable=False)  # Alto en metros
    
    # Información visual
    base_image_url = db.Column(db.String(255))  # URL de la imagen base
    color_primary = db.Column(db.String(7), default='#FFFFFF')    # Color principal (hex)
    color_secondary = db.Column(db.String(7), default='#000000')  # Color secundario (hex)
    
    # Metadatos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    configurations = db.relationship('Configuration', back_populates='foodtruck', lazy='dynamic')
    
    def __repr__(self):
        return f'<FoodTruck {self.name}>'
    
    def to_dict(self):
        """Convertir el modelo a diccionario para JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'dimensions': {
                'length': self.length,
                'width': self.width,
                'height': self.height
            },
            'visual': {
                'base_image_url': self.base_image_url,
                'color_primary': self.color_primary,
                'color_secondary': self.color_secondary
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
