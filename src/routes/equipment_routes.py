"""
Rutas para gestión de Equipamientos
"""

from flask import Blueprint, request, jsonify
from src.models.equipment import Equipment, EquipmentCategory
from src.config.database import db
from src.services.equipment_service import EquipmentService

# Crear blueprint
equipment_bp = Blueprint('equipment', __name__)

# Instanciar servicio
equipment_service = EquipmentService()


@equipment_bp.route('/categories', methods=['GET'])
def get_all_categories():
    """
    Obtener todas las categorías de equipamientos
    """
    try:
        categories = equipment_service.get_all_categories()
        return jsonify({
            'success': True,
            'data': [cat.to_dict() for cat in categories],
            'message': 'Categorías obtenidas exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener categorías: {str(e)}'
        }), 500


@equipment_bp.route('/', methods=['GET'])
def get_all_equipment():
    """
    Obtener todos los equipamientos disponibles
    Parámetros de query opcionales:
    - category_id: Filtrar por categoría
    - active_only: Solo equipamientos activos (default: True)
    """
    try:
        category_id = request.args.get('category_id', type=int)
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        equipment = equipment_service.get_all(category_id=category_id, active_only=active_only)
        
        return jsonify({
            'success': True,
            'data': [eq.to_dict() for eq in equipment],
            'message': 'Equipamientos obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener equipamientos: {str(e)}'
        }), 500


@equipment_bp.route('/<int:equipment_id>', methods=['GET'])
def get_equipment_by_id(equipment_id):
    """
    Obtener un equipamiento específico por ID
    """
    try:
        equipment = equipment_service.get_by_id(equipment_id)
        if not equipment:
            return jsonify({
                'success': False,
                'message': 'Equipamiento no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': equipment.to_dict(),
            'message': 'Equipamiento obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener equipamiento: {str(e)}'
        }), 500


@equipment_bp.route('/search', methods=['GET'])
def search_equipment():
    """
    Buscar equipamientos por nombre o descripción
    Parámetros de query:
    - q: Término de búsqueda
    - category_id: Filtrar por categoría (opcional)
    """
    try:
        search_term = request.args.get('q', '').strip()
        category_id = request.args.get('category_id', type=int)
        
        if not search_term:
            return jsonify({
                'success': False,
                'message': 'Término de búsqueda requerido'
            }), 400
            
        equipment = equipment_service.search(search_term, category_id=category_id)
        
        return jsonify({
            'success': True,
            'data': [eq.to_dict() for eq in equipment],
            'message': f'Se encontraron {len(equipment)} equipamientos'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en la búsqueda: {str(e)}'
        }), 500


@equipment_bp.route('/', methods=['POST'])
def create_equipment():
    """
    Crear un nuevo equipamiento
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        # Validar campos requeridos
        required_fields = ['name', 'category_id', 'width', 'height', 'depth']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        equipment = equipment_service.create(data)
        
        return jsonify({
            'success': True,
            'data': equipment.to_dict(),
            'message': 'Equipamiento creado exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear equipamiento: {str(e)}'
        }), 500


@equipment_bp.route('/<int:equipment_id>', methods=['PUT'])
def update_equipment(equipment_id):
    """
    Actualizar un equipamiento existente
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        equipment = equipment_service.update(equipment_id, data)
        
        if not equipment:
            return jsonify({
                'success': False,
                'message': 'Equipamiento no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': equipment.to_dict(),
            'message': 'Equipamiento actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar equipamiento: {str(e)}'
        }), 500


@equipment_bp.route('/<int:equipment_id>', methods=['DELETE'])
def delete_equipment(equipment_id):
    """
    Eliminar (desactivar) un equipamiento
    """
    try:
        success = equipment_service.delete(equipment_id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Equipamiento no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'message': 'Equipamiento eliminado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar equipamiento: {str(e)}'
        }), 500
