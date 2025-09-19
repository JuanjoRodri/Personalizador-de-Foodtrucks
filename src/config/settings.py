"""
Configuración de la aplicación Food Truck Configurator
"""

import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class Config:
    """
    Clase de configuración principal de la aplicación
    """
    
    # Configuración de la aplicación
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'foodtruck-configurator-secret-key-2024'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Configuración de base de datos
    # Supabase PostgreSQL connection
    SUPABASE_URL = 'https://pxnxrtngzwkgnncbxloz.supabase.co'
    SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB4bnhydG5nendrZ25uY2J4bG96Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwOTc5MDUsImV4cCI6MjA3MzY3MzkwNX0.-7aWS2vNLFG2o0OVy47hR7KNmeZY_mhr_VTqurBLsBQ'
    
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get('DATABASE_URL') or 
        'postgresql://postgres:[password]@aws-0-eu-central-1.pooler.supabase.com:6543/postgres?options=-c%20search_path%3Dpublic'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración de archivos estáticos
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB máximo para uploads
    
    # Configuración de CORS
    CORS_HEADERS = 'Content-Type'


class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True


class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or Config.SQLALCHEMY_DATABASE_URI


# Configuración por defecto
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
