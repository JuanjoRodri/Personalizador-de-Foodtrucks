#!/usr/bin/env python
"""
Script de inicio para el Configurador de Food Trucks
"""

import os
import sys
from app import create_app

if __name__ == '__main__':
    # Verificar que existe la base de datos
    if not os.path.exists('foodtruck_configurator.db'):
        print("⚠️  No se encontró la base de datos.")
        print("📝 Ejecuta 'python populate_db.py' primero para crear los datos de ejemplo.")
        
        response = input("¿Quieres crear la base de datos ahora? (s/n): ")
        if response.lower() in ['s', 'si', 'y', 'yes']:
            os.system('python populate_db.py')
        else:
            print("❌ La aplicación necesita una base de datos para funcionar.")
            sys.exit(1)
    
    app = create_app()
    print("🚀 Iniciando Configurador de Food Trucks...")
    print("🌐 Aplicación disponible en: http://localhost:5000")
    print("📖 Consulta el README.md para instrucciones detalladas")
    print("⏹️  Presiona Ctrl+C para detener el servidor")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
