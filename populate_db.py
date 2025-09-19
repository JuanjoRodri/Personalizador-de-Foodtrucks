"""
Script para poblar la base de datos con datos de ejemplo
"""

from app import create_app
from src.config.database import db
from src.models.foodtruck import FoodTruck
from src.models.equipment import Equipment, EquipmentCategory


def populate_database():
    """
    Poblar la base de datos con datos de ejemplo
    """
    app = create_app()
    
    with app.app_context():
        print("🗃️  Creando tablas de base de datos...")
        db.create_all()
        
        # Limpiar datos existentes
        print("🧹 Limpiando datos existentes...")
        db.session.query(Equipment).delete()
        db.session.query(EquipmentCategory).delete()
        db.session.query(FoodTruck).delete()
        db.session.commit()
        
        # Crear categorías de equipamiento
        print("📂 Creando categorías de equipamiento...")
        categories = [
            {
                'name': 'Cocina',
                'description': 'Equipamientos de cocción y preparación',
                'icon': 'kitchen',
                'color': '#e74c3c'
            },
            {
                'name': 'Refrigeración',
                'description': 'Neveras, congeladores y equipos de frío',
                'icon': 'fridge',
                'color': '#3498db'
            },
            {
                'name': 'Mobiliario',
                'description': 'Mesas, estanterías y mobiliario general',
                'icon': 'furniture',
                'color': '#95a5a6'
            },
            {
                'name': 'Servicio',
                'description': 'Equipos de servicio al cliente',
                'icon': 'service',
                'color': '#f39c12'
            },
            {
                'name': 'Limpieza',
                'description': 'Fregaderos y equipos de limpieza',
                'icon': 'cleaning',
                'color': '#27ae60'
            }
        ]
        
        category_objects = {}
        for cat_data in categories:
            category = EquipmentCategory(**cat_data)
            db.session.add(category)
            db.session.flush()  # Para obtener el ID
            category_objects[cat_data['name']] = category
        
        # Crear food trucks de ejemplo
        print("🚚 Creando food trucks de ejemplo...")
        foodtrucks = [
            {
                'name': 'Compact Pro',
                'description': 'Food truck compacto ideal para comenzar',
                'length': 4.5,
                'width': 2.2,
                'height': 2.8,
                'color_primary': '#ffffff',
                'color_secondary': '#2c3e50'
            },
            {
                'name': 'Standard Plus',
                'description': 'Food truck estándar con buen espacio',
                'length': 6.0,
                'width': 2.5,
                'height': 3.0,
                'color_primary': '#ecf0f1',
                'color_secondary': '#3498db'
            },
            {
                'name': 'Premium XL',
                'description': 'Food truck grande para operaciones extensas',
                'length': 8.0,
                'width': 2.8,
                'height': 3.2,
                'color_primary': '#f8f9fa',
                'color_secondary': '#e74c3c'
            }
        ]
        
        for ft_data in foodtrucks:
            foodtruck = FoodTruck(**ft_data)
            db.session.add(foodtruck)
        
        # Crear equipamientos de ejemplo
        print("⚙️  Creando equipamientos de ejemplo...")
        equipment_list = [
            # Cocina
            {
                'name': 'Plancha Industrial',
                'description': 'Plancha de acero inoxidable para cocción rápida',
                'category': 'Cocina',
                'width': 0.8,
                'height': 0.9,
                'depth': 0.6,
                'weight': 45.0,
                'power_consumption': 3500,
                'voltage': '220V',
                'price': 1200.00,
                'brand': 'ChefMaster',
                'requires_ventilation': True
            },
            {
                'name': 'Freidora Doble',
                'description': 'Freidora industrial de doble cubeta',
                'category': 'Cocina',
                'width': 0.6,
                'height': 0.8,
                'depth': 0.7,
                'weight': 38.0,
                'power_consumption': 4000,
                'voltage': '220V',
                'price': 1800.00,
                'brand': 'FryTech',
                'requires_ventilation': True
            },
            {
                'name': 'Horno Convección',
                'description': 'Horno de convección compacto',
                'category': 'Cocina',
                'width': 0.7,
                'height': 0.6,
                'depth': 0.8,
                'weight': 55.0,
                'power_consumption': 2800,
                'voltage': '220V',
                'price': 2200.00,
                'brand': 'BakeMax'
            },
            {
                'name': 'Cocina a Gas 4 Fuegos',
                'description': 'Cocina industrial de 4 fuegos con gas',
                'category': 'Cocina',
                'width': 0.8,
                'height': 0.9,
                'depth': 0.8,
                'weight': 65.0,
                'has_gas_connection': True,
                'price': 1500.00,
                'brand': 'GasPro',
                'requires_ventilation': True
            },
            
            # Refrigeración
            {
                'name': 'Nevera Vertical',
                'description': 'Nevera vertical de acero inoxidable',
                'category': 'Refrigeración',
                'width': 0.6,
                'height': 1.8,
                'depth': 0.7,
                'weight': 85.0,
                'power_consumption': 350,
                'voltage': '220V',
                'price': 1400.00,
                'brand': 'ColdTech'
            },
            {
                'name': 'Congelador Horizontal',
                'description': 'Congelador horizontal de gran capacidad',
                'category': 'Refrigeración',
                'width': 1.2,
                'height': 0.9,
                'depth': 0.7,
                'weight': 95.0,
                'power_consumption': 450,
                'voltage': '220V',
                'price': 1600.00,
                'brand': 'FreezeMax'
            },
            {
                'name': 'Vitrina Refrigerada',
                'description': 'Vitrina para exposición de productos fríos',
                'category': 'Refrigeración',
                'width': 1.0,
                'height': 1.2,
                'depth': 0.6,
                'weight': 70.0,
                'power_consumption': 280,
                'voltage': '220V',
                'price': 1800.00,
                'brand': 'DisplayCool'
            },
            
            # Mobiliario
            {
                'name': 'Mesa de Trabajo',
                'description': 'Mesa de trabajo de acero inoxidable',
                'category': 'Mobiliario',
                'width': 1.2,
                'height': 0.9,
                'depth': 0.6,
                'weight': 35.0,
                'price': 450.00,
                'brand': 'WorkStation'
            },
            {
                'name': 'Estantería 4 Niveles',
                'description': 'Estantería de acero inoxidable con 4 niveles',
                'category': 'Mobiliario',
                'width': 0.5,
                'height': 1.8,
                'depth': 0.4,
                'weight': 25.0,
                'price': 280.00,
                'brand': 'ShelfPro',
                'can_stack': True
            },
            {
                'name': 'Armario de Almacenaje',
                'description': 'Armario con puertas para almacenamiento',
                'category': 'Mobiliario',
                'width': 0.8,
                'height': 1.8,
                'depth': 0.5,
                'weight': 45.0,
                'price': 380.00,
                'brand': 'StorageMax'
            },
            
            # Servicio
            {
                'name': 'Caja Registradora',
                'description': 'Sistema de punto de venta táctil',
                'category': 'Servicio',
                'width': 0.4,
                'height': 0.3,
                'depth': 0.4,
                'weight': 5.0,
                'power_consumption': 150,
                'voltage': '220V',
                'price': 800.00,
                'brand': 'POStech'
            },
            {
                'name': 'Mostrador de Servicio',
                'description': 'Mostrador para atención al cliente',
                'category': 'Servicio',
                'width': 1.5,
                'height': 1.1,
                'depth': 0.6,
                'weight': 60.0,
                'price': 650.00,
                'brand': 'ServiceDesk'
            },
            {
                'name': 'Cafetera Profesional',
                'description': 'Máquina de café espresso profesional',
                'category': 'Servicio',
                'width': 0.6,
                'height': 0.5,
                'depth': 0.5,
                'weight': 25.0,
                'power_consumption': 1500,
                'voltage': '220V',
                'has_water_connection': True,
                'price': 2500.00,
                'brand': 'CoffeePro'
            },
            
            # Limpieza
            {
                'name': 'Fregadero Doble',
                'description': 'Fregadero de acero inoxidable con dos cubetas',
                'category': 'Limpieza',
                'width': 1.2,
                'height': 0.9,
                'depth': 0.6,
                'weight': 40.0,
                'has_water_connection': True,
                'price': 480.00,
                'brand': 'CleanTech'
            },
            {
                'name': 'Lavavajillas Industrial',
                'description': 'Lavavajillas de alta capacidad',
                'category': 'Limpieza',
                'width': 0.6,
                'height': 1.4,
                'depth': 0.6,
                'weight': 75.0,
                'power_consumption': 3200,
                'voltage': '220V',
                'has_water_connection': True,
                'price': 3200.00,
                'brand': 'WashMax'
            }
        ]
        
        for eq_data in equipment_list:
            category_name = eq_data.pop('category')
            category = category_objects[category_name]
            
            equipment = Equipment(
                category_id=category.id,
                **eq_data
            )
            db.session.add(equipment)
        
        # Confirmar cambios
        print("💾 Guardando datos en la base de datos...")
        db.session.commit()
        
        # Mostrar resumen
        print("\n✅ Base de datos poblada exitosamente!")
        print(f"📂 Categorías creadas: {len(categories)}")
        print(f"🚚 Food trucks creados: {len(foodtrucks)}")
        print(f"⚙️  Equipamientos creados: {len(equipment_list)}")
        print("\n🌐 Puedes iniciar la aplicación ejecutando: python app.py")


if __name__ == '__main__':
    populate_database()
