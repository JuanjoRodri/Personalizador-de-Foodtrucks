# 🚚 Configurador de Food Trucks - Bread & Butter 1.0

Una aplicación web moderna para configurar y personalizar Food Trucks de manera visual e interactiva.

## ✨ Características

- **Interfaz Visual Intuitiva**: Arrastra y suelta equipamientos en el canvas del Food Truck
- **Múltiples Modelos**: Diferentes tamaños de Food Trucks (Compact Pro, Standard Plus, Premium XL)
- **Catálogo Completo**: Amplia gama de equipamientos categorizados (Cocina, Refrigeración, Mobiliario, etc.)
- **Configuración Detallada**: Posicionamiento preciso, rotación y propiedades de equipamientos
- **Gestión de Costos**: Cálculo automático de costos de equipamiento e instalación
- **Guardado/Carga**: Sistema de persistencia para configuraciones
- **API RESTful**: Backend completo con endpoints para todas las operaciones

## 🛠️ Tecnologías Utilizadas

- **Backend**: Python 3.13 + Flask
- **Base de Datos**: SQLAlchemy (SQLite por defecto)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Estilos**: CSS moderno con gradientes y efectos visuales
- **Arquitectura**: MVC con separación clara de responsabilidades

## 📋 Requisitos

- Python 3.13 o superior
- pip (gestor de paquetes de Python)

## 🚀 Instalación y Configuración

### 1. Clonar el repositorio
```bash
cd "C:\\Users\\juanj\\Desktop\\PROYECTO\\Bread & butter 1.0"
```

### 2. Crear entorno virtual
```bash
python -m venv foodtruck_env
```

### 3. Activar entorno virtual
```bash
# En Windows
foodtruck_env\\Scripts\\activate

# En Linux/Mac
source foodtruck_env/bin/activate
```

### 4. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 5. Poblar la base de datos
```bash
python populate_db.py
```

### 6. Iniciar la aplicación
```bash
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

## 📁 Estructura del Proyecto

```
Bread & butter 1.0/
├── app.py                          # Aplicación principal
├── populate_db.py                  # Script para poblar la BD
├── requirements.txt                # Dependencias
├── README.md                       # Este archivo
│
├── src/                           # Código fuente
│   ├── config/                    # Configuración
│   │   ├── database.py           # Configuración de BD
│   │   └── settings.py           # Configuración general
│   │
│   ├── models/                    # Modelos de datos
│   │   ├── foodtruck.py          # Modelo Food Truck
│   │   ├── equipment.py          # Modelo Equipamientos
│   │   └── configuration.py      # Modelo Configuraciones
│   │
│   ├── routes/                    # Rutas/Controladores
│   │   ├── foodtruck_routes.py   # Rutas de Food Trucks
│   │   ├── equipment_routes.py   # Rutas de Equipamientos
│   │   └── configuration_routes.py # Rutas de Configuraciones
│   │
│   └── services/                  # Lógica de negocio
│       ├── foodtruck_service.py  # Servicio Food Trucks
│       ├── equipment_service.py  # Servicio Equipamientos
│       └── configuration_service.py # Servicio Configuraciones
│
├── templates/                     # Plantillas HTML
│   └── index.html                # Página principal
│
└── static/                       # Archivos estáticos
    ├── css/
    │   └── main.css              # Estilos principales
    └── js/
        └── main.js               # JavaScript principal
```

## 🎯 Cómo Usar la Aplicación

### 1. Seleccionar Food Truck
- En el panel izquierdo, elige uno de los modelos disponibles
- El canvas central mostrará el outline del Food Truck seleccionado

### 2. Agregar Equipamientos
- Explora las categorías en el panel izquierdo
- Arrastra equipamientos desde la lista al canvas
- Los equipamientos se posicionarán donde los sueltes

### 3. Configurar Equipamientos
- Haz clic en un equipamiento para seleccionarlo
- Usa el panel derecho para ajustar posición y propiedades
- Puedes rotar equipamientos y ver detalles técnicos

### 4. Gestionar Configuración
- **Guardar**: Guarda tu configuración actual
- **Cargar**: Carga una configuración existente
- **Limpiar**: Elimina todos los equipamientos del canvas

### 5. Revisar Costos
- El panel derecho muestra un resumen automático de costos
- Incluye precio de equipamientos y estimación de instalación

## 🔧 API Endpoints

### Food Trucks
- `GET /api/foodtrucks/` - Listar food trucks
- `GET /api/foodtrucks/{id}` - Obtener food truck específico
- `POST /api/foodtrucks/` - Crear food truck
- `PUT /api/foodtrucks/{id}` - Actualizar food truck
- `DELETE /api/foodtrucks/{id}` - Eliminar food truck

### Equipamientos
- `GET /api/equipment/` - Listar equipamientos
- `GET /api/equipment/categories` - Listar categorías
- `GET /api/equipment/{id}` - Obtener equipamiento específico
- `GET /api/equipment/search?q={term}` - Buscar equipamientos
- `POST /api/equipment/` - Crear equipamiento
- `PUT /api/equipment/{id}` - Actualizar equipamiento
- `DELETE /api/equipment/{id}` - Eliminar equipamiento

### Configuraciones
- `GET /api/configurations/` - Listar configuraciones
- `GET /api/configurations/{id}` - Obtener configuración específica
- `POST /api/configurations/` - Crear configuración
- `PUT /api/configurations/{id}` - Actualizar configuración
- `POST /api/configurations/{id}/items` - Agregar equipamiento
- `PUT /api/configurations/{id}/items/{item_id}` - Actualizar item
- `DELETE /api/configurations/{id}/items/{item_id}` - Eliminar item
- `DELETE /api/configurations/{id}` - Eliminar configuración

## 🎨 Características Técnicas

### Arquitectura Limpia
- **Separación de responsabilidades**: Modelos, Servicios, Controladores
- **Inyección de dependencias**: Servicios reutilizables
- **Validación de datos**: En múltiples capas
- **Manejo de errores**: Responses consistentes

### Base de Datos
- **ORM**: SQLAlchemy con modelos bien definidos
- **Relaciones**: Foreign keys y relaciones bidireccionales
- **Soft Delete**: Los registros se marcan como inactivos
- **Timestamps**: Auditoría automática de creación/modificación

### Frontend Moderno
- **Drag & Drop**: Interfaz intuitiva para equipamientos
- **Responsive**: Adaptable a diferentes tamaños de pantalla
- **Animaciones**: Transiciones suaves y efectos visuales
- **Feedback Visual**: Mensajes y estados de carga

### Validaciones
- **Posicionamiento**: Verificación de límites y colisiones
- **Dimensiones**: Validación de que equipamientos caben
- **Datos**: Validación en frontend y backend
- **Compatibilidad**: Verificación de requisitos técnicos

## 🔄 Próximas Funcionalidades

- **Modalidades adicionales**: Como mencionaste, se pueden agregar más tipos
- **Exportación PDF**: Generar reportes de configuraciones
- **Modelos 3D**: Visualización tridimensional
- **Plantillas**: Configuraciones predefinidas
- **Colaboración**: Múltiples usuarios editando
- **Integración**: Con sistemas de ERP/CRM

## 🤝 Integración con tu Base de Datos

Para integrar con tu base de datos existente, simplemente proporciona la query que mencionaste y podré:

1. **Analizar la estructura** de tus tablas existentes
2. **Adaptar los modelos** para que coincidan con tu esquema
3. **Crear scripts de migración** si es necesario
4. **Mapear los datos** existentes a la nueva estructura

## 📞 Soporte

Si necesitas ayuda con:
- Integración con tu base de datos
- Personalización de funcionalidades
- Despliegue en producción
- Nuevas características

¡No dudes en preguntar!

---

**Desarrollado con ❤️ para Bread & Butter 1.0**
