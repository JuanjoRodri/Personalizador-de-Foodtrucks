#!/usr/bin/env python
"""
Script simple para probar la creación de elementos
"""

import requests
import json

def test_simple_create():
    """Probar crear un elemento simple"""
    
    SUPABASE_URL = 'https://pxnxrtngzwkgnncbxloz.supabase.co'
    SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB4bnhydG5nendrZ25uY2J4bG96Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwOTc5MDUsImV4cCI6MjA3MzY3MzkwNX0.-7aWS2vNLFG2o0OVy47hR7KNmeZY_mhr_VTqurBLsBQ'
    
    headers = {
        'apikey': SUPABASE_KEY,
        'Authorization': f'Bearer {SUPABASE_KEY}',
        'Content-Type': 'application/json',
        'Prefer': 'return=representation'
    }
    
    print("🧪 Probando crear directamente en Supabase...")
    
    # Test: Crear nuevo tipo de equipamiento
    new_type_data = {
        "id": "test_directo",
        "name": "Test Directo",
        "emoji": "🧪",
        "color": "#ff6b6b"
    }
    
    try:
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/equipment_types", 
            headers=headers, 
            json=new_type_data
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 201:
            print("✅ Creación exitosa!")
            
            # Intentar eliminarlo
            delete_response = requests.delete(
                f"{SUPABASE_URL}/rest/v1/equipment_types?id=eq.test_directo",
                headers=headers
            )
            
            print(f"Delete Status: {delete_response.status_code}")
            if delete_response.status_code in [200, 204]:
                print("✅ Eliminación exitosa!")
            
        else:
            print("❌ Error en la creación")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_simple_create()
