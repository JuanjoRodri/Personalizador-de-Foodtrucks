"""
Rutas adaptadas para la estructura de Supabase
"""

from flask import Blueprint, request, jsonify
from src.services.supabase_services import (
    TruckModelService, EquipmentService, ProjectService, 
    BudgetService, MaterialService, PricingService
)

# Crear blueprints
truck_bp = Blueprint('trucks', __name__)
equipment_bp = Blueprint('equipment', __name__)  
project_bp = Blueprint('projects', __name__)
budget_bp = Blueprint('budgets', __name__)
material_bp = Blueprint('materials', __name__)

# Instanciar servicios
truck_service = TruckModelService()
equipment_service = EquipmentService()
project_service = ProjectService()
budget_service = BudgetService()
material_service = MaterialService()
pricing_service = PricingService()


# ========== RUTAS DE MODELOS DE CAMIONES ==========

@truck_bp.route('/', methods=['GET'])
def get_all_truck_models():
    """Obtener todos los modelos de camiones"""
    try:
        trucks = truck_service.get_all_active()
        return jsonify({
            'success': True,
            'data': [truck.to_dict() for truck in trucks],
            'message': 'Modelos de camiones obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener modelos de camiones: {str(e)}'
        }), 500


@truck_bp.route('/<truck_id>', methods=['GET'])
def get_truck_model_by_id(truck_id):
    """Obtener modelo de camión específico"""
    try:
        truck = truck_service.get_by_id(truck_id)
        if not truck:
            return jsonify({
                'success': False,
                'message': 'Modelo de camión no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': truck.to_dict(),
            'message': 'Modelo de camión obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener modelo de camión: {str(e)}'
        }), 500


# ========== RUTAS DE EQUIPAMIENTOS ==========

@equipment_bp.route('/types', methods=['GET'])
def get_equipment_types():
    """Obtener todos los tipos de equipamiento"""
    try:
        types = equipment_service.get_all_types()
        return jsonify({
            'success': True,
            'data': [eq_type.to_dict() for eq_type in types],
            'message': 'Tipos de equipamiento obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener tipos de equipamiento: {str(e)}'
        }), 500


@equipment_bp.route('/variants', methods=['GET'])
def get_equipment_variants():
    """Obtener variantes de equipamiento"""
    try:
        equipment_type_id = request.args.get('equipment_type_id')
        variants = equipment_service.get_all_variants(equipment_type_id)
        
        return jsonify({
            'success': True,
            'data': [variant.to_dict() for variant in variants],
            'message': 'Variantes de equipamiento obtenidas exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener variantes: {str(e)}'
        }), 500


@equipment_bp.route('/variants/<variant_id>', methods=['GET'])
def get_equipment_variant_by_id(variant_id):
    """Obtener variante específica"""
    try:
        variant = equipment_service.get_variant_by_id(variant_id)
        if not variant:
            return jsonify({
                'success': False,
                'message': 'Variante no encontrada'
            }), 404
            
        return jsonify({
            'success': True,
            'data': variant.to_dict(),
            'message': 'Variante obtenida exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener variante: {str(e)}'
        }), 500


@equipment_bp.route('/search', methods=['GET'])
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
            
        variants = equipment_service.search_variants(search_term, equipment_type_id)
        
        return jsonify({
            'success': True,
            'data': [variant.to_dict() for variant in variants],
            'message': f'Se encontraron {len(variants)} variantes'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en la búsqueda: {str(e)}'
        }), 500


# ========== RUTAS DE PROYECTOS ==========

@project_bp.route('/', methods=['GET'])
def get_all_projects():
    """Obtener todos los proyectos"""
    try:
        client_name = request.args.get('client_name')
        projects = project_service.get_all(client_name)
        
        return jsonify({
            'success': True,
            'data': [project.to_dict() for project in projects],
            'message': 'Proyectos obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener proyectos: {str(e)}'
        }), 500


@project_bp.route('/<project_id>', methods=['GET'])
def get_project_by_id(project_id):
    """Obtener proyecto específico con equipamientos"""
    try:
        project = project_service.get_by_id(project_id)
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Proyecto obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener proyecto: {str(e)}'
        }), 500


@project_bp.route('/', methods=['POST'])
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
        required_fields = ['id', 'client_name', 'truck_model', 'truck_length', 
                          'truck_width', 'truck_height', 'truck_base_weight', 'total_weight']
        
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        project = project_service.create(data)
        
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Proyecto creado exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear proyecto: {str(e)}'
        }), 500


@project_bp.route('/<project_id>', methods=['PUT'])
def update_project(project_id):
    """Actualizar proyecto existente"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        project = project_service.update(project_id, data)
        
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Proyecto actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar proyecto: {str(e)}'
        }), 500


@project_bp.route('/<project_id>/equipment', methods=['POST'])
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
        validation = project_service.validate_equipment_placement(
            project_id, data['variant_id'], data['position_x'], data['position_y']
        )
        
        if not validation['valid']:
            return jsonify({
                'success': False,
                'message': validation['reason']
            }), 400
        
        project = project_service.add_equipment_to_project(project_id, data)
        
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Equipamiento agregado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al agregar equipamiento: {str(e)}'
        }), 500


@project_bp.route('/<project_id>/equipment/<equipment_id>', methods=['PUT'])
def update_equipment_position(project_id, equipment_id):
    """Actualizar posición de equipamiento en proyecto"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        # Validar nueva posición si se proporciona
        if 'x' in data and 'y' in data:
            # Obtener variant_id del equipamiento actual
            project = project_service.get_by_id(project_id)
            if project:
                equipment_item = next(
                    (eq for eq in project.equipment or [] if eq.get('id') == equipment_id), 
                    None
                )
                
                if equipment_item:
                    validation = project_service.validate_equipment_placement(
                        project_id, equipment_item['variant_id'], data['x'], data['y']
                    )
                    
                    if not validation['valid']:
                        return jsonify({
                            'success': False,
                            'message': validation['reason']
                        }), 400
        
        project = project_service.update_equipment_position(project_id, equipment_id, data)
        
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto o equipamiento no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Posición actualizada exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar posición: {str(e)}'
        }), 500


@project_bp.route('/<project_id>/equipment/<equipment_id>', methods=['DELETE'])
def remove_equipment_from_project(project_id, equipment_id):
    """Remover equipamiento de proyecto"""
    try:
        project = project_service.remove_equipment_from_project(project_id, equipment_id)
        
        if not project:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': project.to_dict(include_equipment=True),
            'message': 'Equipamiento removido exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al remover equipamiento: {str(e)}'
        }), 500


@project_bp.route('/<project_id>/validate-position', methods=['POST'])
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
        
        validation = project_service.validate_equipment_placement(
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

@budget_bp.route('/project/<project_id>', methods=['GET'])
def get_project_budget(project_id):
    """Obtener presupuesto de proyecto"""
    try:
        budget = budget_service.get_by_project_id(project_id)
        
        if not budget:
            return jsonify({
                'success': False,
                'message': 'Presupuesto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': budget.to_dict(),
            'message': 'Presupuesto obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener presupuesto: {str(e)}'
        }), 500


@budget_bp.route('/project/<project_id>/calculate', methods=['POST'])
def calculate_project_budget(project_id):
    """Calcular presupuesto automáticamente"""
    try:
        budget = budget_service.calculate_project_budget(project_id)
        
        if not budget:
            return jsonify({
                'success': False,
                'message': 'Proyecto no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': budget.to_dict(),
            'message': 'Presupuesto calculado exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al calcular presupuesto: {str(e)}'
        }), 500


@budget_bp.route('/project/<project_id>', methods=['POST'])
def create_or_update_budget(project_id):
    """Crear o actualizar presupuesto"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
        
        budget = budget_service.create_or_update_budget(project_id, data)
        
        return jsonify({
            'success': True,
            'data': budget.to_dict(),
            'message': 'Presupuesto actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar presupuesto: {str(e)}'
        }), 500


# ========== RUTAS DE MATERIALES ==========

@material_bp.route('/', methods=['GET'])
def get_all_materials():
    """Obtener todos los materiales"""
    try:
        materials = material_service.get_all_active()
        return jsonify({
            'success': True,
            'data': [material.to_dict() for material in materials],
            'message': 'Materiales obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener materiales: {str(e)}'
        }), 500


@material_bp.route('/category/<category>', methods=['GET'])
def get_materials_by_category(category):
    """Obtener materiales por categoría"""
    try:
        materials = material_service.get_by_category(category)
        return jsonify({
            'success': True,
            'data': [material.to_dict() for material in materials],
            'message': f'Materiales de categoría {category} obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener materiales: {str(e)}'
        }), 500
