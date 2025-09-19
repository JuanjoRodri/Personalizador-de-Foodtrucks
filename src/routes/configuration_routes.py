"""
Rutas para gestión de Configuraciones de Food Trucks
"""

from flask import Blueprint, request, jsonify
from src.models.configuration import Configuration, ConfigurationItem
from src.config.database import db
from src.services.configuration_service import ConfigurationService

# Crear blueprint
configuration_bp = Blueprint('configurations', __name__)

# Instanciar servicio
configuration_service = ConfigurationService()


@configuration_bp.route('/', methods=['GET'])
def get_all_configurations():
    """
    Obtener todas las configuraciones
    Parámetros de query opcionales:
    - foodtruck_id: Filtrar por food truck
    - status: Filtrar por estado
    - client_name: Filtrar por nombre de cliente
    """
    try:
        foodtruck_id = request.args.get('foodtruck_id', type=int)
        status = request.args.get('status')
        client_name = request.args.get('client_name')
        
        configurations = configuration_service.get_all(
            foodtruck_id=foodtruck_id,
            status=status,
            client_name=client_name
        )
        
        return jsonify({
            'success': True,
            'data': [config.to_dict() for config in configurations],
            'message': 'Configuraciones obtenidas exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener configuraciones: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>', methods=['GET'])
def get_configuration_by_id(configuration_id):
    """
    Obtener una configuración específica por ID con todos sus items
    """
    try:
        configuration = configuration_service.get_by_id(configuration_id)
        if not configuration:
            return jsonify({
                'success': False,
                'message': 'Configuración no encontrada'
            }), 404
            
        return jsonify({
            'success': True,
            'data': configuration.to_dict(include_items=True),
            'message': 'Configuración obtenida exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener configuración: {str(e)}'
        }), 500


@configuration_bp.route('/', methods=['POST'])
def create_configuration():
    """
    Crear una nueva configuración
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        # Validar campos requeridos
        required_fields = ['name', 'foodtruck_id']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        configuration = configuration_service.create(data)
        
        return jsonify({
            'success': True,
            'data': configuration.to_dict(include_items=True),
            'message': 'Configuración creada exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear configuración: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>', methods=['PUT'])
def update_configuration(configuration_id):
    """
    Actualizar una configuración existente
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        configuration = configuration_service.update(configuration_id, data)
        
        if not configuration:
            return jsonify({
                'success': False,
                'message': 'Configuración no encontrada'
            }), 404
            
        return jsonify({
            'success': True,
            'data': configuration.to_dict(include_items=True),
            'message': 'Configuración actualizada exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar configuración: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>/items', methods=['POST'])
def add_equipment_to_configuration(configuration_id):
    """
    Añadir un equipamiento a una configuración
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        # Validar campos requeridos
        required_fields = ['equipment_id', 'position_x', 'position_y']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        item = configuration_service.add_equipment(configuration_id, data)
        
        if not item:
            return jsonify({
                'success': False,
                'message': 'Error al añadir equipamiento a la configuración'
            }), 400
            
        return jsonify({
            'success': True,
            'data': item.to_dict(),
            'message': 'Equipamiento añadido exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al añadir equipamiento: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>/items/<int:item_id>', methods=['PUT'])
def update_configuration_item(configuration_id, item_id):
    """
    Actualizar un item específico de una configuración
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        item = configuration_service.update_item(item_id, data)
        
        if not item:
            return jsonify({
                'success': False,
                'message': 'Item no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': item.to_dict(),
            'message': 'Item actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar item: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>/items/<int:item_id>', methods=['DELETE'])
def remove_equipment_from_configuration(configuration_id, item_id):
    """
    Remover un equipamiento de una configuración
    """
    try:
        success = configuration_service.remove_equipment(item_id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Item no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'message': 'Equipamiento removido exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al remover equipamiento: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>/calculate-costs', methods=['POST'])
def calculate_configuration_costs(configuration_id):
    """
    Calcular los costos totales de una configuración
    """
    try:
        total_cost = configuration_service.calculate_costs(configuration_id)
        
        if total_cost is None:
            return jsonify({
                'success': False,
                'message': 'Configuración no encontrada'
            }), 404
            
        return jsonify({
            'success': True,
            'data': {'total_cost': total_cost},
            'message': 'Costos calculados exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al calcular costos: {str(e)}'
        }), 500


@configuration_bp.route('/<int:configuration_id>', methods=['DELETE'])
def delete_configuration(configuration_id):
    """
    Eliminar una configuración
    """
    try:
        success = configuration_service.delete(configuration_id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Configuración no encontrada'
            }), 404
            
        return jsonify({
            'success': True,
            'message': 'Configuración eliminada exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar configuración: {str(e)}'
        }), 500
