"""
Validadores y utilidades para la aplicación
"""

from typing import Dict, Any, List, Optional
import re


class ValidationError(Exception):
    """Excepción para errores de validación"""
    pass


def validate_email(email: str) -> bool:
    """
    Validar formato de email
    
    Args:
        email (str): Email a validar
        
    Returns:
        bool: True si es válido
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_dimensions(dimensions: Dict[str, float]) -> bool:
    """
    Validar dimensiones de equipamiento o food truck
    
    Args:
        dimensions (Dict[str, float]): Diccionario con dimensiones
        
    Returns:
        bool: True si son válidas
        
    Raises:
        ValidationError: Si las dimensiones son inválidas
    """
    required_fields = ['width', 'height', 'depth']
    
    for field in required_fields:
        if field not in dimensions:
            raise ValidationError(f"Campo requerido: {field}")
        
        if not isinstance(dimensions[field], (int, float)):
            raise ValidationError(f"{field} debe ser un número")
        
        if dimensions[field] <= 0:
            raise ValidationError(f"{field} debe ser mayor que 0")
        
        if dimensions[field] > 50:  # Límite máximo razonable en metros
            raise ValidationError(f"{field} excede el límite máximo (50m)")
    
    return True


def validate_position(position: Dict[str, float], foodtruck_dimensions: Dict[str, float], 
                     equipment_dimensions: Dict[str, float]) -> bool:
    """
    Validar posición de equipamiento en food truck
    
    Args:
        position (Dict[str, float]): Posición del equipamiento
        foodtruck_dimensions (Dict[str, float]): Dimensiones del food truck
        equipment_dimensions (Dict[str, float]): Dimensiones del equipamiento
        
    Returns:
        bool: True si la posición es válida
        
    Raises:
        ValidationError: Si la posición es inválida
    """
    if 'x' not in position or 'y' not in position:
        raise ValidationError("Posición debe incluir coordenadas x e y")
    
    x, y = position['x'], position['y']
    
    # Validar que las coordenadas sean números
    if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
        raise ValidationError("Las coordenadas deben ser números")
    
    # Validar que no sean negativas
    if x < 0 or y < 0:
        raise ValidationError("Las coordenadas no pueden ser negativas")
    
    # Validar que el equipamiento quepa en el food truck
    ft_length = foodtruck_dimensions.get('length', 0)
    ft_width = foodtruck_dimensions.get('width', 0)
    eq_width = equipment_dimensions.get('width', 0)
    eq_depth = equipment_dimensions.get('depth', 0)
    
    if x + eq_width > ft_length:
        raise ValidationError("El equipamiento excede la longitud del food truck")
    
    if y + eq_depth > ft_width:
        raise ValidationError("El equipamiento excede el ancho del food truck")
    
    return True


def validate_price(price: Optional[float]) -> bool:
    """
    Validar precio
    
    Args:
        price (Optional[float]): Precio a validar
        
    Returns:
        bool: True si es válido
        
    Raises:
        ValidationError: Si el precio es inválido
    """
    if price is None:
        return True  # Precio opcional
    
    if not isinstance(price, (int, float)):
        raise ValidationError("El precio debe ser un número")
    
    if price < 0:
        raise ValidationError("El precio no puede ser negativo")
    
    if price > 1000000:  # Límite máximo razonable
        raise ValidationError("El precio excede el límite máximo")
    
    return True


def validate_power_consumption(power: Optional[float]) -> bool:
    """
    Validar consumo eléctrico
    
    Args:
        power (Optional[float]): Consumo en watts
        
    Returns:
        bool: True si es válido
        
    Raises:
        ValidationError: Si el consumo es inválido
    """
    if power is None:
        return True  # Consumo opcional
    
    if not isinstance(power, (int, float)):
        raise ValidationError("El consumo eléctrico debe ser un número")
    
    if power < 0:
        raise ValidationError("El consumo eléctrico no puede ser negativo")
    
    if power > 50000:  # Límite máximo razonable en watts
        raise ValidationError("El consumo eléctrico excede el límite máximo")
    
    return True


def validate_rotation(rotation: float) -> bool:
    """
    Validar rotación en grados
    
    Args:
        rotation (float): Rotación en grados
        
    Returns:
        bool: True si es válida
        
    Raises:
        ValidationError: Si la rotación es inválida
    """
    if not isinstance(rotation, (int, float)):
        raise ValidationError("La rotación debe ser un número")
    
    # Normalizar a rango 0-360
    rotation = rotation % 360
    
    return True


def sanitize_string(text: str, max_length: int = 255) -> str:
    """
    Sanitizar texto de entrada
    
    Args:
        text (str): Texto a sanitizar
        max_length (int): Longitud máxima
        
    Returns:
        str: Texto sanitizado
    """
    if not isinstance(text, str):
        text = str(text)
    
    # Eliminar espacios extra
    text = text.strip()
    
    # Limitar longitud
    if len(text) > max_length:
        text = text[:max_length]
    
    return text


def validate_foodtruck_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validar datos completos de food truck
    
    Args:
        data (Dict[str, Any]): Datos del food truck
        
    Returns:
        Dict[str, Any]: Datos validados y sanitizados
        
    Raises:
        ValidationError: Si los datos son inválidos
    """
    validated_data = {}
    
    # Campos requeridos
    required_fields = ['name', 'length', 'width', 'height']
    for field in required_fields:
        if field not in data:
            raise ValidationError(f"Campo requerido: {field}")
    
    # Validar nombre
    validated_data['name'] = sanitize_string(data['name'], 100)
    if not validated_data['name']:
        raise ValidationError("El nombre es requerido")
    
    # Validar dimensiones
    dimensions = {
        'width': data['width'],
        'height': data['height'], 
        'depth': data['length']  # Mapear length a depth para validación
    }
    validate_dimensions(dimensions)
    
    validated_data['length'] = float(data['length'])
    validated_data['width'] = float(data['width'])
    validated_data['height'] = float(data['height'])
    
    # Campos opcionales
    if 'description' in data:
        validated_data['description'] = sanitize_string(data['description'], 500)
    
    if 'color_primary' in data:
        color = data['color_primary']
        if color and not re.match(r'^#[0-9A-Fa-f]{6}$', color):
            raise ValidationError("Color primario debe ser formato hex válido (#RRGGBB)")
        validated_data['color_primary'] = color
    
    if 'color_secondary' in data:
        color = data['color_secondary']
        if color and not re.match(r'^#[0-9A-Fa-f]{6}$', color):
            raise ValidationError("Color secundario debe ser formato hex válido (#RRGGBB)")
        validated_data['color_secondary'] = color
    
    return validated_data


def validate_equipment_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validar datos completos de equipamiento
    
    Args:
        data (Dict[str, Any]): Datos del equipamiento
        
    Returns:
        Dict[str, Any]: Datos validados y sanitizados
        
    Raises:
        ValidationError: Si los datos son inválidos
    """
    validated_data = {}
    
    # Campos requeridos
    required_fields = ['name', 'category_id', 'width', 'height', 'depth']
    for field in required_fields:
        if field not in data:
            raise ValidationError(f"Campo requerido: {field}")
    
    # Validar nombre
    validated_data['name'] = sanitize_string(data['name'], 100)
    if not validated_data['name']:
        raise ValidationError("El nombre es requerido")
    
    # Validar categoría
    if not isinstance(data['category_id'], int) or data['category_id'] <= 0:
        raise ValidationError("ID de categoría inválido")
    validated_data['category_id'] = data['category_id']
    
    # Validar dimensiones
    dimensions = {
        'width': data['width'],
        'height': data['height'],
        'depth': data['depth']
    }
    validate_dimensions(dimensions)
    
    validated_data['width'] = float(data['width'])
    validated_data['height'] = float(data['height'])
    validated_data['depth'] = float(data['depth'])
    
    # Campos opcionales con validación
    if 'price' in data:
        validate_price(data['price'])
        validated_data['price'] = float(data['price']) if data['price'] else None
    
    if 'power_consumption' in data:
        validate_power_consumption(data['power_consumption'])
        validated_data['power_consumption'] = float(data['power_consumption']) if data['power_consumption'] else None
    
    if 'weight' in data and data['weight']:
        if not isinstance(data['weight'], (int, float)) or data['weight'] < 0:
            raise ValidationError("El peso debe ser un número positivo")
        validated_data['weight'] = float(data['weight'])
    
    # Campos de texto opcionales
    text_fields = ['description', 'brand', 'model', 'voltage']
    for field in text_fields:
        if field in data and data[field]:
            validated_data[field] = sanitize_string(data[field])
    
    # Campos booleanos
    bool_fields = ['has_water_connection', 'has_gas_connection', 'requires_ventilation', 'can_stack']
    for field in bool_fields:
        if field in data:
            validated_data[field] = bool(data[field])
    
    # Validar clearance mínimo
    if 'min_clearance' in data:
        clearance = data['min_clearance']
        if clearance is not None:
            if not isinstance(clearance, (int, float)) or clearance < 0:
                raise ValidationError("El clearance mínimo debe ser un número positivo")
            validated_data['min_clearance'] = float(clearance)
    
    return validated_data


def check_equipment_compatibility(equipment_dimensions: Dict[str, float], 
                                foodtruck_dimensions: Dict[str, float]) -> Dict[str, Any]:
    """
    Verificar compatibilidad de equipamiento con food truck
    
    Args:
        equipment_dimensions (Dict[str, float]): Dimensiones del equipamiento
        foodtruck_dimensions (Dict[str, float]): Dimensiones del food truck
        
    Returns:
        Dict[str, Any]: Resultado de compatibilidad
    """
    result = {
        'compatible': True,
        'warnings': [],
        'errors': []
    }
    
    eq_width = equipment_dimensions.get('width', 0)
    eq_height = equipment_dimensions.get('height', 0)
    eq_depth = equipment_dimensions.get('depth', 0)
    
    ft_length = foodtruck_dimensions.get('length', 0)
    ft_width = foodtruck_dimensions.get('width', 0)
    ft_height = foodtruck_dimensions.get('height', 0)
    
    # Verificar si cabe físicamente
    if eq_width > ft_length:
        result['compatible'] = False
        result['errors'].append(f"Equipamiento demasiado ancho ({eq_width}m > {ft_length}m)")
    
    if eq_depth > ft_width:
        result['compatible'] = False
        result['errors'].append(f"Equipamiento demasiado profundo ({eq_depth}m > {ft_width}m)")
    
    if eq_height > ft_height:
        result['compatible'] = False
        result['errors'].append(f"Equipamiento demasiado alto ({eq_height}m > {ft_height}m)")
    
    # Advertencias de espacio
    space_ratio_width = eq_width / ft_length if ft_length > 0 else 1
    space_ratio_depth = eq_depth / ft_width if ft_width > 0 else 1
    
    if space_ratio_width > 0.8:
        result['warnings'].append("El equipamiento ocupa más del 80% del ancho del food truck")
    
    if space_ratio_depth > 0.8:
        result['warnings'].append("El equipamiento ocupa más del 80% de la profundidad del food truck")
    
    return result
