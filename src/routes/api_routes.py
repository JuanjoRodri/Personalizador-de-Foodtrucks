"""
Rutas que usan la API REST de Supabase directamente
"""

from flask import Blueprint, request, jsonify
from src.services.supabase_api_service import supabase_service
import uuid
import json

# Crear blueprints
trucks_api_bp = Blueprint('trucks_api', __name__)
equipment_api_bp = Blueprint('equipment_api', __name__)  
projects_api_bp = Blueprint('projects_api', __name__)
budgets_api_bp = Blueprint('budgets_api', __name__)
materials_api_bp = Blueprint('materials_api', __name__)


# ========== RUTAS DE MODELOS DE CAMIONES ==========

@trucks_api_bp.route('/', methods=['GET'])
def get_all_truck_models():
    """Obtener todos los modelos de camiones"""
    try:
        trucks = supabase_service.get_truck_models()
        
        # Adaptar formato para el frontend
        formatted_trucks = []
        for truck in trucks:
            formatted_truck = {
                'id': truck.get('id'),
                'name': truck.get('name'),
                'description': truck.get('description'),
                'dimensions': truck.get('dimensions', {}),
                'base_weight': truck.get('base_weight'),
                'pricing': {
                    'base_cost': truck.get('base_cost', 0),
                    'final_price': truck.get('final_price', 0),
                    'price_per_m2': truck.get('price_per_m2', 0)
                },
                'axles': truck.get('axles', {}),
                'fixed_dimensions': truck.get('fixed_dimensions', True)
            }
            formatted_trucks.append(formatted_truck)
        
        return jsonify({
            'success': True,
            'data': formatted_trucks,
            'message': 'Modelos de camiones obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener modelos de camiones: {str(e)}'
        }), 500


@trucks_api_bp.route('/<truck_id>', methods=['GET'])
def get_truck_model_by_id(truck_id):
    """Obtener modelo de camión específico"""
    try:
        truck = supabase_service.get_truck_model_by_id(truck_id)
        if not truck:
            return jsonify({
                'success': False,
                'message': 'Modelo de camión no encontrado'
            }), 404
        
        # Adaptar formato
        formatted_truck = {
            'id': truck.get('id'),
            'name': truck.get('name'),
            'description': truck.get('description'),
            'dimensions': truck.get('dimensions', {}),
            'base_weight': truck.get('base_weight'),
            'pricing': {
                'base_cost': truck.get('base_cost', 0),
                'final_price': truck.get('final_price', 0),
                'price_per_m2': truck.get('price_per_m2', 0)
            },
            'axles': truck.get('axles', {}),
            'fixed_dimensions': truck.get('fixed_dimensions', True)
        }
            
        return jsonify({
            'success': True,
            'data': formatted_truck,
            'message': 'Modelo de camión obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener modelo de camión: {str(e)}'
        }), 500


@trucks_api_bp.route('/<truck_id>', methods=['DELETE'])
def delete_truck_model(truck_id):
    """Eliminar modelo de camión"""
    try:
        success = supabase_service.delete_truck_model(truck_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Modelo de camión eliminado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al eliminar modelo de camión'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar modelo de camión: {str(e)}'
        }), 500


@trucks_api_bp.route('/<truck_id>', methods=['PUT'])
def update_truck_model(truck_id):
    """Actualizar modelo de camión"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        success = supabase_service.update_truck_model(truck_id, data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Modelo de camión actualizado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al actualizar modelo de camión'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar modelo de camión: {str(e)}'
        }), 500


@trucks_api_bp.route('/', methods=['POST'])
def create_truck_model():
    """Crear nuevo modelo de camión"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['id', 'name', 'base_weight', 'dimensions']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        truck = supabase_service.create_truck_model(data)
        
        if truck:
            return jsonify({
                'success': True,
                'data': truck,
                'message': 'Modelo de camión creado exitosamente'
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Error al crear modelo de camión - Verifique que el ID no exista'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear modelo de camión: {str(e)}'
        }), 500


# ========== RUTAS DE EQUIPAMIENTOS ==========

@equipment_api_bp.route('/types', methods=['GET'])
def get_equipment_types():
    """Obtener todos los tipos de equipamiento"""
    try:
        types = supabase_service.get_equipment_types()
        
        # Adaptar formato
        formatted_types = []
        for eq_type in types:
            formatted_type = {
                'id': eq_type.get('id'),
                'name': eq_type.get('name'),
                'emoji': eq_type.get('emoji'),
                'color': eq_type.get('color'),
                'pricing': {
                    'cost_price': eq_type.get('cost_price', 0),
                    'profit_margin': eq_type.get('profit_margin', 0),
                    'final_price': eq_type.get('final_price', 0)
                },
                'supplier': eq_type.get('supplier', ''),
                'installation_notes': eq_type.get('installation_notes', '')
            }
            formatted_types.append(formatted_type)
        
        return jsonify({
            'success': True,
            'data': formatted_types,
            'message': 'Tipos de equipamiento obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener tipos de equipamiento: {str(e)}'
        }), 500


@equipment_api_bp.route('/variants', methods=['GET'])
def get_equipment_variants():
    """Obtener variantes de equipamiento"""
    try:
        equipment_type_id = request.args.get('equipment_type_id')
        variants = supabase_service.get_equipment_variants(equipment_type_id)
        
        # Adaptar formato
        formatted_variants = []
        for variant in variants:
            formatted_variant = {
                'id': variant.get('id'),
                'name': variant.get('name'),
                'equipment_type_id': variant.get('equipment_type_id'),
                'equipment_type': variant.get('equipment_type'),
                'dimensions': {
                    'width': float(variant.get('width', 0)),
                    'height': float(variant.get('height', 0)),
                    'weight': int(variant.get('weight', 0))
                },
                'created_at': variant.get('created_at'),
                'updated_at': variant.get('updated_at')
            }
            formatted_variants.append(formatted_variant)
        
        return jsonify({
            'success': True,
            'data': formatted_variants,
            'message': 'Variantes de equipamiento obtenidas exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener variantes: {str(e)}'
        }), 500


@equipment_api_bp.route('/variants/<variant_id>', methods=['GET'])
def get_equipment_variant_by_id(variant_id):
    """Obtener variante específica"""
    try:
        variant = supabase_service.get_equipment_variant_by_id(variant_id)
        if not variant:
            return jsonify({
                'success': False,
                'message': 'Variante no encontrada'
            }), 404
        
        # Adaptar formato
        formatted_variant = {
            'id': variant.get('id'),
            'name': variant.get('name'),
            'equipment_type_id': variant.get('equipment_type_id'),
            'equipment_type': variant.get('equipment_type'),
            'dimensions': {
                'width': float(variant.get('width', 0)),
                'height': float(variant.get('height', 0)),
                'weight': int(variant.get('weight', 0))
            },
            'created_at': variant.get('created_at'),
            'updated_at': variant.get('updated_at')
        }
            
        return jsonify({
            'success': True,
            'data': formatted_variant,
            'message': 'Variante obtenida exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener variante: {str(e)}'
        }), 500


@equipment_api_bp.route('/search', methods=['GET'])
def search_equipment_variants():
    """Buscar variantes de equipamiento"""
    try:
        search_term = request.args.get('q', '').strip()
        equipment_type_id = request.args.get('equipment_type_id')
        
        if not search_term:
            return jsonify({
                'success': False,
                'message': 'Término de búsqueda requerido'
            }), 400
            
        variants = supabase_service.search_equipment_variants(search_term, equipment_type_id)
        
        # Adaptar formato
        formatted_variants = []
        for variant in variants:
            formatted_variant = {
                'id': variant.get('id'),
                'name': variant.get('name'),
                'equipment_type_id': variant.get('equipment_type_id'),
                'equipment_type': variant.get('equipment_type'),
                'dimensions': {
                    'width': float(variant.get('width', 0)),
                    'height': float(variant.get('height', 0)),
                    'weight': int(variant.get('weight', 0))
                }
            }
            formatted_variants.append(formatted_variant)
        
        return jsonify({
            'success': True,
            'data': formatted_variants,
            'message': f'Se encontraron {len(variants)} variantes'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en la búsqueda: {str(e)}'
        }), 500


@equipment_api_bp.route('/types', methods=['POST'])
def create_equipment_type():
    """Crear nuevo tipo de equipamiento"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['id', 'name', 'emoji', 'color']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        equipment_type = supabase_service.create_equipment_type(data)
        
        if equipment_type:
            return jsonify({
                'success': True,
                'data': equipment_type,
                'message': 'Tipo de equipamiento creado exitosamente'
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Error al crear tipo de equipamiento'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear tipo de equipamiento: {str(e)}'
        }), 500


@equipment_api_bp.route('/variants', methods=['POST'])
def create_equipment_variant():
    """Crear nueva variante de equipamiento"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['id', 'name', 'equipment_type_id', 'width', 'height', 'weight']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        variant = supabase_service.create_equipment_variant(data)
        
        if variant:
            return jsonify({
                'success': True,
                'data': variant,
                'message': 'Variante de equipamiento creada exitosamente'
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Error al crear variante de equipamiento'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear variante de equipamiento: {str(e)}'
        }), 500


@equipment_api_bp.route('/types/<type_id>', methods=['DELETE'])
def delete_equipment_type(type_id):
    """Eliminar tipo de equipamiento"""
    try:
        success = supabase_service.delete_equipment_type(type_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Tipo de equipamiento eliminado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al eliminar tipo de equipamiento'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar tipo de equipamiento: {str(e)}'
        }), 500


@equipment_api_bp.route('/variants/<variant_id>', methods=['DELETE'])
def delete_equipment_variant(variant_id):
    """Eliminar variante de equipamiento"""
    try:
        success = supabase_service.delete_equipment_variant(variant_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Variante de equipamiento eliminada exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al eliminar variante de equipamiento'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar variante de equipamiento: {str(e)}'
        }), 500


@equipment_api_bp.route('/variants/<variant_id>', methods=['PUT'])
def update_equipment_variant(variant_id):
    """Actualizar variante de equipamiento"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        success = supabase_service.update_equipment_variant(variant_id, data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Variante de equipamiento actualizada exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al actualizar variante de equipamiento'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar variante de equipamiento: {str(e)}'
        }), 500


# ========== RUTAS DE PROYECTOS ==========

@projects_api_bp.route('/', methods=['GET'])
def get_all_projects():
    """Obtener todos los proyectos"""
    try:
        client_name = request.args.get('client_name')
        projects = supabase_service.get_projects(client_name)
        
        return jsonify({
            'success': True,
            'data': projects,
            'message': 'Proyectos obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener proyectos: {str(e)}'
        }), 500


@projects_api_bp.route('/<project_id>', methods=['GET'])
def get_project_by_id(project_id):
    """Obtener proyecto específico con equipamientos"""
    try:
        project = supabase_service.get_project_by_id(project_id)
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project,
            'message': 'Proyecto obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener proyecto: {str(e)}'
        }), 500


@projects_api_bp.route('/', methods=['POST'])
def create_project():
    """Crear nuevo proyecto"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['client_name', 'truck_model']
        
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        # Generar ID único si no se proporciona
        if 'id' not in data:
            data['id'] = str(uuid.uuid4())
        
        # Obtener información del modelo de camión
        truck_model = supabase_service.get_truck_model_by_id(data['truck_model'])
        if not truck_model:
            return jsonify({
                'success': False,
                'message': 'Modelo de camión no encontrado'
            }), 400
        
        # Completar datos del proyecto con información del modelo
        dimensions = truck_model.get('dimensions', {})
        data.update({
            'truck_length': dimensions.get('length', 5),
            'truck_width': dimensions.get('width', 2),
            'truck_height': dimensions.get('height', 2.5),
            'truck_corner_radius': dimensions.get('cornerRadius', 0),
            'truck_base_weight': truck_model.get('base_weight', 1000),
            'truck_axles': truck_model.get('axles', {'count': 2, 'positions': []}),
            'total_weight': truck_model.get('base_weight', 1000),
            'equipment': [],
            'windows': [],
            'equipment_count': 0,
            'window_count': 0
        })
        
        project = supabase_service.create_project(data)
        
        if not project:
            return jsonify({
                'success': False,
                'message': 'Error al crear el proyecto'
            }), 500
        
        return jsonify({
            'success': True,
            'data': project,
            'message': 'Proyecto creado exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear proyecto: {str(e)}'
        }), 500


@projects_api_bp.route('/<project_id>/equipment', methods=['POST'])
def add_equipment_to_project(project_id):
    """Agregar equipamiento a proyecto"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['variant_id', 'position_x', 'position_y']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        # Validar posición antes de agregar
        validation = supabase_service.validate_equipment_placement(
            project_id, data['variant_id'], data['position_x'], data['position_y']
        )
        
        if not validation['valid']:
            return jsonify({
                'success': False,
                'message': validation['reason']
            }), 400
        
        # Obtener proyecto actual
        project = supabase_service.get_project_by_id(project_id)
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
        
        # Obtener equipamientos actuales
        current_equipment = project.get('equipment', [])
        
        # Agregar nuevo equipamiento
        new_equipment = {
            'id': str(uuid.uuid4()),
            'variant_id': data['variant_id'],
            'position': {
                'x': float(data['position_x']),
                'y': float(data['position_y']),
                'rotation': float(data.get('rotation', 0))
            },
            'quantity': int(data.get('quantity', 1)),
            'notes': data.get('notes', '')
        }
        
        current_equipment.append(new_equipment)
        
        # Actualizar proyecto
        update_data = {
            'equipment': current_equipment,
            'equipment_count': len(current_equipment)
        }
        
        updated_project = supabase_service.update_project(project_id, update_data)
        
        if not updated_project:
            return jsonify({
                'success': False,
                'message': 'Error al actualizar proyecto'
            }), 500
            
        return jsonify({
            'success': True,
            'data': updated_project,
            'message': 'Equipamiento agregado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al agregar equipamiento: {str(e)}'
        }), 500


@projects_api_bp.route('/<project_id>/equipment/<equipment_id>', methods=['DELETE'])
def remove_equipment_from_project(project_id, equipment_id):
    """Remover equipamiento de proyecto"""
    try:
        # Obtener proyecto actual
        project = supabase_service.get_project_by_id(project_id)
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
        
        # Filtrar equipamientos
        current_equipment = project.get('equipment', [])
        updated_equipment = [eq for eq in current_equipment if eq.get('id') != equipment_id]
        
        # Actualizar proyecto
        update_data = {
            'equipment': updated_equipment,
            'equipment_count': len(updated_equipment)
        }
        
        updated_project = supabase_service.update_project(project_id, update_data)
        
        if not updated_project:
            return jsonify({
                'success': False,
                'message': 'Error al actualizar proyecto'
            }), 500
            
        return jsonify({
            'success': True,
            'data': updated_project,
            'message': 'Equipamiento removido exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al remover equipamiento: {str(e)}'
        }), 500


@projects_api_bp.route('/<project_id>', methods=['DELETE'])
def delete_project(project_id):
    """Eliminar proyecto"""
    try:
        success = supabase_service.delete_project(project_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Proyecto eliminado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al eliminar proyecto'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar proyecto: {str(e)}'
        }), 500


@projects_api_bp.route('/<project_id>/validate-position', methods=['POST'])
def validate_equipment_placement(project_id):
    """Validar posición de equipamiento"""
    try:
        data = request.get_json()
        
        required_fields = ['variant_id', 'position_x', 'position_y']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        validation = supabase_service.validate_equipment_placement(
            project_id, data['variant_id'], data['position_x'], data['position_y']
        )
        
        return jsonify({
            'success': True,
            'data': validation,
            'message': 'Validación completada'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en validación: {str(e)}'
        }), 500


# ========== RUTAS DE PRESUPUESTOS ==========

@budgets_api_bp.route('/project/<project_id>', methods=['GET'])
def get_project_budget(project_id):
    """Obtener presupuesto de proyecto"""
    try:
        budget = supabase_service.get_project_budget(project_id)
        
        if not budget:
            return jsonify({
                'success': False,
                'message': 'Presupuesto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': budget,
            'message': 'Presupuesto obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener presupuesto: {str(e)}'
        }), 500


@budgets_api_bp.route('/project/<project_id>', methods=['POST'])
def create_or_update_budget(project_id):
    """Crear o actualizar presupuesto"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        budget = supabase_service.create_or_update_budget(project_id, data)
        
        if not budget:
            return jsonify({
                'success': False,
                'message': 'Error al actualizar presupuesto'
            }), 500
        
        return jsonify({
            'success': True,
            'data': budget,
            'message': 'Presupuesto actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar presupuesto: {str(e)}'
        }), 500


# ========== RUTAS DE MATERIALES ==========

@materials_api_bp.route('/', methods=['GET'])
def get_all_materials():
    """Obtener todos los materiales"""
    try:
        category = request.args.get('category')
        materials = supabase_service.get_materials(category)
        
        return jsonify({
            'success': True,
            'data': materials,
            'message': 'Materiales obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener materiales: {str(e)}'
        }), 500


@materials_api_bp.route('/search', methods=['GET'])
def search_materials():
    """Buscar materiales"""
    try:
        search_term = request.args.get('q', '').strip()
        
        if not search_term:
            return jsonify({
                'success': False,
                'message': 'Término de búsqueda requerido'
            }), 400
            
        materials = supabase_service.search_materials(search_term)
        
        return jsonify({
            'success': True,
            'data': materials,
            'message': f'Se encontraron {len(materials)} materiales'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en la búsqueda: {str(e)}'
        }), 500


@materials_api_bp.route('/', methods=['POST'])
def create_material():
    """Crear nuevo material"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar campos requeridos
        required_fields = ['name', 'category']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        material = supabase_service.create_material(data)
        
        if material:
            return jsonify({
                'success': True,
                'data': material,
                'message': 'Material creado exitosamente'
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Error al crear material'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear material: {str(e)}'
        }), 500


@materials_api_bp.route('/<int:material_id>', methods=['DELETE'])
def delete_material(material_id):
    """Eliminar material"""
    try:
        success = supabase_service.delete_material(material_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Material eliminado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Error al eliminar material'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar material: {str(e)}'
        }), 500
