#!/usr/bin/env python
"""
Script para probar la conexión a Supabase
"""

from app import create_app
from src.models.supabase_models import TruckModel, EquipmentType, EquipmentVariant

def test_connection():
    """Probar conexión a Supabase"""
    app = create_app()
    
    with app.app_context():
        try:
            print("🔍 Probando conexión a Supabase...")
            
            # Probar conexión obteniendo modelos de camiones
            truck_models = TruckModel.query.limit(5).all()
            print(f"✅ Modelos de camiones encontrados: {len(truck_models)}")
            
            for truck in truck_models:
                print(f"  - {truck.name}: {truck.dimensions}")
            
            # Probar tipos de equipamiento
            equipment_types = EquipmentType.query.limit(5).all()
            print(f"✅ Tipos de equipamiento encontrados: {len(equipment_types)}")
            
            for eq_type in equipment_types:
                print(f"  - {eq_type.emoji} {eq_type.name}")
            
            # Probar variantes de equipamiento
            variants = EquipmentVariant.query.limit(5).all()
            print(f"✅ Variantes de equipamiento encontradas: {len(variants)}")
            
            for variant in variants:
                print(f"  - {variant.name}: {variant.width}m x {variant.height}m")
            
            print("\n🎉 ¡Conexión a Supabase exitosa!")
            return True
            
        except Exception as e:
            print(f"❌ Error conectando a Supabase: {e}")
            print("\n💡 Posibles soluciones:")
            print("1. Verifica que las credenciales en settings.py sean correctas")
            print("2. Verifica que la URL de conexión PostgreSQL sea correcta")
            print("3. Verifica que las tablas existan en Supabase")
            return False

if __name__ == "__main__":
    test_connection()
