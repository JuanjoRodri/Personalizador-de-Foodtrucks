"""
Modelos de datos adaptados a la estructura existente de Supabase
"""

from datetime import datetime
from src.config.database import db
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid


class TruckModel(db.Model):
    """
    Modelo que representa los modelos de camiones disponibles
    Mapea a la tabla 'truck_models' de Supabase
    """
    __tablename__ = 'truck_models'
    
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)
    base_weight = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    fixed_dimensions = db.Column(db.Boolean, default=True)
    dimensions = db.Column(JSONB, nullable=False)  # {"length": X, "width": Y, "height": Z}
    axles = db.Column(JSONB, nullable=False)  # {"count": N, "positions": [...]}
    base_cost = db.Column(db.Numeric, default=0)
    profit_margin = db.Column(db.Numeric, default=30.00)
    final_price = db.Column(db.Numeric, default=0)
    price_per_m2 = db.Column(db.Numeric, default=1500.00)
    created_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones - comentadas temporalmente para prueba inicial
    # projects = db.relationship('Project', foreign_keys='Project.truck_model', lazy='dynamic')
    
    def __repr__(self):
        return f'<TruckModel {self.name}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'base_weight': self.base_weight,
            'description': self.description,
            'fixed_dimensions': self.fixed_dimensions,
            'dimensions': self.dimensions,
            'axles': self.axles,
            'pricing': {
                'base_cost': float(self.base_cost) if self.base_cost else 0,
                'profit_margin': float(self.profit_margin) if self.profit_margin else 0,
                'final_price': float(self.final_price) if self.final_price else 0,
                'price_per_m2': float(self.price_per_m2) if self.price_per_m2 else 0
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class EquipmentType(db.Model):
    """
    Modelo que representa los tipos de equipamiento
    Mapea a la tabla 'equipment_types' de Supabase
    """
    __tablename__ = 'equipment_types'
    
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)
    emoji = db.Column(db.String, nullable=False)
    color = db.Column(db.String, nullable=False)
    cost_price = db.Column(db.Numeric, default=0)
    profit_margin = db.Column(db.Numeric, default=25.00)
    final_price = db.Column(db.Numeric, default=0)
    supplier = db.Column(db.String, default='')
    installation_notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    variants = db.relationship('EquipmentVariant', back_populates='equipment_type', lazy='dynamic')
    
    def __repr__(self):
        return f'<EquipmentType {self.name}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'emoji': self.emoji,
            'color': self.color,
            'pricing': {
                'cost_price': float(self.cost_price) if self.cost_price else 0,
                'profit_margin': float(self.profit_margin) if self.profit_margin else 0,
                'final_price': float(self.final_price) if self.final_price else 0
            },
            'supplier': self.supplier,
            'installation_notes': self.installation_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class EquipmentVariant(db.Model):
    """
    Modelo que representa las variantes específicas de equipamiento
    Mapea a la tabla 'equipment_variants' de Supabase
    """
    __tablename__ = 'equipment_variants'
    
    id = db.Column(db.String, primary_key=True)
    equipment_type_id = db.Column(db.String, db.ForeignKey('equipment_types.id'), nullable=False)
    name = db.Column(db.String, nullable=False)
    width = db.Column(db.Numeric, nullable=False)
    height = db.Column(db.Numeric, nullable=False)
    weight = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    equipment_type = db.relationship('EquipmentType', back_populates='variants')
    
    def __repr__(self):
        return f'<EquipmentVariant {self.name}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': self.id,
            'equipment_type_id': self.equipment_type_id,
            'equipment_type': self.equipment_type.to_dict() if self.equipment_type else None,
            'name': self.name,
            'dimensions': {
                'width': float(self.width),
                'height': float(self.height),
                'weight': self.weight
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Project(db.Model):
    """
    Modelo que representa los proyectos de Food Trucks
    Mapea a la tabla 'projects' de Supabase
    """
    __tablename__ = 'projects'
    
    id = db.Column(db.String, primary_key=True)
    client_name = db.Column(db.String, nullable=False)
    description = db.Column(db.Text)
    created_date = db.Column(db.DateTime(timezone=True), default=datetime.utcnow)
    updated_date = db.Column(db.DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Información del camión
    truck_model = db.Column(db.String, nullable=False)
    truck_length = db.Column(db.Numeric, nullable=False)
    truck_width = db.Column(db.Numeric, nullable=False)
    truck_height = db.Column(db.Numeric, nullable=False)
    truck_corner_radius = db.Column(db.Numeric, default=0)
    truck_base_weight = db.Column(db.Integer, nullable=False)
    truck_axles = db.Column(JSONB, default={'count': 2, 'positions': []})
    
    # Equipamiento y ventanas (JSONB)
    windows = db.Column(JSONB, default=[])
    equipment = db.Column(JSONB, default=[])
    
    # Pesos y contadores
    total_weight = db.Column(db.Integer, nullable=False)
    equipment_count = db.Column(db.Integer, default=0)
    window_count = db.Column(db.Integer, default=0)
    
    # Relaciones - comentadas temporalmente para prueba inicial
    # truck_model_ref = db.relationship('TruckModel', foreign_keys=[truck_model])
    # budget = db.relationship('ProjectBudget', back_populates='project', uselist=False)
    
    def __repr__(self):
        return f'<Project {self.client_name}>'
    
    def to_dict(self, include_equipment=False):
        """Convertir a diccionario para JSON"""
        result = {
            'id': self.id,
            'client_name': self.client_name,
            'description': self.description,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'updated_date': self.updated_date.isoformat() if self.updated_date else None,
            'truck': {
                'model': self.truck_model,
                'dimensions': {
                    'length': float(self.truck_length),
                    'width': float(self.truck_width),
                    'height': float(self.truck_height),
                    'corner_radius': float(self.truck_corner_radius) if self.truck_corner_radius else 0
                },
                'weight': {
                    'base_weight': self.truck_base_weight,
                    'total_weight': self.total_weight
                },
                'axles': self.truck_axles
            },
            'counters': {
                'equipment_count': self.equipment_count,
                'window_count': self.window_count
            }
        }
        
        if include_equipment:
            result['windows'] = self.windows
            result['equipment'] = self.equipment
            
        return result


class ProjectBudget(db.Model):
    """
    Modelo que representa los presupuestos de proyectos
    Mapea a la tabla 'project_budgets' de Supabase
    """
    __tablename__ = 'project_budgets'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = db.Column(db.String, db.ForeignKey('projects.id'))
    
    # Costos
    truck_cost = db.Column(db.Numeric, default=0)
    equipment_cost = db.Column(db.Numeric, default=0)
    materials_cost = db.Column(db.Numeric, default=0)
    labor_cost = db.Column(db.Numeric, default=0)
    total_cost = db.Column(db.Numeric, default=0)
    
    # Beneficios
    truck_profit = db.Column(db.Numeric, default=0)
    equipment_profit = db.Column(db.Numeric, default=0)
    materials_profit = db.Column(db.Numeric, default=0)
    total_profit = db.Column(db.Numeric, default=0)
    
    # Precios finales
    subtotal = db.Column(db.Numeric, default=0)
    vat_rate = db.Column(db.Numeric, default=21.00)
    vat_amount = db.Column(db.Numeric, default=0)
    final_price = db.Column(db.Numeric, default=0)
    
    # Configuración de mano de obra
    labor_rate_per_hour = db.Column(db.Numeric, default=50.00)
    include_labor = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones - comentadas temporalmente para prueba inicial
    # project = db.relationship('Project', back_populates='budget')
    
    def __repr__(self):
        return f'<ProjectBudget for {self.project_id}>'
    
    def calculate_totals(self):
        """Calcular todos los totales del presupuesto"""
        # Calcular costo total
        self.total_cost = (self.truck_cost or 0) + (self.equipment_cost or 0) + (self.materials_cost or 0) + (self.labor_cost or 0)
        
        # Calcular beneficio total
        self.total_profit = (self.truck_profit or 0) + (self.equipment_profit or 0) + (self.materials_profit or 0)
        
        # Calcular subtotal (costo + beneficio)
        self.subtotal = self.total_cost + self.total_profit
        
        # Calcular IVA
        self.vat_amount = self.subtotal * (self.vat_rate / 100)
        
        # Calcular precio final
        self.final_price = self.subtotal + self.vat_amount
        
        return self.final_price
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': str(self.id),
            'project_id': self.project_id,
            'costs': {
                'truck': float(self.truck_cost) if self.truck_cost else 0,
                'equipment': float(self.equipment_cost) if self.equipment_cost else 0,
                'materials': float(self.materials_cost) if self.materials_cost else 0,
                'labor': float(self.labor_cost) if self.labor_cost else 0,
                'total': float(self.total_cost) if self.total_cost else 0
            },
            'profits': {
                'truck': float(self.truck_profit) if self.truck_profit else 0,
                'equipment': float(self.equipment_profit) if self.equipment_profit else 0,
                'materials': float(self.materials_profit) if self.materials_profit else 0,
                'total': float(self.total_profit) if self.total_profit else 0
            },
            'pricing': {
                'subtotal': float(self.subtotal) if self.subtotal else 0,
                'vat_rate': float(self.vat_rate) if self.vat_rate else 0,
                'vat_amount': float(self.vat_amount) if self.vat_amount else 0,
                'final_price': float(self.final_price) if self.final_price else 0
            },
            'labor': {
                'rate_per_hour': float(self.labor_rate_per_hour) if self.labor_rate_per_hour else 0,
                'include_labor': self.include_labor
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Material(db.Model):
    """
    Modelo que representa los materiales
    Mapea a la tabla 'materials' de Supabase
    """
    __tablename__ = 'materials'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    category = db.Column(db.String, nullable=False)
    cost_per_unit = db.Column(db.Numeric, default=0)
    unit = db.Column(db.String, default='unidad')
    profit_margin = db.Column(db.Numeric, default=40.00)
    final_price_per_unit = db.Column(db.Numeric, default=0)
    supplier = db.Column(db.String, default='')
    description = db.Column(db.Text, default='')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Material {self.name}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'pricing': {
                'cost_per_unit': float(self.cost_per_unit) if self.cost_per_unit else 0,
                'profit_margin': float(self.profit_margin) if self.profit_margin else 0,
                'final_price_per_unit': float(self.final_price_per_unit) if self.final_price_per_unit else 0
            },
            'unit': self.unit,
            'supplier': self.supplier,
            'description': self.description,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PricingSetting(db.Model):
    """
    Modelo que representa la configuración de precios
    Mapea a la tabla 'pricing_settings' de Supabase
    """
    __tablename__ = 'pricing_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_name = db.Column(db.String, nullable=False, unique=True)
    setting_value = db.Column(db.Numeric, default=0)
    description = db.Column(db.Text, default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<PricingSetting {self.setting_name}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'id': self.id,
            'setting_name': self.setting_name,
            'setting_value': float(self.setting_value) if self.setting_value else 0,
            'description': self.description,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Config(db.Model):
    """
    Modelo que representa la configuración general
    Mapea a la tabla 'config' de Supabase
    """
    __tablename__ = 'config'
    
    key = db.Column(db.String, primary_key=True)
    value = db.Column(JSONB, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Config {self.key}>'
    
    def to_dict(self):
        """Convertir a diccionario para JSON"""
        return {
            'key': self.key,
            'value': self.value,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
