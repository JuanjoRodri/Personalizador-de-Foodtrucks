#!/usr/bin/env python
"""
Script para probar la conexión a Supabase usando la API REST
"""

import requests

def test_supabase_api():
    """Probar conexión usando la API REST de Supabase"""
    
    SUPABASE_URL = 'https://pxnxrtngzwkgnncbxloz.supabase.co'
    SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB4bnhydG5nendrZ25uY2J4bG96Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwOTc5MDUsImV4cCI6MjA3MzY3MzkwNX0.-7aWS2vNLFG2o0OVy47hR7KNmeZY_mhr_VTqurBLsBQ'
    
    headers = {
        'apikey': SUPABASE_KEY,
        'Authorization': f'Bearer {SUPABASE_KEY}',
        'Content-Type': 'application/json'
    }
    
    try:
        print("🔍 Probando conexión a Supabase API REST...")
        
        # Probar obtener modelos de camiones
        print("\n📊 Obteniendo modelos de camiones...")
        response = requests.get(f"{SUPABASE_URL}/rest/v1/truck_models?limit=5", headers=headers)
        
        if response.status_code == 200:
            truck_models = response.json()
            print(f"✅ Modelos de camiones encontrados: {len(truck_models)}")
            
            for truck in truck_models:
                print(f"  - {truck.get('name', 'Sin nombre')}: {truck.get('dimensions', {})}")
        else:
            print(f"❌ Error obteniendo modelos de camiones: {response.status_code}")
            print(f"   Respuesta: {response.text}")
        
        # Probar obtener tipos de equipamiento
        print("\n⚙️  Obteniendo tipos de equipamiento...")
        response = requests.get(f"{SUPABASE_URL}/rest/v1/equipment_types?limit=5", headers=headers)
        
        if response.status_code == 200:
            equipment_types = response.json()
            print(f"✅ Tipos de equipamiento encontrados: {len(equipment_types)}")
            
            for eq_type in equipment_types:
                emoji = eq_type.get('emoji', '⚙️')
                name = eq_type.get('name', 'Sin nombre')
                print(f"  - {emoji} {name}")
        else:
            print(f"❌ Error obteniendo tipos de equipamiento: {response.status_code}")
            print(f"   Respuesta: {response.text}")
        
        # Probar obtener variantes de equipamiento
        print("\n🔧 Obteniendo variantes de equipamiento...")
        response = requests.get(f"{SUPABASE_URL}/rest/v1/equipment_variants?limit=5", headers=headers)
        
        if response.status_code == 200:
            variants = response.json()
            print(f"✅ Variantes encontradas: {len(variants)}")
            
            for variant in variants:
                name = variant.get('name', 'Sin nombre')
                width = variant.get('width', 0)
                height = variant.get('height', 0)
                print(f"  - {name}: {width}m x {height}m")
        else:
            print(f"❌ Error obteniendo variantes: {response.status_code}")
            print(f"   Respuesta: {response.text}")
        
        # Probar obtener proyectos
        print("\n📋 Obteniendo proyectos...")
        response = requests.get(f"{SUPABASE_URL}/rest/v1/projects?limit=3", headers=headers)
        
        if response.status_code == 200:
            projects = response.json()
            print(f"✅ Proyectos encontrados: {len(projects)}")
            
            for project in projects:
                client = project.get('client_name', 'Sin cliente')
                truck_model = project.get('truck_model', 'Sin modelo')
                print(f"  - Cliente: {client}, Modelo: {truck_model}")
        else:
            print(f"❌ Error obteniendo proyectos: {response.status_code}")
            print(f"   Respuesta: {response.text}")
        
        print("\n🎉 ¡Conexión a Supabase API exitosa!")
        return True
        
    except Exception as e:
        print(f"❌ Error conectando a Supabase API: {e}")
        return False

if __name__ == "__main__":
    test_supabase_api()
