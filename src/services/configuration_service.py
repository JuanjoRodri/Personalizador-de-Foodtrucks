"""
Servicio para gestión de Configuraciones de Food Trucks
Contiene la lógica de negocio para operaciones CRUD de configuraciones
"""

from typing import List, Optional
from src.models.configuration import Configuration, ConfigurationItem
from src.models.foodtruck import FoodTruck
from src.models.equipment import Equipment
from src.config.database import db


class ConfigurationService:
    """
    Servicio para gestionar operaciones de Configuraciones
    """
    
    def get_all(self, foodtruck_id: Optional[int] = None, 
                status: Optional[str] = None, 
                client_name: Optional[str] = None) -> List[Configuration]:
        """
        Obtener todas las configuraciones con filtros opcionales
        
        Args:
            foodtruck_id (Optional[int]): Filtrar por food truck
            status (Optional[str]): Filtrar por estado
            client_name (Optional[str]): Filtrar por cliente
            
        Returns:
            List[Configuration]: Lista de configuraciones
        """
        query = Configuration.query.filter_by(is_active=True)
        
        if foodtruck_id:
            query = query.filter_by(foodtruck_id=foodtruck_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if client_name:
            query = query.filter(Configuration.client_name.ilike(f'%{client_name}%'))
        
        return query.all()
    
    def get_by_id(self, configuration_id: int) -> Optional[Configuration]:
        """
        Obtener una configuración por su ID
        
        Args:
            configuration_id (int): ID de la configuración
            
        Returns:
            Optional[Configuration]: Configuración encontrada o None
        """
        return Configuration.query.filter_by(id=configuration_id, is_active=True).first()
    
    def create(self, data: dict) -> Configuration:
        """
        Crear una nueva configuración
        
        Args:
            data (dict): Datos de la configuración
            
        Returns:
            Configuration: Configuración creada
            
        Raises:
            ValueError: Si los datos son inválidos
        """
        # Validar datos requeridos
        required_fields = ['name', 'foodtruck_id']
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f'Campo requerido: {field}')
        
        # Validar que el food truck exista
        foodtruck = FoodTruck.query.filter_by(id=data['foodtruck_id'], is_active=True).first()
        if not foodtruck:
            raise ValueError('Food truck no encontrado o inactivo')
        
        # Crear nueva configuración
        configuration = Configuration(
            name=data['name'],
            description=data.get('description', ''),
            foodtruck_id=data['foodtruck_id'],
            client_name=data.get('client_name'),
            client_email=data.get('client_email'),
            project_reference=data.get('project_reference'),
            status=data.get('status', 'draft'),
            total_installation_cost=float(data.get('total_installation_cost', 0))
        )
        
        db.session.add(configuration)
        db.session.commit()
        
        return configuration
    
    def update(self, configuration_id: int, data: dict) -> Optional[Configuration]:
        """
        Actualizar una configuración existente
        
        Args:
            configuration_id (int): ID de la configuración
            data (dict): Datos a actualizar
            
        Returns:
            Optional[Configuration]: Configuración actualizada o None si no existe
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return None
        
        # Actualizar campos permitidos
        updatable_fields = [
            'name', 'description', 'client_name', 'client_email',
            'project_reference', 'status', 'total_installation_cost'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field == 'total_installation_cost':
                    setattr(configuration, field, float(data[field]) if data[field] else 0)
                else:
                    setattr(configuration, field, data[field])
        
        # Recalcular costos totales
        configuration.calculate_totals()
        
        db.session.commit()
        return configuration
    
    def delete(self, configuration_id: int) -> bool:
        """
        Eliminar una configuración
        
        Args:
            configuration_id (int): ID de la configuración
            
        Returns:
            bool: True si se eliminó correctamente, False si no existe
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return False
        
        # Soft delete - marcar como inactiva
        configuration.is_active = False
        db.session.commit()
        
        return True
    
    def add_equipment(self, configuration_id: int, data: dict) -> Optional[ConfigurationItem]:
        """
        Añadir un equipamiento a una configuración
        
        Args:
            configuration_id (int): ID de la configuración
            data (dict): Datos del item (equipment_id, posición, etc.)
            
        Returns:
            Optional[ConfigurationItem]: Item creado o None si hay error
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return None
        
        # Validar que el equipamiento exista
        equipment = Equipment.query.filter_by(id=data['equipment_id'], is_active=True).first()
        if not equipment:
            raise ValueError('Equipamiento no encontrado o inactivo')
        
        # Validar que la posición no esté ocupada (verificación básica)
        existing_item = ConfigurationItem.query.filter_by(
            configuration_id=configuration_id,
            position_x=data['position_x'],
            position_y=data['position_y']
        ).first()
        
        if existing_item:
            raise ValueError('Ya existe un equipamiento en esa posición')
        
        # Crear nuevo item
        item = ConfigurationItem(
            configuration_id=configuration_id,
            equipment_id=data['equipment_id'],
            position_x=float(data['position_x']),
            position_y=float(data['position_y']),
            position_z=float(data.get('position_z', 0)),
            rotation=float(data.get('rotation', 0)),
            quantity=int(data.get('quantity', 1)),
            unit_price=float(data['unit_price']) if data.get('unit_price') else equipment.price,
            notes=data.get('notes', '')
        )
        
        # Calcular costo total del item
        item.calculate_total_cost()
        
        db.session.add(item)
        db.session.commit()
        
        # Recalcular costos de la configuración
        configuration.calculate_totals()
        db.session.commit()
        
        return item
    
    def update_item(self, item_id: int, data: dict) -> Optional[ConfigurationItem]:
        """
        Actualizar un item específico de una configuración
        
        Args:
            item_id (int): ID del item
            data (dict): Datos a actualizar
            
        Returns:
            Optional[ConfigurationItem]: Item actualizado o None si no existe
        """
        item = ConfigurationItem.query.get(item_id)
        if not item:
            return None
        
        # Actualizar campos permitidos
        updatable_fields = [
            'position_x', 'position_y', 'position_z', 'rotation',
            'quantity', 'unit_price', 'notes'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field in ['position_x', 'position_y', 'position_z', 'rotation', 'unit_price']:
                    setattr(item, field, float(data[field]) if data[field] is not None else 0)
                elif field == 'quantity':
                    setattr(item, field, int(data[field]) if data[field] else 1)
                else:
                    setattr(item, field, data[field])
        
        # Recalcular costo total del item
        item.calculate_total_cost()
        
        db.session.commit()
        
        # Recalcular costos de la configuración
        item.configuration.calculate_totals()
        db.session.commit()
        
        return item
    
    def remove_equipment(self, item_id: int) -> bool:
        """
        Remover un equipamiento de una configuración
        
        Args:
            item_id (int): ID del item a remover
            
        Returns:
            bool: True si se removió correctamente, False si no existe
        """
        item = ConfigurationItem.query.get(item_id)
        if not item:
            return False
        
        configuration = item.configuration
        
        db.session.delete(item)
        db.session.commit()
        
        # Recalcular costos de la configuración
        configuration.calculate_totals()
        db.session.commit()
        
        return True
    
    def calculate_costs(self, configuration_id: int) -> Optional[float]:
        """
        Calcular los costos totales de una configuración
        
        Args:
            configuration_id (int): ID de la configuración
            
        Returns:
            Optional[float]: Costo total o None si no existe la configuración
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return None
        
        total_cost = configuration.calculate_totals()
        db.session.commit()
        
        return total_cost
    
    def validate_equipment_placement(self, configuration_id: int, equipment_id: int, 
                                   position_x: float, position_y: float) -> dict:
        """
        Validar si un equipamiento puede ser colocado en una posición específica
        
        Args:
            configuration_id (int): ID de la configuración
            equipment_id (int): ID del equipamiento
            position_x (float): Posición X
            position_y (float): Posición Y
            
        Returns:
            dict: Resultado de la validación
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return {'valid': False, 'reason': 'Configuración no encontrada'}
        
        equipment = Equipment.query.filter_by(id=equipment_id, is_active=True).first()
        if not equipment:
            return {'valid': False, 'reason': 'Equipamiento no encontrado'}
        
        # Verificar límites del food truck
        foodtruck = configuration.foodtruck
        if (position_x + equipment.width > foodtruck.width or 
            position_y + equipment.depth > foodtruck.length or
            position_x < 0 or position_y < 0):
            return {'valid': False, 'reason': 'Equipamiento fuera de los límites del food truck'}
        
        # Verificar colisiones con otros equipamientos
        for item in configuration.items:
            other_equipment = item.equipment
            
            # Calcular si hay solapamiento
            if (position_x < item.position_x + other_equipment.width and
                position_x + equipment.width > item.position_x and
                position_y < item.position_y + other_equipment.depth and
                position_y + equipment.depth > item.position_y):
                return {'valid': False, 'reason': 'Colisión con otro equipamiento'}
        
        return {'valid': True, 'reason': 'Posición válida'}
    
    def get_configuration_summary(self, configuration_id: int) -> Optional[dict]:
        """
        Obtener un resumen completo de una configuración
        
        Args:
            configuration_id (int): ID de la configuración
            
        Returns:
            Optional[dict]: Resumen de la configuración o None
        """
        configuration = self.get_by_id(configuration_id)
        if not configuration:
            return None
        
        items = list(configuration.items)
        
        # Calcular estadísticas
        total_items = len(items)
        categories_used = set()
        total_weight = 0
        total_power_consumption = 0
        
        for item in items:
            equipment = item.equipment
            if equipment.category:
                categories_used.add(equipment.category.name)
            
            if equipment.weight:
                total_weight += equipment.weight * item.quantity
            
            if equipment.power_consumption:
                total_power_consumption += equipment.power_consumption * item.quantity
        
        return {
            'configuration': configuration.to_dict(include_items=True),
            'summary': {
                'total_items': total_items,
                'categories_used': list(categories_used),
                'total_weight': total_weight,
                'total_power_consumption': total_power_consumption,
                'space_utilization': self._calculate_space_utilization(configuration)
            }
        }
    
    def _calculate_space_utilization(self, configuration: Configuration) -> float:
        """
        Calcular el porcentaje de utilización del espacio
        
        Args:
            configuration (Configuration): Configuración
            
        Returns:
            float: Porcentaje de utilización (0-100)
        """
        foodtruck_area = configuration.foodtruck.width * configuration.foodtruck.length
        used_area = 0
        
        for item in configuration.items:
            equipment_area = item.equipment.width * item.equipment.depth
            used_area += equipment_area * item.quantity
        
        return min((used_area / foodtruck_area) * 100, 100) if foodtruck_area > 0 else 0
