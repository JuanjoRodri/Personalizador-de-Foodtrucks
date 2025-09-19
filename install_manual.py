#!/usr/bin/env python
"""
Script de instalación manual simplificado para el Configurador de Food Trucks
"""

import os
import sys
import subprocess

def install_package(package):
    """Instalar un paquete específico"""
    print(f"📦 Instalando {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} instalado correctamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando {package}: {e}")
        return False

def main():
    print("🚚 Configurador de Food Trucks - Instalación Manual")
    print("=" * 60)
    
    # Lista de paquetes a instalar uno por uno
    packages = [
        "Flask",
        "Flask-SQLAlchemy", 
        "Flask-CORS",
        "python-dotenv"
    ]
    
    print("📝 Instalando dependencias una por una...")
    
    failed_packages = []
    for package in packages:
        if not install_package(package):
            failed_packages.append(package)
    
    if failed_packages:
        print(f"\n⚠️  Los siguientes paquetes fallaron: {', '.join(failed_packages)}")
        print("Intenta instalarlos manualmente con:")
        for package in failed_packages:
            print(f"  pip install {package}")
        return False
    
    print("\n✅ Todas las dependencias instaladas correctamente!")
    
    # Crear base de datos
    print("\n📊 Creando base de datos...")
    try:
        subprocess.check_call([sys.executable, "populate_db.py"])
        print("✅ Base de datos creada exitosamente")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creando base de datos: {e}")
        return False
    
    print("\n🎉 ¡Instalación completada!")
    print("\n📋 Para iniciar la aplicación:")
    print("   python app.py")
    print("\n🌐 Luego abre: http://localhost:5000")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Algunos pasos fallaron. Intenta la instalación manual.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Instalación cancelada")
        sys.exit(1)
