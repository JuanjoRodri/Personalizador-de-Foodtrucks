#!/usr/bin/env python
"""
Script para probar los endpoints de la API integrada con Supabase
"""

import requests
import json
import time

def test_api_endpoints():
    """Probar endpoints de la API"""
    
    base_url = "http://localhost:5000/api"
    
    print("🧪 Probando endpoints de la API integrada con Supabase...")
    print("=" * 60)
    
    # Esperar a que el servidor esté listo
    print("⏳ Esperando a que el servidor esté listo...")
    time.sleep(3)
    
    try:
        # Test 1: Obtener modelos de camiones
        print("\n📊 1. Probando GET /api/trucks/")
        response = requests.get(f"{base_url}/trucks/")
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                trucks = data['data']
                print(f"   ✅ {len(trucks)} modelos de camiones encontrados")
                for truck in trucks[:3]:  # Mostrar primeros 3
                    dims = truck['dimensions']
                    print(f"   - {truck['name']}: {dims['length']}m x {dims['width']}m")
            else:
                print(f"   ❌ Error: {data['message']}")
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        # Test 2: Obtener tipos de equipamiento
        print("\n⚙️  2. Probando GET /api/equipment/types")
        response = requests.get(f"{base_url}/equipment/types")
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                types = data['data']
                print(f"   ✅ {len(types)} tipos de equipamiento encontrados")
                for eq_type in types[:3]:  # Mostrar primeros 3
                    print(f"   - {eq_type['emoji']} {eq_type['name']}")
            else:
                print(f"   ❌ Error: {data['message']}")
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        # Test 3: Obtener variantes de equipamiento
        print("\n🔧 3. Probando GET /api/equipment/variants")
        response = requests.get(f"{base_url}/equipment/variants")
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                variants = data['data']
                print(f"   ✅ {len(variants)} variantes encontradas")
                for variant in variants[:3]:  # Mostrar primeras 3
                    dims = variant['dimensions']
                    print(f"   - {variant['name']}: {dims['width']}m x {dims['height']}m")
            else:
                print(f"   ❌ Error: {data['message']}")
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        # Test 4: Obtener proyectos
        print("\n📋 4. Probando GET /api/projects/")
        response = requests.get(f"{base_url}/projects/")
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                projects = data['data']
                print(f"   ✅ {len(projects)} proyectos encontrados")
                for project in projects[:2]:  # Mostrar primeros 2
                    print(f"   - Cliente: {project['client_name']}, Modelo: {project['truck_model']}")
            else:
                print(f"   ❌ Error: {data['message']}")
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        # Test 5: Crear un proyecto de prueba
        print("\n🆕 5. Probando POST /api/projects/ (crear proyecto)")
        
        new_project_data = {
            "client_name": "Cliente Prueba API",
            "description": "Proyecto creado desde el test de API",
            "truck_model": "remolque_5x2_2ejes"  # Usar un modelo que existe
        }
        
        response = requests.post(f"{base_url}/projects/", json=new_project_data)
        
        if response.status_code == 201:
            data = response.json()
            if data['success']:
                project = data['data']
                print(f"   ✅ Proyecto creado: {project['id']}")
                print(f"   - Cliente: {project['client_name']}")
                print(f"   - Camión: {project['truck_length']}m x {project['truck_width']}m")
                
                # Guardar ID para tests posteriores
                test_project_id = project['id']
                
                # Test 6: Obtener proyecto específico
                print(f"\n🔍 6. Probando GET /api/projects/{test_project_id}")
                response = requests.get(f"{base_url}/projects/{test_project_id}")
                
                if response.status_code == 200:
                    data = response.json()
                    if data['success']:
                        project = data['data']
                        print(f"   ✅ Proyecto obtenido: {project['client_name']}")
                        print(f"   - Equipamientos: {len(project.get('equipment', []))}")
                    else:
                        print(f"   ❌ Error: {data['message']}")
                else:
                    print(f"   ❌ HTTP {response.status_code}: {response.text}")
                
            else:
                print(f"   ❌ Error: {data['message']}")
        else:
            print(f"   ❌ HTTP {response.status_code}: {response.text}")
        
        print("\n🎉 ¡Pruebas de API completadas!")
        print("\n🌐 La aplicación está funcionando en: http://localhost:5000")
        print("📱 Abre tu navegador para ver la interfaz visual")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ No se pudo conectar al servidor")
        print("💡 Asegúrate de que la aplicación esté ejecutándose en http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    test_api_endpoints()
