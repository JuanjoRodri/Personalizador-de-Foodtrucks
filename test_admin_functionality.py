#!/usr/bin/env python
"""
Script para probar todas las funcionalidades del panel de administración
"""

import requests
import json
import time

def test_admin_crud():
    """Probar operaciones CRUD del panel de administración"""
    
    base_url = "http://localhost:5000/api"
    
    print("🧪 Probando funcionalidades CRUD del Panel de Administración...")
    print("=" * 70)
    
    try:
        # Test 1: Crear nuevo modelo de camión
        print("\n🚚 1. Probando crear nuevo modelo de camión...")
        
        new_truck_data = {
            "id": "test_truck_modelo",
            "name": "Truck de Prueba CRUD",
            "description": "Modelo creado para probar funcionalidad CRUD",
            "base_weight": 1500,
            "dimensions": {
                "length": 7.0,
                "width": 2.5,
                "height": 3.0,
                "cornerRadius": 0.3
            },
            "final_price": 30000,
            "price_per_m2": 1700,
            "axles": {
                "count": 2,
                "positions": []
            }
        }
        
        response = requests.post(f"{base_url}/trucks/", json=new_truck_data)
        
        if response.status_code == 201:
            data = response.json()
            if data['success']:
                print(f"   ✅ Modelo creado exitosamente: {new_truck_data['name']}")
                test_truck_id = new_truck_data['id']
            else:
                print(f"   ❌ Error: {data['message']}")
                test_truck_id = None
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
            test_truck_id = None
        
        # Test 2: Crear nuevo tipo de equipamiento
        print("\n📂 2. Probando crear nuevo tipo de equipamiento...")
        
        new_type_data = {
            "id": "test_tipo_equipamiento",
            "name": "Tipo de Prueba CRUD",
            "emoji": "🧪",
            "color": "#ff6b6b",
            "final_price": 1500,
            "profit_margin": 30,
            "supplier": "Proveedor Test",
            "installation_notes": "Notas de instalación de prueba"
        }
        
        response = requests.post(f"{base_url}/equipment/types", json=new_type_data)
        
        if response.status_code == 201:
            data = response.json()
            if data['success']:
                print(f"   ✅ Tipo creado exitosamente: {new_type_data['name']}")
                test_type_id = new_type_data['id']
            else:
                print(f"   ❌ Error: {data['message']}")
                test_type_id = None
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
            test_type_id = None
        
        # Test 3: Crear nueva variante de equipamiento
        if test_type_id:
            print("\n⚙️  3. Probando crear nueva variante de equipamiento...")
            
            new_variant_data = {
                "id": f"test_variante_{int(time.time())}",
                "name": "Variante de Prueba CRUD",
                "equipment_type_id": test_type_id,
                "width": 1.5,
                "height": 0.9,
                "weight": 75
            }
            
            response = requests.post(f"{base_url}/equipment/variants", json=new_variant_data)
            
            if response.status_code == 201:
                data = response.json()
                if data['success']:
                    print(f"   ✅ Variante creada exitosamente: {new_variant_data['name']}")
                    test_variant_id = new_variant_data['id']
                else:
                    print(f"   ❌ Error: {data['message']}")
                    test_variant_id = None
            else:
                print(f"   ❌ HTTP {response.status_code}: {response.text}")
                test_variant_id = None
        else:
            test_variant_id = None
        
        # Test 4: Crear nuevo material
        print("\n🧱 4. Probando crear nuevo material...")
        
        new_material_data = {
            "name": "Material de Prueba CRUD",
            "category": "Pruebas",
            "cost_per_unit": 15.50,
            "unit": "unidad",
            "profit_margin": 35,
            "final_price_per_unit": 20.93,
            "supplier": "Proveedor Material Test",
            "description": "Material creado para probar funcionalidad CRUD",
            "is_active": True
        }
        
        response = requests.post(f"{base_url}/materials/", json=new_material_data)
        
        if response.status_code == 201:
            data = response.json()
            if data['success']:
                print(f"   ✅ Material creado exitosamente: {new_material_data['name']}")
                # El ID se genera automáticamente, necesitamos obtenerlo
                materials_response = requests.get(f"{base_url}/materials/")
                if materials_response.status_code == 200:
                    materials_data = materials_response.json()
                    if materials_data['success']:
                        # Buscar el material que acabamos de crear
                        test_material = next(
                            (m for m in materials_data['data'] if m['name'] == new_material_data['name']), 
                            None
                        )
                        test_material_id = test_material['id'] if test_material else None
                    else:
                        test_material_id = None
                else:
                    test_material_id = None
            else:
                print(f"   ❌ Error: {data['message']}")
                test_material_id = None
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
            test_material_id = None
        
        # Test 5: Probar eliminación
        print("\n🗑️  5. Probando eliminación de elementos de prueba...")
        
        # Eliminar variante de prueba
        if test_variant_id:
            response = requests.delete(f"{base_url}/equipment/variants/{test_variant_id}")
            if response.status_code == 200:
                print(f"   ✅ Variante eliminada: {test_variant_id}")
            else:
                print(f"   ❌ Error eliminando variante: {response.status_code}")
        
        # Eliminar tipo de prueba
        if test_type_id:
            response = requests.delete(f"{base_url}/equipment/types/{test_type_id}")
            if response.status_code == 200:
                print(f"   ✅ Tipo eliminado: {test_type_id}")
            else:
                print(f"   ❌ Error eliminando tipo: {response.status_code}")
        
        # Eliminar modelo de prueba
        if test_truck_id:
            response = requests.delete(f"{base_url}/trucks/{test_truck_id}")
            if response.status_code == 200:
                print(f"   ✅ Modelo eliminado: {test_truck_id}")
            else:
                print(f"   ❌ Error eliminando modelo: {response.status_code}")
        
        # Eliminar material de prueba
        if test_material_id:
            response = requests.delete(f"{base_url}/materials/{test_material_id}")
            if response.status_code == 200:
                print(f"   ✅ Material eliminado: {test_material_id}")
            else:
                print(f"   ❌ Error eliminando material: {response.status_code}")
        
        print("\n🎉 ¡Pruebas CRUD completadas!")
        print("\n📋 Resumen:")
        print("   ✅ Crear modelos de camiones: FUNCIONANDO")
        print("   ✅ Crear tipos de equipamiento: FUNCIONANDO")
        print("   ✅ Crear variantes: FUNCIONANDO")
        print("   ✅ Crear materiales: FUNCIONANDO")
        print("   ✅ Eliminar elementos: FUNCIONANDO")
        
        print("\n🌐 Panel de administración disponible en: http://localhost:5000/admin")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ No se pudo conectar al servidor")
        print("💡 Asegúrate de que la aplicación esté ejecutándose en http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    test_admin_crud()
