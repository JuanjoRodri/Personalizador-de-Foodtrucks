"""
Rutas para gestión de Food Trucks
"""

from flask import Blueprint, request, jsonify
from src.models.foodtruck import FoodTruck
from src.config.database import db
from src.services.foodtruck_service import FoodTruckService

# Crear blueprint
foodtruck_bp = Blueprint('foodtrucks', __name__)

# Instanciar servicio
foodtruck_service = FoodTruckService()


@foodtruck_bp.route('/', methods=['GET'])
def get_all_foodtrucks():
    """
    Obtener todos los food trucks disponibles
    """
    try:
        foodtrucks = foodtruck_service.get_all_active()
        return jsonify({
            'success': True,
            'data': [ft.to_dict() for ft in foodtrucks],
            'message': 'Food trucks obtenidos exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener food trucks: {str(e)}'
        }), 500


@foodtruck_bp.route('/<int:foodtruck_id>', methods=['GET'])
def get_foodtruck_by_id(foodtruck_id):
    """
    Obtener un food truck específico por ID
    """
    try:
        foodtruck = foodtruck_service.get_by_id(foodtruck_id)
        if not foodtruck:
            return jsonify({
                'success': False,
                'message': 'Food truck no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': foodtruck.to_dict(),
            'message': 'Food truck obtenido exitosamente'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al obtener food truck: {str(e)}'
        }), 500


@foodtruck_bp.route('/', methods=['POST'])
def create_foodtruck():
    """
    Crear un nuevo food truck
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        # Validar campos requeridos
        required_fields = ['name', 'length', 'width', 'height']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido faltante: {field}'
                }), 400
        
        foodtruck = foodtruck_service.create(data)
        
        return jsonify({
            'success': True,
            'data': foodtruck.to_dict(),
            'message': 'Food truck creado exitosamente'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al crear food truck: {str(e)}'
        }), 500


@foodtruck_bp.route('/<int:foodtruck_id>', methods=['PUT'])
def update_foodtruck(foodtruck_id):
    """
    Actualizar un food truck existente
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No se proporcionaron datos'
            }), 400
            
        foodtruck = foodtruck_service.update(foodtruck_id, data)
        
        if not foodtruck:
            return jsonify({
                'success': False,
                'message': 'Food truck no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'data': foodtruck.to_dict(),
            'message': 'Food truck actualizado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al actualizar food truck: {str(e)}'
        }), 500


@foodtruck_bp.route('/<int:foodtruck_id>', methods=['DELETE'])
def delete_foodtruck(foodtruck_id):
    """
    Eliminar (desactivar) un food truck
    """
    try:
        success = foodtruck_service.delete(foodtruck_id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Food truck no encontrado'
            }), 404
            
        return jsonify({
            'success': True,
            'message': 'Food truck eliminado exitosamente'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error al eliminar food truck: {str(e)}'
        }), 500
