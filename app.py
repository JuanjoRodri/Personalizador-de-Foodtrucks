"""
Aplicación principal del Configurador de Food Trucks
Autor: Sistema de Configuración Food Trucks
Versión: 1.0
"""

from flask import Flask, render_template
from flask_cors import CORS
from src.config.settings import Config
from src.routes.api_routes import trucks_api_bp, equipment_api_bp, projects_api_bp, budgets_api_bp, materials_api_bp


def create_app():
    """
    Factory function para crear la aplicación Flask
    
    Returns:
        Flask: Instancia de la aplicación configurada
    """
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Configurar CORS para permitir requests desde el frontend
    CORS(app)
    
    # Registrar blueprints (rutas) - Usando API REST de Supabase
    app.register_blueprint(trucks_api_bp, url_prefix='/api/trucks')
    app.register_blueprint(equipment_api_bp, url_prefix='/api/equipment')
    app.register_blueprint(projects_api_bp, url_prefix='/api/projects')
    app.register_blueprint(budgets_api_bp, url_prefix='/api/budgets')
    app.register_blueprint(materials_api_bp, url_prefix='/api/materials')
    
    # Ruta principal
    @app.route('/')
    def index():
        """Página principal del configurador"""
        return render_template('index.html')
    
    # Ruta de administración
    @app.route('/admin')
    def admin():
        """Panel de administración"""
        return render_template('admin.html')
    
    # Usar API REST de Supabase - no necesitamos conexión directa a PostgreSQL
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
