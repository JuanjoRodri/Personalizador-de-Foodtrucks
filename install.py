#!/usr/bin/env python
"""
Script de instalación automática para el Configurador de Food Trucks
"""

import os
import sys
import subprocess
import platform

def run_command(command, description):
    """Ejecutar un comando y mostrar el resultado"""
    print(f"📝 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en {description}:")
        print(f"   {e.stderr}")
        return False

def check_python_version():
    """Verificar versión de Python"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"❌ Se requiere Python 3.9 o superior. Versión actual: {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def create_virtual_environment():
    """Crear entorno virtual"""
    venv_name = "foodtruck_env"
    
    if os.path.exists(venv_name):
        print(f"⚠️  El entorno virtual '{venv_name}' ya existe")
        response = input("¿Quieres recrearlo? (s/n): ")
        if response.lower() in ['s', 'si', 'y', 'yes']:
            if platform.system() == "Windows":
                run_command(f"rmdir /s /q {venv_name}", "Eliminando entorno virtual existente")
            else:
                run_command(f"rm -rf {venv_name}", "Eliminando entorno virtual existente")
        else:
            return True
    
    return run_command(f"python -m venv {venv_name}", "Creando entorno virtual")

def install_dependencies():
    """Instalar dependencias"""
    venv_name = "foodtruck_env"
    
    if platform.system() == "Windows":
        pip_path = f"{venv_name}\\Scripts\\pip"
        python_path = f"{venv_name}\\Scripts\\python"
    else:
        pip_path = f"{venv_name}/bin/pip"
        python_path = f"{venv_name}/bin/python"
    
    # Actualizar pip
    run_command(f"{python_path} -m pip install --upgrade pip", "Actualizando pip")
    
    # Instalar dependencias
    return run_command(f"{pip_path} install -r requirements.txt", "Instalando dependencias")

def setup_database():
    """Configurar base de datos"""
    venv_name = "foodtruck_env"
    
    if platform.system() == "Windows":
        python_path = f"{venv_name}\\Scripts\\python"
    else:
        python_path = f"{venv_name}/bin/python"
    
    return run_command(f"{python_path} populate_db.py", "Configurando base de datos")

def create_startup_script():
    """Crear script de inicio"""
    venv_name = "foodtruck_env"
    
    if platform.system() == "Windows":
        script_content = f"""@echo off
echo 🚚 Configurador de Food Trucks - Bread ^& Butter 1.0
echo.
echo 🚀 Iniciando aplicación...
call {venv_name}\\Scripts\\activate
python app.py
pause
"""
        with open("start.bat", "w", encoding="utf-8") as f:
            f.write(script_content)
        print("✅ Script de inicio creado: start.bat")
    else:
        script_content = f"""#!/bin/bash
echo "🚚 Configurador de Food Trucks - Bread & Butter 1.0"
echo
echo "🚀 Iniciando aplicación..."
source {venv_name}/bin/activate
python app.py
"""
        with open("start.sh", "w") as f:
            f.write(script_content)
        os.chmod("start.sh", 0o755)
        print("✅ Script de inicio creado: start.sh")

def main():
    """Función principal de instalación"""
    print("🚚 Configurador de Food Trucks - Instalación Automática")
    print("=" * 60)
    
    # Verificar Python
    if not check_python_version():
        return False
    
    # Crear entorno virtual
    if not create_virtual_environment():
        print("❌ Error al crear entorno virtual")
        return False
    
    # Instalar dependencias
    if not install_dependencies():
        print("❌ Error al instalar dependencias")
        return False
    
    # Configurar base de datos
    if not setup_database():
        print("❌ Error al configurar base de datos")
        return False
    
    # Crear script de inicio
    create_startup_script()
    
    print("\n" + "=" * 60)
    print("🎉 ¡Instalación completada exitosamente!")
    print("\n📋 Próximos pasos:")
    print("   1. Ejecuta el script de inicio:")
    
    if platform.system() == "Windows":
        print("      - Doble clic en 'start.bat' o ejecuta: start.bat")
    else:
        print("      - Ejecuta: ./start.sh")
    
    print("   2. Abre tu navegador en: http://localhost:5000")
    print("   3. ¡Comienza a configurar tus Food Trucks!")
    print("\n📖 Para más información, consulta el README.md")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ La instalación no se completó correctamente")
            print("📞 Consulta el README.md para instalación manual")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Instalación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado durante la instalación: {e}")
        print("📞 Consulta el README.md para instalación manual")
        sys.exit(1)
