"""
Servicios adaptados para trabajar con la estructura de Supabase
"""

from typing import List, Optional, Dict, Any
from src.models.supabase_models import (
    TruckModel, EquipmentType, EquipmentVariant, 
    Project, ProjectBudget, Material, PricingSetting
)
from src.config.database import db
import uuid


class TruckModelService:
    """
    Servicio para gestionar modelos de camiones
    """
    
    def get_all_active(self) -> List[TruckModel]:
        """Obtener todos los modelos de camiones"""
        return TruckModel.query.all()
    
    def get_by_id(self, truck_id: str) -> Optional[TruckModel]:
        """Obtener modelo por ID"""
        return TruckModel.query.get(truck_id)
    
    def create(self, data: Dict[str, Any]) -> TruckModel:
        """Crear nuevo modelo de camión"""
        truck = TruckModel(
            id=data['id'],
            name=data['name'],
            base_weight=data['base_weight'],
            description=data.get('description', ''),
            fixed_dimensions=data.get('fixed_dimensions', True),
            dimensions=data['dimensions'],
            axles=data['axles'],
            base_cost=data.get('base_cost', 0),
            profit_margin=data.get('profit_margin', 30.0),
            final_price=data.get('final_price', 0),
            price_per_m2=data.get('price_per_m2', 1500.0)
        )
        
        db.session.add(truck)
        db.session.commit()
        return truck


class EquipmentService:
    """
    Servicio para gestionar equipamientos
    """
    
    def get_all_types(self) -> List[EquipmentType]:
        """Obtener todos los tipos de equipamiento"""
        return EquipmentType.query.all()
    
    def get_all_variants(self, equipment_type_id: Optional[str] = None) -> List[EquipmentVariant]:
        """Obtener todas las variantes de equipamiento"""
        query = EquipmentVariant.query
        if equipment_type_id:
            query = query.filter_by(equipment_type_id=equipment_type_id)
        return query.all()
    
    def get_variant_by_id(self, variant_id: str) -> Optional[EquipmentVariant]:
        """Obtener variante por ID"""
        return EquipmentVariant.query.get(variant_id)
    
    def get_type_by_id(self, type_id: str) -> Optional[EquipmentType]:
        """Obtener tipo por ID"""
        return EquipmentType.query.get(type_id)
    
    def search_variants(self, search_term: str, equipment_type_id: Optional[str] = None) -> List[EquipmentVariant]:
        """Buscar variantes por nombre"""
        query = EquipmentVariant.query.filter(
            EquipmentVariant.name.ilike(f'%{search_term}%')
        )
        
        if equipment_type_id:
            query = query.filter_by(equipment_type_id=equipment_type_id)
        
        return query.all()


class ProjectService:
    """
    Servicio para gestionar proyectos
    """
    
    def get_all(self, client_name: Optional[str] = None) -> List[Project]:
        """Obtener todos los proyectos"""
        query = Project.query
        
        if client_name:
            query = query.filter(Project.client_name.ilike(f'%{client_name}%'))
        
        return query.order_by(Project.created_date.desc()).all()
    
    def get_by_id(self, project_id: str) -> Optional[Project]:
        """Obtener proyecto por ID"""
        return Project.query.get(project_id)
    
    def create(self, data: Dict[str, Any]) -> Project:
        """Crear nuevo proyecto"""
        project = Project(
            id=data['id'],
            client_name=data['client_name'],
            description=data.get('description', ''),
            truck_model=data['truck_model'],
            truck_length=data['truck_length'],
            truck_width=data['truck_width'],
            truck_height=data['truck_height'],
            truck_corner_radius=data.get('truck_corner_radius', 0),
            truck_base_weight=data['truck_base_weight'],
            truck_axles=data.get('truck_axles', {'count': 2, 'positions': []}),
            windows=data.get('windows', []),
            equipment=data.get('equipment', []),
            total_weight=data['total_weight'],
            equipment_count=data.get('equipment_count', 0),
            window_count=data.get('window_count', 0)
        )
        
        db.session.add(project)
        db.session.commit()
        
        return project
    
    def update(self, project_id: str, data: Dict[str, Any]) -> Optional[Project]:
        """Actualizar proyecto existente"""
        project = self.get_by_id(project_id)
        if not project:
            return None
        
        # Actualizar campos permitidos
        updatable_fields = [
            'client_name', 'description', 'truck_model', 'truck_length',
            'truck_width', 'truck_height', 'truck_corner_radius',
            'truck_base_weight', 'truck_axles', 'windows', 'equipment',
            'total_weight', 'equipment_count', 'window_count'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(project, field, data[field])
        
        db.session.commit()
        return project
    
    def add_equipment_to_project(self, project_id: str, equipment_data: Dict[str, Any]) -> Optional[Project]:
        """Agregar equipamiento a un proyecto"""
        project = self.get_by_id(project_id)
        if not project:
            return None
        
        # Obtener equipamiento actual
        current_equipment = project.equipment or []
        
        # Agregar nuevo equipamiento
        new_equipment = {
            'id': str(uuid.uuid4()),
            'variant_id': equipment_data['variant_id'],
            'position': {
                'x': equipment_data['position_x'],
                'y': equipment_data['position_y'],
                'rotation': equipment_data.get('rotation', 0)
            },
            'quantity': equipment_data.get('quantity', 1),
            'notes': equipment_data.get('notes', '')
        }
        
        current_equipment.append(new_equipment)
        
        # Actualizar proyecto
        project.equipment = current_equipment
        project.equipment_count = len(current_equipment)
        
        # Recalcular peso total
        self._recalculate_project_weight(project)
        
        db.session.commit()
        return project
    
    def remove_equipment_from_project(self, project_id: str, equipment_id: str) -> Optional[Project]:
        """Remover equipamiento de un proyecto"""
        project = self.get_by_id(project_id)
        if not project:
            return None
        
        # Filtrar equipamiento
        current_equipment = project.equipment or []
        updated_equipment = [eq for eq in current_equipment if eq.get('id') != equipment_id]
        
        # Actualizar proyecto
        project.equipment = updated_equipment
        project.equipment_count = len(updated_equipment)
        
        # Recalcular peso total
        self._recalculate_project_weight(project)
        
        db.session.commit()
        return project
    
    def update_equipment_position(self, project_id: str, equipment_id: str, position_data: Dict[str, Any]) -> Optional[Project]:
        """Actualizar posición de equipamiento en proyecto"""
        project = self.get_by_id(project_id)
        if not project:
            return None
        
        # Buscar y actualizar equipamiento
        current_equipment = project.equipment or []
        
        for equipment in current_equipment:
            if equipment.get('id') == equipment_id:
                equipment['position'].update({
                    'x': position_data.get('x', equipment['position']['x']),
                    'y': position_data.get('y', equipment['position']['y']),
                    'rotation': position_data.get('rotation', equipment['position']['rotation'])
                })
                break
        
        project.equipment = current_equipment
        db.session.commit()
        return project
    
    def _recalculate_project_weight(self, project: Project):
        """Recalcular peso total del proyecto"""
        total_weight = project.truck_base_weight
        
        # Agregar peso de equipamientos
        for equipment_item in project.equipment or []:
            variant = EquipmentVariant.query.get(equipment_item['variant_id'])
            if variant:
                quantity = equipment_item.get('quantity', 1)
                total_weight += variant.weight * quantity
        
        project.total_weight = total_weight
    
    def validate_equipment_placement(self, project_id: str, variant_id: str, position_x: float, position_y: float) -> Dict[str, Any]:
        """Validar colocación de equipamiento"""
        project = self.get_by_id(project_id)
        if not project:
            return {'valid': False, 'reason': 'Proyecto no encontrado'}
        
        variant = EquipmentVariant.query.get(variant_id)
        if not variant:
            return {'valid': False, 'reason': 'Equipamiento no encontrado'}
        
        # Verificar límites del camión
        if (position_x + float(variant.width) > float(project.truck_length) or 
            position_y + float(variant.height) > float(project.truck_width) or
            position_x < 0 or position_y < 0):
            return {'valid': False, 'reason': 'Equipamiento fuera de los límites del camión'}
        
        # Verificar colisiones con otros equipamientos
        for equipment_item in project.equipment or []:
            other_variant = EquipmentVariant.query.get(equipment_item['variant_id'])
            if not other_variant:
                continue
            
            other_pos = equipment_item['position']
            
            # Verificar solapamiento
            if (position_x < other_pos['x'] + float(other_variant.width) and
                position_x + float(variant.width) > other_pos['x'] and
                position_y < other_pos['y'] + float(other_variant.height) and
                position_y + float(variant.height) > other_pos['y']):
                return {'valid': False, 'reason': 'Colisión con otro equipamiento'}
        
        return {'valid': True, 'reason': 'Posición válida'}


class BudgetService:
    """
    Servicio para gestionar presupuestos
    """
    
    def get_by_project_id(self, project_id: str) -> Optional[ProjectBudget]:
        """Obtener presupuesto por ID de proyecto"""
        return ProjectBudget.query.filter_by(project_id=project_id).first()
    
    def create_or_update_budget(self, project_id: str, data: Dict[str, Any]) -> ProjectBudget:
        """Crear o actualizar presupuesto"""
        budget = self.get_by_project_id(project_id)
        
        if not budget:
            budget = ProjectBudget(project_id=project_id)
            db.session.add(budget)
        
        # Actualizar campos
        updatable_fields = [
            'truck_cost', 'equipment_cost', 'materials_cost', 'labor_cost',
            'truck_profit', 'equipment_profit', 'materials_profit',
            'vat_rate', 'labor_rate_per_hour', 'include_labor'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(budget, field, data[field])
        
        # Calcular totales
        budget.calculate_totals()
        
        db.session.commit()
        return budget
    
    def calculate_project_budget(self, project_id: str) -> Optional[ProjectBudget]:
        """Calcular presupuesto automáticamente basado en el proyecto"""
        project = Project.query.get(project_id)
        if not project:
            return None
        
        budget = self.get_by_project_id(project_id)
        if not budget:
            budget = ProjectBudget(project_id=project_id)
            db.session.add(budget)
        
        # Calcular costo del camión
        truck_model = TruckModel.query.get(project.truck_model)
        if truck_model:
            # Calcular por m2 si no hay precio fijo
            if truck_model.final_price and truck_model.final_price > 0:
                budget.truck_cost = truck_model.final_price
            else:
                area = float(project.truck_length) * float(project.truck_width)
                budget.truck_cost = area * float(truck_model.price_per_m2 or 1500)
            
            # Calcular beneficio del camión
            budget.truck_profit = budget.truck_cost * (float(truck_model.profit_margin or 30) / 100)
        
        # Calcular costo de equipamientos
        equipment_cost = 0
        equipment_profit = 0
        
        for equipment_item in project.equipment or []:
            variant = EquipmentVariant.query.get(equipment_item['variant_id'])
            if variant and variant.equipment_type:
                quantity = equipment_item.get('quantity', 1)
                unit_cost = float(variant.equipment_type.final_price or 0)
                
                equipment_cost += unit_cost * quantity
                
                # Calcular beneficio
                margin = float(variant.equipment_type.profit_margin or 25) / 100
                equipment_profit += (unit_cost * margin) * quantity
        
        budget.equipment_cost = equipment_cost
        budget.equipment_profit = equipment_profit
        
        # Calcular totales
        budget.calculate_totals()
        
        db.session.commit()
        return budget


class MaterialService:
    """
    Servicio para gestionar materiales
    """
    
    def get_all_active(self) -> List[Material]:
        """Obtener todos los materiales activos"""
        return Material.query.filter_by(is_active=True).all()
    
    def get_by_category(self, category: str) -> List[Material]:
        """Obtener materiales por categoría"""
        return Material.query.filter_by(category=category, is_active=True).all()
    
    def search(self, search_term: str) -> List[Material]:
        """Buscar materiales por nombre"""
        return Material.query.filter(
            Material.name.ilike(f'%{search_term}%'),
            Material.is_active == True
        ).all()


class PricingService:
    """
    Servicio para gestionar configuración de precios
    """
    
    def get_all_settings(self) -> List[PricingSetting]:
        """Obtener todas las configuraciones de precios"""
        return PricingSetting.query.all()
    
    def get_setting(self, setting_name: str) -> Optional[PricingSetting]:
        """Obtener configuración específica"""
        return PricingSetting.query.filter_by(setting_name=setting_name).first()
    
    def update_setting(self, setting_name: str, value: float, description: str = '') -> PricingSetting:
        """Actualizar o crear configuración"""
        setting = self.get_setting(setting_name)
        
        if not setting:
            setting = PricingSetting(
                setting_name=setting_name,
                setting_value=value,
                description=description
            )
            db.session.add(setting)
        else:
            setting.setting_value = value
            if description:
                setting.description = description
        
        db.session.commit()
        return setting
