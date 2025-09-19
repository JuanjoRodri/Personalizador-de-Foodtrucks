#!/usr/bin/env python
"""
Script para extraer el esquema y datos de Supabase
"""

import os
import json
from supabase import create_client, Client

# Configuración de Supabase
SUPABASE_URL = "https://pxnxrtngzwkgnncbxloz.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB4bnhydG5nendrZ25uY2J4bG96Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwOTc5MDUsImV4cCI6MjA3MzY3MzkwNX0.-7aWS2vNLFG2o0OVy47hR7KNmeZY_mhr_VTqurBLsBQ"

def extract_schema():
    """Extraer el esquema de la base de datos"""
    try:
        # Crear cliente de Supabase
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        print("🔍 Conectando a Supabase...")
        
        # Query para obtener estructura de tablas
        schema_query = """
        SELECT 
            t.table_name,
            c.column_name,
            c.data_type,
            c.is_nullable,
            c.column_default,
            CASE 
                WHEN tc.constraint_type = 'PRIMARY KEY' THEN 'PRIMARY KEY'
                WHEN tc.constraint_type = 'FOREIGN KEY' THEN 'FOREIGN KEY'
                ELSE NULL
            END as constraint_type
        FROM information_schema.tables t
        LEFT JOIN information_schema.columns c ON t.table_name = c.table_name
        LEFT JOIN information_schema.key_column_usage kcu ON c.table_name = kcu.table_name AND c.column_name = kcu.column_name
        LEFT JOIN information_schema.table_constraints tc ON kcu.constraint_name = tc.constraint_name
        WHERE t.table_schema = 'public' AND t.table_type = 'BASE TABLE'
        ORDER BY t.table_name, c.ordinal_position;
        """
        
        # Ejecutar query
        result = supabase.rpc('exec_sql', {'sql': schema_query}).execute()
        
        if result.data:
            print("📊 Estructura de la base de datos:")
            print("=" * 60)
            
            # Organizar por tablas
            tables = {}
            for row in result.data:
                table_name = row['table_name']
                if table_name not in tables:
                    tables[table_name] = []
                
                column_info = {
                    'name': row['column_name'],
                    'type': row['data_type'],
                    'nullable': row['is_nullable'] == 'YES',
                    'default': row['column_default'],
                    'constraint': row['constraint_type']
                }
                tables[table_name].append(column_info)
            
            # Mostrar estructura
            for table_name, columns in tables.items():
                print(f"\n📋 TABLA: {table_name}")
                for col in columns:
                    constraint_info = f" ({col['constraint']})" if col['constraint'] else ""
                    nullable_info = " (nullable)" if col['nullable'] else " (NOT NULL)"
                    default_info = f" default: {col['default']}" if col['default'] else ""
                    
                    print(f"  ├── {col['name']}: {col['type']}{constraint_info}{nullable_info}{default_info}")
            
            # Guardar en archivo
            with open('database_schema.json', 'w', encoding='utf-8') as f:
                json.dump(tables, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 Esquema guardado en: database_schema.json")
            
        else:
            print("❌ No se pudo obtener el esquema de la base de datos")
            
    except Exception as e:
        print(f"❌ Error conectando a Supabase: {e}")
        print("\n💡 Alternativas:")
        print("1. Verifica que las credenciales sean correctas")
        print("2. Usa el dashboard de Supabase para obtener la información manualmente")
        print("3. Compárteme la estructura de las tablas manualmente")

def extract_sample_data():
    """Extraer datos de ejemplo de cada tabla"""
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        
        print("\n📝 Obteniendo datos de ejemplo...")
        
        # Primero obtener lista de tablas
        tables_query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
        """
        
        tables_result = supabase.rpc('exec_sql', {'sql': tables_query}).execute()
        
        if tables_result.data:
            for table_row in tables_result.data:
                table_name = table_row['table_name']
                
                try:
                    # Obtener primeros 5 registros de cada tabla
                    data = supabase.table(table_name).select("*").limit(5).execute()
                    
                    if data.data:
                        print(f"\n📊 DATOS DE {table_name.upper()}:")
                        for i, record in enumerate(data.data, 1):
                            print(f"  Registro {i}: {record}")
                    else:
                        print(f"\n📊 TABLA {table_name.upper()}: (vacía)")
                        
                except Exception as e:
                    print(f"  ⚠️ Error obteniendo datos de {table_name}: {e}")
                    
    except Exception as e:
        print(f"❌ Error obteniendo datos: {e}")

if __name__ == "__main__":
    print("🚚 Extractor de Esquema de Supabase")
    print("=" * 50)
    
    # Verificar si supabase está instalado
    try:
        import supabase
        print("✅ Librería supabase encontrada")
    except ImportError:
        print("❌ Librería supabase no encontrada")
        print("📦 Instálala con: pip install supabase")
        exit(1)
    
    # Extraer esquema
    extract_schema()
    
    # Extraer datos de ejemplo
    response = input("\n¿Quieres ver datos de ejemplo de las tablas? (s/n): ")
    if response.lower() in ['s', 'si', 'y', 'yes']:
        extract_sample_data()
    
    print("\n✅ Extracción completada!")
    print("📋 Comparte el archivo 'database_schema.json' o la salida de este script")
