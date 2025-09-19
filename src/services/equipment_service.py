"""
Servicio para gestión de Equipamientos
Contiene la lógica de negocio para operaciones CRUD de equipamientos
"""

from typing import List, Optional
from src.models.equipment import Equipment, EquipmentCategory
from src.config.database import db


class EquipmentService:
    """
    Servicio para gestionar operaciones de Equipamientos
    """
    
    def get_all_categories(self) -> List[EquipmentCategory]:
        """
        Obtener todas las categorías de equipamientos activas
        
        Returns:
            List[EquipmentCategory]: Lista de categorías
        """
        return EquipmentCategory.query.filter_by(is_active=True).all()
    
    def get_category_by_id(self, category_id: int) -> Optional[EquipmentCategory]:
        """
        Obtener una categoría por ID
        
        Args:
            category_id (int): ID de la categoría
            
        Returns:
            Optional[EquipmentCategory]: Categoría encontrada o None
        """
        return EquipmentCategory.query.filter_by(id=category_id, is_active=True).first()
    
    def get_all(self, category_id: Optional[int] = None, active_only: bool = True) -> List[Equipment]:
        """
        Obtener todos los equipamientos
        
        Args:
            category_id (Optional[int]): Filtrar por categoría
            active_only (bool): Solo equipamientos activos
            
        Returns:
            List[Equipment]: Lista de equipamientos
        """
        query = Equipment.query
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        if category_id:
            query = query.filter_by(category_id=category_id)
        
        return query.all()
    
    def get_by_id(self, equipment_id: int) -> Optional[Equipment]:
        """
        Obtener un equipamiento por su ID
        
        Args:
            equipment_id (int): ID del equipamiento
            
        Returns:
            Optional[Equipment]: Equipamiento encontrado o None
        """
        return Equipment.query.filter_by(id=equipment_id, is_active=True).first()
    
    def search(self, search_term: str, category_id: Optional[int] = None) -> List[Equipment]:
        """
        Buscar equipamientos por nombre o descripción
        
        Args:
            search_term (str): Término de búsqueda
            category_id (Optional[int]): Filtrar por categoría
            
        Returns:
            List[Equipment]: Lista de equipamientos que coinciden
        """
        query = Equipment.query.filter(
            db.or_(
                Equipment.name.ilike(f'%{search_term}%'),
                Equipment.description.ilike(f'%{search_term}%'),
                Equipment.brand.ilike(f'%{search_term}%'),
                Equipment.model.ilike(f'%{search_term}%')
            ),
            Equipment.is_active == True
        )
        
        if category_id:
            query = query.filter_by(category_id=category_id)
        
        return query.all()
    
    def create(self, data: dict) -> Equipment:
        """
        Crear un nuevo equipamiento
        
        Args:
            data (dict): Datos del equipamiento
            
        Returns:
            Equipment: Equipamiento creado
            
        Raises:
            ValueError: Si los datos son inválidos
        """
        # Validar datos requeridos
        required_fields = ['name', 'category_id', 'width', 'height', 'depth']
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f'Campo requerido: {field}')
        
        # Validar que las dimensiones sean positivas
        for dimension in ['width', 'height', 'depth']:
            if data[dimension] <= 0:
                raise ValueError(f'{dimension} debe ser mayor que 0')
        
        # Validar que la categoría exista
        category = self.get_category_by_id(data['category_id'])
        if not category:
            raise ValueError('Categoría no encontrada o inactiva')
        
        # Crear nuevo equipamiento
        equipment = Equipment(
            name=data['name'],
            description=data.get('description', ''),
            category_id=data['category_id'],
            width=float(data['width']),
            height=float(data['height']),
            depth=float(data['depth']),
            weight=float(data['weight']) if data.get('weight') else None,
            image_url=data.get('image_url'),
            model_3d_url=data.get('model_3d_url'),
            power_consumption=float(data['power_consumption']) if data.get('power_consumption') else None,
            voltage=data.get('voltage'),
            has_water_connection=data.get('has_water_connection', False),
            has_gas_connection=data.get('has_gas_connection', False),
            price=float(data['price']) if data.get('price') else None,
            brand=data.get('brand'),
            model=data.get('model'),
            requires_ventilation=data.get('requires_ventilation', False),
            can_stack=data.get('can_stack', False),
            min_clearance=float(data.get('min_clearance', 0.1))
        )
        
        db.session.add(equipment)
        db.session.commit()
        
        return equipment
    
    def update(self, equipment_id: int, data: dict) -> Optional[Equipment]:
        """
        Actualizar un equipamiento existente
        
        Args:
            equipment_id (int): ID del equipamiento
            data (dict): Datos a actualizar
            
        Returns:
            Optional[Equipment]: Equipamiento actualizado o None si no existe
        """
        equipment = self.get_by_id(equipment_id)
        if not equipment:
            return None
        
        # Actualizar campos permitidos
        updatable_fields = [
            'name', 'description', 'category_id', 'width', 'height', 'depth',
            'weight', 'image_url', 'model_3d_url', 'power_consumption', 'voltage',
            'has_water_connection', 'has_gas_connection', 'price', 'brand', 'model',
            'requires_ventilation', 'can_stack', 'min_clearance'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field == 'category_id':
                    # Validar que la categoría exista
                    category = self.get_category_by_id(data['category_id'])
                    if not category:
                        raise ValueError('Categoría no encontrada o inactiva')
                
                if field in ['width', 'height', 'depth']:
                    # Validar dimensiones positivas
                    if data[field] <= 0:
                        raise ValueError(f'{field} debe ser mayor que 0')
                    setattr(equipment, field, float(data[field]))
                elif field in ['weight', 'power_consumption', 'price', 'min_clearance']:
                    # Campos numéricos opcionales
                    if data[field] is not None:
                        setattr(equipment, field, float(data[field]))
                    else:
                        setattr(equipment, field, None)
                else:
                    setattr(equipment, field, data[field])
        
        db.session.commit()
        return equipment
    
    def delete(self, equipment_id: int) -> bool:
        """
        Eliminar (desactivar) un equipamiento
        
        Args:
            equipment_id (int): ID del equipamiento
            
        Returns:
            bool: True si se eliminó correctamente, False si no existe
        """
        equipment = self.get_by_id(equipment_id)
        if not equipment:
            return False
        
        # Soft delete - solo marcar como inactivo
        equipment.is_active = False
        db.session.commit()
        
        return True
    
    def get_by_category(self, category_id: int) -> List[Equipment]:
        """
        Obtener todos los equipamientos de una categoría específica
        
        Args:
            category_id (int): ID de la categoría
            
        Returns:
            List[Equipment]: Lista de equipamientos de la categoría
        """
        return Equipment.query.filter_by(
            category_id=category_id,
            is_active=True
        ).all()
    
    def check_compatibility(self, equipment_id: int, foodtruck_dimensions: dict) -> dict:
        """
        Verificar si un equipamiento es compatible con las dimensiones de un food truck
        
        Args:
            equipment_id (int): ID del equipamiento
            foodtruck_dimensions (dict): Dimensiones del food truck
            
        Returns:
            dict: Resultado de compatibilidad
        """
        equipment = self.get_by_id(equipment_id)
        if not equipment:
            return {'compatible': False, 'reason': 'Equipamiento no encontrado'}
        
        # Verificar si cabe físicamente
        if (equipment.width > foodtruck_dimensions['width'] or 
            equipment.height > foodtruck_dimensions['height'] or
            equipment.depth > foodtruck_dimensions['length']):
            return {
                'compatible': False,
                'reason': 'Equipamiento demasiado grande para el food truck'
            }
        
        return {
            'compatible': True,
            'clearance_needed': equipment.min_clearance,
            'requires_ventilation': equipment.requires_ventilation,
            'power_requirements': {
                'consumption': equipment.power_consumption,
                'voltage': equipment.voltage
            },
            'connections_needed': {
                'water': equipment.has_water_connection,
                'gas': equipment.has_gas_connection
            }
        }
