"""
Servicio para gestión de Food Trucks
Contiene la lógica de negocio para operaciones CRUD de food trucks
"""

from typing import List, Optional
from src.models.foodtruck import FoodTruck
from src.config.database import db


class FoodTruckService:
    """
    Servicio para gestionar operaciones de Food Trucks
    """
    
    def get_all_active(self) -> List[FoodTruck]:
        """
        Obtener todos los food trucks activos
        
        Returns:
            List[FoodTruck]: Lista de food trucks activos
        """
        return FoodTruck.query.filter_by(is_active=True).all()
    
    def get_all(self) -> List[FoodTruck]:
        """
        Obtener todos los food trucks (activos e inactivos)
        
        Returns:
            List[FoodTruck]: Lista de todos los food trucks
        """
        return FoodTruck.query.all()
    
    def get_by_id(self, foodtruck_id: int) -> Optional[FoodTruck]:
        """
        Obtener un food truck por su ID
        
        Args:
            foodtruck_id (int): ID del food truck
            
        Returns:
            Optional[FoodTruck]: Food truck encontrado o None
        """
        return FoodTruck.query.filter_by(id=foodtruck_id, is_active=True).first()
    
    def create(self, data: dict) -> FoodTruck:
        """
        Crear un nuevo food truck
        
        Args:
            data (dict): Datos del food truck
            
        Returns:
            FoodTruck: Food truck creado
            
        Raises:
            ValueError: Si los datos son inválidos
        """
        # Validar datos requeridos
        required_fields = ['name', 'length', 'width', 'height']
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f'Campo requerido: {field}')
        
        # Validar que las dimensiones sean positivas
        for dimension in ['length', 'width', 'height']:
            if data[dimension] <= 0:
                raise ValueError(f'{dimension} debe ser mayor que 0')
        
        # Verificar que no exista otro food truck con el mismo nombre
        existing = FoodTruck.query.filter_by(name=data['name']).first()
        if existing:
            raise ValueError(f'Ya existe un food truck con el nombre: {data["name"]}')
        
        # Crear nuevo food truck
        foodtruck = FoodTruck(
            name=data['name'],
            description=data.get('description', ''),
            length=float(data['length']),
            width=float(data['width']),
            height=float(data['height']),
            base_image_url=data.get('base_image_url'),
            color_primary=data.get('color_primary', '#FFFFFF'),
            color_secondary=data.get('color_secondary', '#000000')
        )
        
        db.session.add(foodtruck)
        db.session.commit()
        
        return foodtruck
    
    def update(self, foodtruck_id: int, data: dict) -> Optional[FoodTruck]:
        """
        Actualizar un food truck existente
        
        Args:
            foodtruck_id (int): ID del food truck
            data (dict): Datos a actualizar
            
        Returns:
            Optional[FoodTruck]: Food truck actualizado o None si no existe
        """
        foodtruck = self.get_by_id(foodtruck_id)
        if not foodtruck:
            return None
        
        # Actualizar campos permitidos
        updatable_fields = [
            'name', 'description', 'length', 'width', 'height',
            'base_image_url', 'color_primary', 'color_secondary'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field == 'name':
                    # Verificar que no exista otro food truck con el mismo nombre
                    existing = FoodTruck.query.filter(
                        FoodTruck.name == data['name'],
                        FoodTruck.id != foodtruck_id
                    ).first()
                    if existing:
                        raise ValueError(f'Ya existe un food truck con el nombre: {data["name"]}')
                
                if field in ['length', 'width', 'height']:
                    # Validar dimensiones positivas
                    if data[field] <= 0:
                        raise ValueError(f'{field} debe ser mayor que 0')
                    setattr(foodtruck, field, float(data[field]))
                else:
                    setattr(foodtruck, field, data[field])
        
        db.session.commit()
        return foodtruck
    
    def delete(self, foodtruck_id: int) -> bool:
        """
        Eliminar (desactivar) un food truck
        
        Args:
            foodtruck_id (int): ID del food truck
            
        Returns:
            bool: True si se eliminó correctamente, False si no existe
        """
        foodtruck = self.get_by_id(foodtruck_id)
        if not foodtruck:
            return False
        
        # Soft delete - solo marcar como inactivo
        foodtruck.is_active = False
        db.session.commit()
        
        return True
    
    def search_by_name(self, name: str) -> List[FoodTruck]:
        """
        Buscar food trucks por nombre
        
        Args:
            name (str): Término de búsqueda
            
        Returns:
            List[FoodTruck]: Lista de food trucks que coinciden
        """
        return FoodTruck.query.filter(
            FoodTruck.name.ilike(f'%{name}%'),
            FoodTruck.is_active == True
        ).all()
    
    def get_dimensions(self, foodtruck_id: int) -> Optional[dict]:
        """
        Obtener las dimensiones de un food truck
        
        Args:
            foodtruck_id (int): ID del food truck
            
        Returns:
            Optional[dict]: Diccionario con dimensiones o None
        """
        foodtruck = self.get_by_id(foodtruck_id)
        if not foodtruck:
            return None
        
        return {
            'length': foodtruck.length,
            'width': foodtruck.width,
            'height': foodtruck.height,
            'area': foodtruck.length * foodtruck.width,
            'volume': foodtruck.length * foodtruck.width * foodtruck.height
        }
