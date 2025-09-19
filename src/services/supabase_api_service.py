"""
Servicio para conectar directamente con la API REST de Supabase
"""

import requests
from typing import List, Dict, Any, Optional
from src.config.settings import Config


class SupabaseAPIService:
    """
    Servicio para interactuar directamente con la API REST de Supabase
    """
    
    def __init__(self):
        self.base_url = Config.SUPABASE_URL
        self.api_key = Config.SUPABASE_KEY
        self.headers = {
            'apikey': self.api_key,
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'Prefer': 'return=representation'  # Para que Supabase devuelva los datos creados
        }
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict:
        """Hacer request a la API de Supabase"""
        url = f"{self.base_url}/rest/v1/{endpoint}"
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=self.headers, params=params)
            elif method == 'POST':
                response = requests.post(url, headers=self.headers, json=data)
            elif method == 'PUT':
                response = requests.put(url, headers=self.headers, json=data)
            elif method == 'DELETE':
                response = requests.delete(url, headers=self.headers)
            
            if response.status_code in [200, 201, 204]:
                try:
                    response_data = response.json() if response.text else []
                    return {'success': True, 'data': response_data}
                except:
                    return {'success': True, 'data': []}
            else:
                error_detail = response.text
                try:
                    error_json = response.json()
                    error_detail = error_json.get('message', error_json.get('hint', response.text))
                except:
                    pass
                return {'success': False, 'error': error_detail, 'status': response.status_code}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # ========== TRUCK MODELS ==========
    
    def get_truck_models(self) -> List[Dict]:
        """Obtener todos los modelos de camiones"""
        result = self._make_request('GET', 'truck_models')
        if result['success']:
            return result['data']
        return []
    
    def get_truck_model_by_id(self, truck_id: str) -> Optional[Dict]:
        """Obtener modelo de camión por ID"""
        result = self._make_request('GET', f'truck_models?id=eq.{truck_id}')
        if result['success'] and result['data']:
            return result['data'][0]
        return None
    
    # ========== EQUIPMENT TYPES ==========
    
    def get_equipment_types(self) -> List[Dict]:
        """Obtener todos los tipos de equipamiento"""
        result = self._make_request('GET', 'equipment_types')
        if result['success']:
            return result['data']
        return []
    
    def get_equipment_type_by_id(self, type_id: str) -> Optional[Dict]:
        """Obtener tipo de equipamiento por ID"""
        result = self._make_request('GET', f'equipment_types?id=eq.{type_id}')
        if result['success'] and result['data']:
            return result['data'][0]
        return None
    
    # ========== EQUIPMENT VARIANTS ==========
    
    def get_equipment_variants(self, equipment_type_id: str = None) -> List[Dict]:
        """Obtener variantes de equipamiento"""
        endpoint = 'equipment_variants'
        if equipment_type_id:
            endpoint += f'?equipment_type_id=eq.{equipment_type_id}'
        
        result = self._make_request('GET', endpoint)
        if result['success']:
            # Enriquecer con información del tipo
            variants = result['data']
            for variant in variants:
                if variant.get('equipment_type_id'):
                    eq_type = self.get_equipment_type_by_id(variant['equipment_type_id'])
                    if eq_type:
                        variant['equipment_type'] = eq_type
            return variants
        return []
    
    def get_equipment_variant_by_id(self, variant_id: str) -> Optional[Dict]:
        """Obtener variante por ID"""
        result = self._make_request('GET', f'equipment_variants?id=eq.{variant_id}')
        if result['success'] and result['data']:
            variant = result['data'][0]
            # Enriquecer con información del tipo
            if variant.get('equipment_type_id'):
                eq_type = self.get_equipment_type_by_id(variant['equipment_type_id'])
                if eq_type:
                    variant['equipment_type'] = eq_type
            return variant
        return None
    
    def search_equipment_variants(self, search_term: str, equipment_type_id: str = None) -> List[Dict]:
        """Buscar variantes por nombre"""
        endpoint = f'equipment_variants?name=ilike.*{search_term}*'
        if equipment_type_id:
            endpoint += f'&equipment_type_id=eq.{equipment_type_id}'
        
        result = self._make_request('GET', endpoint)
        if result['success']:
            variants = result['data']
            for variant in variants:
                if variant.get('equipment_type_id'):
                    eq_type = self.get_equipment_type_by_id(variant['equipment_type_id'])
                    if eq_type:
                        variant['equipment_type'] = eq_type
            return variants
        return []
    
    # ========== PROJECTS ==========
    
    def get_projects(self, client_name: str = None) -> List[Dict]:
        """Obtener todos los proyectos"""
        endpoint = 'projects'
        if client_name:
            endpoint += f'?client_name=ilike.*{client_name}*'
        
        result = self._make_request('GET', endpoint + '&order=created_date.desc')
        if result['success']:
            return result['data']
        return []
    
    def get_project_by_id(self, project_id: str) -> Optional[Dict]:
        """Obtener proyecto por ID"""
        result = self._make_request('GET', f'projects?id=eq.{project_id}')
        if result['success'] and result['data']:
            project = result['data'][0]
            # Enriquecer con información del modelo de camión
            if project.get('truck_model'):
                truck_model = self.get_truck_model_by_id(project['truck_model'])
                if truck_model:
                    project['truck_model_data'] = truck_model
            return project
        return None
    
    def create_project(self, data: Dict) -> Optional[Dict]:
        """Crear nuevo proyecto"""
        result = self._make_request('POST', 'projects', data)
        if result['success']:
            return result['data'][0] if result['data'] else data
        return None
    
    def update_project(self, project_id: str, data: Dict) -> Optional[Dict]:
        """Actualizar proyecto"""
        result = self._make_request('PUT', f'projects?id=eq.{project_id}', data)
        if result['success']:
            return self.get_project_by_id(project_id)
        return None
    
    # ========== PROJECT BUDGETS ==========
    
    def get_project_budget(self, project_id: str) -> Optional[Dict]:
        """Obtener presupuesto de proyecto"""
        result = self._make_request('GET', f'project_budgets?project_id=eq.{project_id}')
        if result['success'] and result['data']:
            return result['data'][0]
        return None
    
    def create_or_update_budget(self, project_id: str, data: Dict) -> Optional[Dict]:
        """Crear o actualizar presupuesto"""
        existing = self.get_project_budget(project_id)
        
        if existing:
            # Actualizar existente
            result = self._make_request('PUT', f'project_budgets?project_id=eq.{project_id}', data)
        else:
            # Crear nuevo
            data['project_id'] = project_id
            result = self._make_request('POST', 'project_budgets', data)
        
        if result['success']:
            return self.get_project_budget(project_id)
        return None
    
    # ========== MATERIALS ==========
    
    def get_materials(self, category: str = None, active_only: bool = True) -> List[Dict]:
        """Obtener materiales"""
        endpoint = 'materials'
        params = []
        
        if active_only:
            params.append('is_active=eq.true')
        
        if category:
            params.append(f'category=eq.{category}')
        
        if params:
            endpoint += '?' + '&'.join(params)
        
        result = self._make_request('GET', endpoint)
        if result['success']:
            return result['data']
        return []
    
    def search_materials(self, search_term: str) -> List[Dict]:
        """Buscar materiales por nombre"""
        result = self._make_request('GET', f'materials?name=ilike.*{search_term}*&is_active=eq.true')
        if result['success']:
            return result['data']
        return []
    
    # ========== PRICING SETTINGS ==========
    
    def get_pricing_settings(self) -> List[Dict]:
        """Obtener configuraciones de precios"""
        result = self._make_request('GET', 'pricing_settings')
        if result['success']:
            return result['data']
        return []
    
    def get_pricing_setting(self, setting_name: str) -> Optional[Dict]:
        """Obtener configuración específica"""
        result = self._make_request('GET', f'pricing_settings?setting_name=eq.{setting_name}')
        if result['success'] and result['data']:
            return result['data'][0]
        return None
    
    def update_pricing_setting(self, setting_name: str, value: float, description: str = '') -> Optional[Dict]:
        """Actualizar configuración de precios"""
        existing = self.get_pricing_setting(setting_name)
        
        data = {
            'setting_name': setting_name,
            'setting_value': value,
            'description': description
        }
        
        if existing:
            result = self._make_request('PUT', f'pricing_settings?setting_name=eq.{setting_name}', data)
        else:
            result = self._make_request('POST', 'pricing_settings', data)
        
        if result['success']:
            return self.get_pricing_setting(setting_name)
        return None
    
    # ========== HELPER METHODS ==========
    
    def validate_equipment_placement(self, project_id: str, variant_id: str, position_x: float, position_y: float) -> Dict:
        """Validar colocación de equipamiento"""
        project = self.get_project_by_id(project_id)
        if not project:
            return {'valid': False, 'reason': 'Proyecto no encontrado'}
        
        variant = self.get_equipment_variant_by_id(variant_id)
        if not variant:
            return {'valid': False, 'reason': 'Equipamiento no encontrado'}
        
        # Verificar límites del camión
        truck_length = float(project.get('truck_length', 0))
        truck_width = float(project.get('truck_width', 0))
        
        variant_width = float(variant.get('width', 0))
        variant_height = float(variant.get('height', 0))
        
        if (position_x + variant_width > truck_length or 
            position_y + variant_height > truck_width or
            position_x < 0 or position_y < 0):
            return {'valid': False, 'reason': 'Equipamiento fuera de los límites del camión'}
        
        # Verificar colisiones con otros equipamientos
        current_equipment = project.get('equipment', [])
        
        for equipment_item in current_equipment:
            if equipment_item.get('variant_id') == variant_id:
                continue  # Skip mismo equipamiento
            
            other_variant = self.get_equipment_variant_by_id(equipment_item.get('variant_id'))
            if not other_variant:
                continue
            
            other_pos = equipment_item.get('position', {})
            other_x = float(other_pos.get('x', 0))
            other_y = float(other_pos.get('y', 0))
            other_width = float(other_variant.get('width', 0))
            other_height = float(other_variant.get('height', 0))
            
            # Verificar solapamiento
            if (position_x < other_x + other_width and
                position_x + variant_width > other_x and
                position_y < other_y + other_height and
                position_y + variant_height > other_y):
                return {'valid': False, 'reason': 'Colisión con otro equipamiento'}
        
        return {'valid': True, 'reason': 'Posición válida'}
    
    # ========== DELETE FUNCTIONS ==========
    
    def delete_truck_model(self, truck_id: str) -> bool:
        """Eliminar modelo de camión"""
        result = self._make_request('DELETE', f'truck_models?id=eq.{truck_id}')
        return result['success']
    
    def delete_equipment_type(self, type_id: str) -> bool:
        """Eliminar tipo de equipamiento"""
        result = self._make_request('DELETE', f'equipment_types?id=eq.{type_id}')
        return result['success']
    
    def delete_equipment_variant(self, variant_id: str) -> bool:
        """Eliminar variante de equipamiento"""
        result = self._make_request('DELETE', f'equipment_variants?id=eq.{variant_id}')
        return result['success']
    
    def delete_project(self, project_id: str) -> bool:
        """Eliminar proyecto"""
        result = self._make_request('DELETE', f'projects?id=eq.{project_id}')
        return result['success']
    
    def delete_material(self, material_id: int) -> bool:
        """Eliminar material"""
        result = self._make_request('DELETE', f'materials?id=eq.{material_id}')
        return result['success']
    
    # ========== UPDATE FUNCTIONS ==========
    
    def update_truck_model(self, truck_id: str, data: Dict[str, Any]) -> bool:
        """Actualizar modelo de camión"""
        result = self._make_request('PUT', f'truck_models?id=eq.{truck_id}', data)
        return result['success']
    
    def update_equipment_type(self, type_id: str, data: Dict[str, Any]) -> bool:
        """Actualizar tipo de equipamiento"""
        result = self._make_request('PUT', f'equipment_types?id=eq.{type_id}', data)
        return result['success']
    
    def update_equipment_variant(self, variant_id: str, data: Dict[str, Any]) -> bool:
        """Actualizar variante de equipamiento"""
        result = self._make_request('PUT', f'equipment_variants?id=eq.{variant_id}', data)
        return result['success']
    
    def update_material(self, material_id: int, data: Dict[str, Any]) -> bool:
        """Actualizar material"""
        result = self._make_request('PUT', f'materials?id=eq.{material_id}', data)
        return result['success']
    
    # ========== CREATE FUNCTIONS ==========
    
    def create_truck_model(self, data: Dict[str, Any]) -> Optional[Dict]:
        """Crear nuevo modelo de camión"""
        result = self._make_request('POST', 'truck_models', data)
        if result['success']:
            return result['data'][0] if result['data'] else data
        return None
    
    def create_equipment_type(self, data: Dict[str, Any]) -> Optional[Dict]:
        """Crear nuevo tipo de equipamiento"""
        result = self._make_request('POST', 'equipment_types', data)
        if result['success']:
            return result['data'][0] if result['data'] else data
        return None
    
    def create_equipment_variant(self, data: Dict[str, Any]) -> Optional[Dict]:
        """Crear nueva variante de equipamiento"""
        result = self._make_request('POST', 'equipment_variants', data)
        if result['success']:
            return result['data'][0] if result['data'] else data
        return None
    
    def create_material(self, data: Dict[str, Any]) -> Optional[Dict]:
        """Crear nuevo material"""
        result = self._make_request('POST', 'materials', data)
        if result['success']:
            return result['data'][0] if result['data'] else data
        return None


# Instancia global del servicio
supabase_service = SupabaseAPIService()
