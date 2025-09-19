/**
 * Configurador de Food Trucks - JavaScript Principal
 * Gestiona la interfaz visual y la interacción del usuario
 */

class FoodTruckConfigurator {
    constructor() {
        this.currentFoodTruck = null;
        this.currentConfiguration = null;
        this.selectedEquipment = null;
        this.equipmentList = [];
        this.categories = [];
        this.baseScale = 50; // Escala base: 1 metro = 50 píxeles
        this.currentZoom = 1.0; // Factor de zoom actual
        this.scale = this.baseScale; // Escala actual (baseScale * zoom)
        this.minZoom = 0.3; // Zoom mínimo (30%)
        this.maxZoom = 5.0; // Zoom máximo (500%)
        this.draggedItem = null;
        this.isDragging = false;
        this.truckConfirmed = false; // Estado de confirmación del truck
        
        this.init();
    }
    
    /**
     * Inicializar la aplicación
     */
    async init() {
        try {
            this.showLoading('Cargando configurador...');
            
            // Cargar datos iniciales
            await this.loadCategories();
            await this.loadFoodTrucks();
            await this.loadEquipment();
            
        // Configurar eventos
        this.setupEventListeners();
        this.setupGlobalClickHandler();
            
            this.hideLoading();
            this.showMessage('¡Configurador listo! Selecciona un Food Truck para comenzar.', 'success');
        } catch (error) {
            console.error('Error al inicializar:', error);
            this.showMessage('Error al cargar el configurador', 'error');
        }
    }
    
    /**
     * Configurar event listeners
     */
    setupEventListeners() {
        // Canvas events
        const canvas = document.getElementById('foodtruck-canvas');
        if (canvas) {
            canvas.addEventListener('dragover', this.handleDragOver.bind(this));
            canvas.addEventListener('drop', this.handleDrop.bind(this));
            canvas.addEventListener('click', this.handleCanvasClick.bind(this));
        }
        
        // Botones principales
        const saveBtn = document.getElementById('save-configuration');
        if (saveBtn) {
            saveBtn.addEventListener('click', this.saveConfiguration.bind(this));
        }
        
        const loadBtn = document.getElementById('load-configuration');
        if (loadBtn) {
            loadBtn.addEventListener('click', this.loadConfiguration.bind(this));
        }
        
        const clearBtn = document.getElementById('clear-canvas');
        if (clearBtn) {
            clearBtn.addEventListener('click', this.clearCanvas.bind(this));
        }
        
        // Botón de confirmar food truck
        const confirmTruckBtn = document.getElementById('confirm-truck-btn');
        if (confirmTruckBtn) {
            confirmTruckBtn.addEventListener('click', this.confirmFoodTruck.bind(this));
        }
        
        // Botón de cambiar food truck
        const changeTruckBtn = document.getElementById('change-truck-btn');
        if (changeTruckBtn) {
            changeTruckBtn.addEventListener('click', this.changeFoodTruck.bind(this));
        }
        
        // Controles de zoom
        const zoomInBtn = document.getElementById('zoom-in');
        if (zoomInBtn) {
            zoomInBtn.addEventListener('click', this.zoomIn.bind(this));
        }
        
        const zoomOutBtn = document.getElementById('zoom-out');
        if (zoomOutBtn) {
            zoomOutBtn.addEventListener('click', this.zoomOut.bind(this));
        }
        
        const zoomFitBtn = document.getElementById('zoom-fit');
        if (zoomFitBtn) {
            zoomFitBtn.addEventListener('click', this.zoomFit.bind(this));
        }
        
        // Zoom con rueda del ratón
        const canvasElement = document.getElementById('foodtruck-canvas');
        if (canvasElement) {
            canvasElement.addEventListener('wheel', this.handleWheel.bind(this));
        }
        
        // Atajos de teclado para zoom
        document.addEventListener('keydown', this.handleKeyboard.bind(this));
        
        // Formulario de propiedades
        const positionForm = document.getElementById('position-form');
        if (positionForm) {
            positionForm.addEventListener('submit', this.updateEquipmentPosition.bind(this));
        }
    }
    
    /**
     * Cargar tipos de equipamiento (categorías)
     */
    async loadCategories() {
        try {
            const response = await fetch('/api/equipment/types');
            const data = await response.json();
            
            if (data.success) {
                this.categories = data.data;
            } else {
                throw new Error(data.message);
            }
        } catch (error) {
            console.error('Error al cargar tipos de equipamiento:', error);
            throw error;
        }
    }
    
    /**
     * Cargar modelos de camiones disponibles
     */
    async loadFoodTrucks() {
        try {
            const response = await fetch('/api/trucks/');
            const data = await response.json();
            
            if (data.success) {
                // Agregar opción personalizada al final
                const trucksWithCustom = [...data.data, {
                    id: 'personalizado',
                    name: 'Personalizado',
                    description: 'Crea tu propio food truck',
                    dimensions: {
                        length: 0,
                        width: 0,
                        height: 0
                    }
                }];
                
                this.renderFoodTruckSelector(trucksWithCustom);
            } else {
                throw new Error(data.message);
            }
        } catch (error) {
            console.error('Error al cargar modelos de camiones:', error);
            throw error;
        }
    }
    
    /**
     * Cargar variantes de equipamientos
     */
    async loadEquipment() {
        try {
            // Cargar variantes de equipamientos
            const variantsResponse = await fetch('/api/equipment/variants');
            const variantsData = await variantsResponse.json();
            
            // Cargar tipos (incluyendo ventanas y puertas)
            const typesResponse = await fetch('/api/equipment/types');
            const typesData = await typesResponse.json();
            
            this.equipmentList = [];
            
            // Agregar variantes de equipamientos regulares
            if (variantsData.success && variantsData.data) {
                const regularEquipment = variantsData.data.map(eq => ({
                    ...eq,
                    id: String(eq.id),
                    itemType: 'equipment'
                }));
                this.equipmentList.push(...regularEquipment);
            }
            
            // Agregar tipos de ventanas y puertas
            if (typesData.success && typesData.data) {
                const windowDoorTypes = ['ventana_lateral', 'puerta_servicio', 'ventana_venta', 
                                       'puerta_principal', 'ventana_panoramica', 'puerta_trasera'];
                
                const windowsDoors = typesData.data
                    .filter(type => windowDoorTypes.includes(type.id))
                    .map(type => ({
                        ...type,
                        id: String(type.id),
                        itemType: 'window-door',
                        // Agregar dimensiones por defecto
                        dimensions: this.getDefaultDimensionsObject(type.id)
                    }));
                
                this.equipmentList.push(...windowsDoors);
            }
            
            console.log('🔧 Todos los equipamientos cargados:', this.equipmentList.length);
            this.renderEquipmentList();
            
        } catch (error) {
            console.error('Error al cargar equipamientos:', error);
            throw error;
        }
    }
    
    /**
     * Obtener dimensiones por defecto según el tipo de ventana/puerta
     */
    getDefaultDimensions(typeId) {
        const defaultDimensions = {
            'ventana_lateral': '0.8m × 0.15m',
            'puerta_servicio': '0.8m × 0.15m',
            'ventana_venta': '1.2m × 0.20m',
            'puerta_principal': '0.9m × 0.15m',
            'ventana_panoramica': '1.5m × 0.12m',
            'puerta_trasera': '1.0m × 0.15m'
        };
        return defaultDimensions[typeId] || '1.0m × 0.15m';
    }
    
    /**
     * Obtener dimensiones como objeto numérico
     */
    getDefaultDimensionsObject(typeId) {
        // Vista desde arriba: width = ancho del elemento, height = profundidad hacia adentro
        const defaultDimensions = {
            'ventana_lateral': { width: 0.8, height: 0.15 },      // 80cm ancho, 15cm profundidad
            'puerta_servicio': { width: 0.8, height: 0.15 },      // 80cm ancho, 15cm profundidad
            'ventana_venta': { width: 1.2, height: 0.20 },        // 120cm ancho, 20cm profundidad
            'puerta_principal': { width: 0.9, height: 0.15 },     // 90cm ancho, 15cm profundidad
            'ventana_panoramica': { width: 1.5, height: 0.12 },   // 150cm ancho, 12cm profundidad
            'puerta_trasera': { width: 1.0, height: 0.15 }        // 100cm ancho, 15cm profundidad
        };
        return defaultDimensions[typeId] || { width: 1.0, height: 0.15 };
    }
    
    /**
     * Renderizar selector de food trucks
     */
    renderFoodTruckSelector(foodtrucks) {
        const container = document.getElementById('foodtruck-selector');
        if (!container) return;
        
        const grid = container.querySelector('.foodtruck-grid');
        if (!grid) return;
        
        grid.innerHTML = '';
        
        foodtrucks.forEach(ft => {
            const option = document.createElement('div');
            option.className = 'foodtruck-option';
            option.dataset.id = ft.id;
            
            const length = ft.dimensions.length || ft.dimensions.truck_length || 5;
            const width = ft.dimensions.width || ft.dimensions.truck_width || 2;
            
            if (ft.id === 'personalizado') {
                option.innerHTML = `
                    <div class=\"foodtruck-name\">🎨 ${ft.name}</div>
                    <div class=\"foodtruck-dimensions\">Dimensiones personalizadas</div>
                `;
                option.style.background = 'linear-gradient(135deg, #ffc107, #ff8c00)';
                option.style.color = 'white';
                option.style.fontWeight = 'bold';
            } else {
                option.innerHTML = `
                    <div class=\"foodtruck-name\">${ft.name}</div>
                    <div class=\"foodtruck-dimensions\">${length}m x ${width}m</div>
                `;
            }
            
            // Evento para modelos predefinidos
            if (ft.id === 'personalizado') {
                option.addEventListener('click', () => this.openCustomTruckPanel());
            } else {
                option.addEventListener('click', () => this.selectFoodTruck(ft));
            }
            
            grid.appendChild(option);
        });
    }
    
    /**
     * Seleccionar un food truck
     */
    selectFoodTruck(foodtruck) {
        console.log('Food truck seleccionado:', foodtruck);
        this.currentFoodTruck = foodtruck;
        
        // Actualizar UI
        document.querySelectorAll('.foodtruck-option').forEach(opt => {
            opt.classList.remove('selected');
        });
        
        document.querySelector(`[data-id=\"${foodtruck.id}\"]`).classList.add('selected');
        
        // Mostrar botón de confirmar si no está confirmado
        if (!this.truckConfirmed) {
            const confirmContainer = document.getElementById('confirm-truck-container');
            if (confirmContainer) {
                confirmContainer.style.display = 'block';
            }
        }
        
        // Actualizar canvas
        this.setupCanvas();
        this.showMessage(`Food Truck \"${foodtruck.name}\" seleccionado`, 'success');
    }
    
    /**
     * Configurar el canvas con las dimensiones del food truck
     */
    setupCanvas() {
        console.log('🚀 Iniciando setupCanvas...');
        
        if (!this.currentFoodTruck) {
            console.error('❌ No hay food truck seleccionado');
            return;
        }
        
        console.log('📊 Food truck actual:', this.currentFoodTruck);
        
        const canvas = document.getElementById('foodtruck-canvas');
        const outline = document.querySelector('.foodtruck-outline');
        
        console.log('🎨 Canvas encontrado:', !!canvas);
        console.log('📐 Outline encontrado:', !!outline);
        
        if (!canvas || !outline) {
            console.error('❌ No se encontraron elementos canvas o outline');
            return;
        }
        
        // Obtener dimensiones del canvas
        const canvasRect = canvas.getBoundingClientRect();
        console.log('📏 Dimensiones del canvas:', canvasRect);
        
        // Extraer dimensiones y corner radius del food truck
        let ftLength, ftWidth, cornerRadius;
        
        if (this.currentFoodTruck.dimensions) {
            ftLength = this.currentFoodTruck.dimensions.length || 5;
            ftWidth = this.currentFoodTruck.dimensions.width || 2;
            cornerRadius = this.currentFoodTruck.dimensions.cornerRadius || 0;
        } else {
            // Fallback por si las dimensiones no están en el objeto esperado
            ftLength = 5;
            ftWidth = 2;
            cornerRadius = 0;
        }
        
        console.log('📐 Dimensiones del food truck - Longitud:', ftLength, 'Ancho:', ftWidth, 'Corner Radius:', cornerRadius);
        
        // Calcular escala para que quepa en el canvas (con márgenes)
        const maxWidth = canvasRect.width - 60;  // Margen más generoso
        const maxHeight = canvasRect.height - 60;
        
        // Calcular escala automática si no hay zoom manual
        let scaleX, scaleY;
        if (this.currentZoom === 1.0) {
            scaleX = maxWidth / (ftLength * this.baseScale);
            scaleY = maxHeight / (ftWidth * this.baseScale);
            const autoScale = Math.min(scaleX, scaleY, 1) * this.baseScale;
            this.scale = autoScale;
        } else {
            // Usar zoom manual
            this.scale = this.baseScale * this.currentZoom;
            scaleX = this.currentZoom;
            scaleY = this.currentZoom;
        }
        
        const displayWidth = ftLength * this.scale;
        const displayHeight = ftWidth * this.scale;
        
        console.log('🔢 Cálculos de escala:', {
            maxWidth, maxHeight, baseScale: this.baseScale, currentZoom: this.currentZoom,
            scaleX, scaleY, finalScale: this.scale, displayWidth, displayHeight
        });
        
        // Centrar el outline en el canvas
        const centerX = (canvasRect.width - displayWidth) / 2;
        const centerY = (canvasRect.height - displayHeight) / 2;
        
        // Aplicar estilos al outline con el corner radius correcto
        const borderRadiusPx = cornerRadius * this.scale; // Convertir metros a píxeles
        
        outline.style.position = 'absolute';
        outline.style.width = `${displayWidth}px`;
        outline.style.height = `${displayHeight}px`;
        outline.style.left = `${centerX}px`;
        outline.style.top = `${centerY}px`;
        outline.style.display = 'block';
        outline.style.zIndex = '1';
        outline.style.borderRadius = `${borderRadiusPx}px`; // Usar el corner radius real
        
        console.log('🔄 Corner radius aplicado:', cornerRadius, 'metros =', borderRadiusPx, 'píxeles');
        
        console.log('✅ Outline configurado exitosamente:', {
            width: displayWidth,
            height: displayHeight,
            left: centerX,
            top: centerY,
            scale: this.scale
        });
        
        // Actualizar título del canvas
        const canvasTitle = document.querySelector('.canvas-title');
        if (canvasTitle) {
            canvasTitle.textContent = `${this.currentFoodTruck.name} (${ftLength}m x ${ftWidth}m)`;
            console.log('📝 Título actualizado');
        }
        
        // Ocultar las instrucciones iniciales
        const instructions = document.querySelector('.canvas-instructions');
        if (instructions) {
            instructions.style.display = 'none';
            console.log('👻 Instrucciones ocultadas');
        }
        
        // Limpiar interior del food truck (no texto si está confirmado)
        if (this.truckConfirmed) {
            outline.innerHTML = ''; // Interior completamente limpio para equipamientos
        } else {
            // Mostrar texto solo durante la selección
            outline.innerHTML = `
                <div style="
                    position: absolute;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%);
                    color: #666;
                    font-weight: bold;
                    text-align: center;
                    pointer-events: none;
                    font-size: 14px;
                    opacity: 0.7;
                ">
                    🚚 FOOD TRUCK<br>
                    <span style="font-size: 11px;">${ftLength}m × ${ftWidth}m</span>
                </div>
            `;
        }
        
        // Agregar líneas de dimensiones
        this.addDimensionLines(centerX, centerY, displayWidth, displayHeight, ftLength, ftWidth, cornerRadius);
        
        console.log('🎉 Canvas configurado completamente!');
        
        // Función de prueba que se puede llamar desde la consola
        window.testCanvas = () => {
            console.log('🧪 Ejecutando prueba de canvas...');
            console.log('Canvas element:', canvas);
            console.log('Outline element:', outline);
            console.log('Current food truck:', this.currentFoodTruck);
            console.log('Computed styles:', window.getComputedStyle(outline));
        };
    }
    
    /**
     * Agregar líneas de dimensiones al canvas
     */
    addDimensionLines(centerX, centerY, displayWidth, displayHeight, ftLength, ftWidth, cornerRadius) {
        const canvas = document.getElementById('foodtruck-canvas');
        
        // Remover líneas existentes
        const existingLines = canvas.querySelectorAll('.dimension-line');
        existingLines.forEach(line => line.remove());
        
        // Crear línea horizontal superior (longitud)
        const topLine = document.createElement('div');
        topLine.className = 'dimension-line';
        topLine.style.cssText = `
            position: absolute;
            top: ${centerY - 30}px;
            left: ${centerX}px;
            width: ${displayWidth}px;
            height: 2px;
            background: #e74c3c;
            z-index: 2;
        `;
        
        // Flechas de la línea horizontal
        const leftArrow = document.createElement('div');
        leftArrow.style.cssText = `
            position: absolute;
            left: -5px;
            top: -3px;
            width: 0;
            height: 0;
            border-top: 4px solid transparent;
            border-bottom: 4px solid transparent;
            border-right: 8px solid #e74c3c;
        `;
        
        const rightArrow = document.createElement('div');
        rightArrow.style.cssText = `
            position: absolute;
            right: -5px;
            top: -3px;
            width: 0;
            height: 0;
            border-top: 4px solid transparent;
            border-bottom: 4px solid transparent;
            border-left: 8px solid #e74c3c;
        `;
        
        // Texto de la dimensión horizontal
        const topText = document.createElement('div');
        topText.style.cssText = `
            position: absolute;
            top: -20px;
            left: 50%;
            transform: translateX(-50%);
            color: #e74c3c;
            font-size: 12px;
            font-weight: bold;
            background: white;
            padding: 2px 4px;
            border-radius: 3px;
        `;
        topText.textContent = `${ftLength}m`;
        
        topLine.appendChild(leftArrow);
        topLine.appendChild(rightArrow);
        topLine.appendChild(topText);
        canvas.appendChild(topLine);
        
        // Crear línea vertical izquierda (ancho)
        const leftLine = document.createElement('div');
        leftLine.className = 'dimension-line';
        leftLine.style.cssText = `
            position: absolute;
            top: ${centerY}px;
            left: ${centerX - 30}px;
            width: 2px;
            height: ${displayHeight}px;
            background: #e74c3c;
            z-index: 2;
        `;
        
        // Flechas de la línea vertical
        const topArrow = document.createElement('div');
        topArrow.style.cssText = `
            position: absolute;
            top: -5px;
            left: -3px;
            width: 0;
            height: 0;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-bottom: 8px solid #e74c3c;
        `;
        
        const bottomArrow = document.createElement('div');
        bottomArrow.style.cssText = `
            position: absolute;
            bottom: -5px;
            left: -3px;
            width: 0;
            height: 0;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 8px solid #e74c3c;
        `;
        
        // Texto de la dimensión vertical
        const leftText = document.createElement('div');
        leftText.style.cssText = `
            position: absolute;
            left: -25px;
            top: 50%;
            transform: translateY(-50%) rotate(-90deg);
            color: #e74c3c;
            font-size: 12px;
            font-weight: bold;
            background: white;
            padding: 2px 4px;
            border-radius: 3px;
            white-space: nowrap;
        `;
        leftText.textContent = `${ftWidth}m`;
        
        leftLine.appendChild(topArrow);
        leftLine.appendChild(bottomArrow);
        leftLine.appendChild(leftText);
        canvas.appendChild(leftLine);
        
        // Agregar indicador de corner radius si existe
        if (cornerRadius > 0) {
            const radiusIndicator = document.createElement('div');
            radiusIndicator.className = 'dimension-line';
            radiusIndicator.style.cssText = `
                position: absolute;
                top: ${centerY + displayHeight + 10}px;
                left: ${centerX}px;
                color: #9b59b6;
                font-size: 11px;
                font-weight: bold;
                background: white;
                padding: 2px 6px;
                border-radius: 3px;
                border: 1px solid #9b59b6;
            `;
            radiusIndicator.textContent = `Radio esquinas: ${cornerRadius}m`;
            canvas.appendChild(radiusIndicator);
        }
        
        console.log('📏 Líneas de dimensiones agregadas - Corner radius:', cornerRadius);
    }
    
    /**
     * Confirmar selección de food truck
     */
    confirmFoodTruck() {
        if (!this.currentFoodTruck) {
            this.showMessage('No hay food truck seleccionado', 'warning');
            return;
        }
        
        this.truckConfirmed = true;
        
        // Ocultar el botón de confirmar y la grid
        const confirmContainer = document.getElementById('confirm-truck-container');
        const selector = document.getElementById('foodtruck-selector');
        const minimizedView = document.getElementById('minimized-truck-view');
        
        if (confirmContainer) {
            confirmContainer.style.display = 'none';
        }
        
        if (selector) {
            selector.classList.add('minimized');
        }
        
        if (minimizedView) {
            // Actualizar información en la vista minimizada
            const nameEl = minimizedView.querySelector('.truck-mini-name');
            const dimensionsEl = minimizedView.querySelector('.truck-mini-dimensions');
            
            if (nameEl) {
                nameEl.textContent = this.currentFoodTruck.name;
            }
            
            if (dimensionsEl) {
                const length = this.currentFoodTruck.dimensions.length || 5;
                const width = this.currentFoodTruck.dimensions.width || 2;
                dimensionsEl.textContent = `${length}m × ${width}m`;
            }
            
            minimizedView.style.display = 'block';
        }
        
        // Limpiar el interior del food truck
        this.setupCanvas(); // Reconfigurar para limpiar el interior
        
        // Agregar indicador visual de que está listo
        const canvasTitle = document.querySelector('.canvas-title');
        if (canvasTitle) {
            canvasTitle.innerHTML = `
                <span style="color: #27ae60;">✅</span> 
                ${this.currentFoodTruck.name} 
                <span style="color: #27ae60; font-size: 0.9rem;">(Confirmado - Listo para equipamientos)</span>
            `;
        }
        
        this.showMessage(`Food Truck "${this.currentFoodTruck.name}" confirmado. ¡Interior listo para equipamientos!`, 'success');
        
        console.log('✅ Food truck confirmado e interior limpiado:', this.currentFoodTruck.name);
    }
    
    /**
     * Cambiar food truck (volver a la selección)
     */
    changeFoodTruck() {
        this.truckConfirmed = false;
        
        // Mostrar la grid y ocultar la vista minimizada
        const selector = document.getElementById('foodtruck-selector');
        const minimizedView = document.getElementById('minimized-truck-view');
        
        if (selector) {
            selector.classList.remove('minimized');
        }
        
        if (minimizedView) {
            minimizedView.style.display = 'none';
        }
        
        // Si hay un food truck seleccionado, mostrar el botón de confirmar
        if (this.currentFoodTruck) {
            const confirmContainer = document.getElementById('confirm-truck-container');
            if (confirmContainer) {
                confirmContainer.style.display = 'block';
            }
        }
        
        // Reconfigurar solo los event listeners específicos de los botones de food truck
        this.setupFoodTruckEventListeners();
        
        this.showMessage('Puedes seleccionar un food truck diferente', 'info');
        
        console.log('🔄 Volviendo a selección de food truck');
    }
    
    /**
     * Configurar event listeners específicos de food truck
     */
    setupFoodTruckEventListeners() {
        // Botón de confirmar food truck
        const confirmTruckBtn = document.getElementById('confirm-truck-btn');
        if (confirmTruckBtn) {
            confirmTruckBtn.removeEventListener('click', this.confirmFoodTruck.bind(this));
            confirmTruckBtn.addEventListener('click', this.confirmFoodTruck.bind(this));
        }
        
        // Botón de cambiar food truck
        const changeTruckBtn = document.getElementById('change-truck-btn');
        if (changeTruckBtn) {
            changeTruckBtn.removeEventListener('click', this.changeFoodTruck.bind(this));
            changeTruckBtn.addEventListener('click', this.changeFoodTruck.bind(this));
        }
    }
    
    /**
     * Sistema de snap automático para posicionamiento
     */
    applySnapToPosition(x, y, equipmentWidth, equipmentHeight) {
        const snapDistance = 0.03; // 3cm de tolerancia
        const truckLength = this.currentFoodTruck.dimensions.length;
        const truckWidth = this.currentFoodTruck.dimensions.width;
        const cornerRadius = this.currentFoodTruck.dimensions.cornerRadius || 0;
        
        let snappedX = x;
        let snappedY = y;
        let snapInfo = [];
        
        // Límites EXACTOS - sin márgenes, justo en la línea
        const effectiveMinX = 0;
        const effectiveMaxX = truckLength - equipmentWidth;
        const effectiveMinY = 0;
        const effectiveMaxY = truckWidth - equipmentHeight;
        
        // Snap a borde izquierdo (considerando radio)
        if (x <= snapDistance + effectiveMinX) {
            snappedX = effectiveMinX;
            snapInfo.push('izquierdo');
        }
        
        // Snap a borde derecho (considerando radio)
        if (Math.abs(x - effectiveMaxX) <= snapDistance) {
            snappedX = effectiveMaxX;
            snapInfo.push('derecho');
        }
        
        // Snap a borde superior (considerando radio)
        if (y <= snapDistance + effectiveMinY) {
            snappedY = effectiveMinY;
            snapInfo.push('superior');
        }
        
        // Snap a borde inferior (considerando radio)
        if (Math.abs(y - effectiveMaxY) <= snapDistance) {
            snappedY = effectiveMaxY;
            snapInfo.push('inferior');
        }
        
        // Snap al centro horizontal
        const centerX = (truckLength - equipmentWidth) / 2;
        if (Math.abs(x - centerX) <= snapDistance) {
            snappedX = centerX;
            snapInfo.push('centro horizontal');
        }
        
        // Snap al centro vertical
        const centerY = (truckWidth - equipmentHeight) / 2;
        if (Math.abs(y - centerY) <= snapDistance) {
            snappedY = centerY;
            snapInfo.push('centro vertical');
        }
        
        // Snap a otros equipamientos (alineación)
        const equipmentItems = document.querySelectorAll('.equipment-item');
        equipmentItems.forEach(otherItem => {
            const otherRect = this.getEquipmentBounds(otherItem);
            if (!otherRect) return;
            
            // Snap horizontal (misma Y - alineación horizontal)
            if (Math.abs(y - otherRect.y) <= snapDistance) {
                snappedY = otherRect.y;
                snapInfo.push('alineación horizontal');
            }
            
            // Snap horizontal al borde inferior del otro equipamiento
            if (Math.abs(y - otherRect.y2) <= snapDistance) {
                snappedY = otherRect.y2;
                snapInfo.push('alineación horizontal (borde)');
            }
            
            // Snap vertical (misma X - alineación vertical)
            if (Math.abs(x - otherRect.x) <= snapDistance) {
                snappedX = otherRect.x;
                snapInfo.push('alineación vertical');
            }
            
            // Snap vertical al borde derecho del otro equipamiento
            if (Math.abs(x - otherRect.x2) <= snapDistance) {
                snappedX = otherRect.x2;
                snapInfo.push('alineación vertical (borde)');
            }
            
            // Snap para centrar con otro equipamiento (misma Y central)
            const otherCenterY = otherRect.y + (otherRect.height / 2) - (equipmentHeight / 2);
            if (Math.abs(y - otherCenterY) <= snapDistance) {
                snappedY = otherCenterY;
                snapInfo.push('centrado horizontal');
            }
            
            // Snap para centrar con otro equipamiento (misma X central)
            const otherCenterX = otherRect.x + (otherRect.width / 2) - (equipmentWidth / 2);
            if (Math.abs(x - otherCenterX) <= snapDistance) {
                snappedX = otherCenterX;
                snapInfo.push('centrado vertical');
            }
        });
        
        // Validar que la posición final no colisione con las esquinas
        const finalValidation = this.validateEquipmentBounds(snappedX, snappedY, equipmentWidth, equipmentHeight);
        if (!finalValidation.valid) {
            // Si la posición con snap no es válida, usar la posición original
            snappedX = x;
            snappedY = y;
            snapInfo = []; // No aplicar snap si causa problemas
            console.log('⚠️ Snap cancelado por colisión con esquina');
        }
        
        return {
            x: snappedX,
            y: snappedY,
            snapped: snapInfo.length > 0,
            snapInfo: snapInfo
        };
    }
    
    /**
     * Validar que el equipamiento esté dentro de los límites estrictos considerando radio de esquinas
     */
    validateEquipmentBounds(x, y, equipmentWidth, equipmentHeight, isWindowDoor = false) {
        const truckLength = this.currentFoodTruck.dimensions.length;
        const truckWidth = this.currentFoodTruck.dimensions.width;
        const cornerRadius = this.currentFoodTruck.dimensions.cornerRadius || 0;
        
        if (isWindowDoor) {
            // Para ventanas/puertas, permitir que salgan del borde (están en la pared)
            // Solo verificar que no se salgan demasiado
            if (x < -equipmentWidth || y < -equipmentHeight || 
                x > truckLength || y > truckWidth) {
                return {
                    valid: false,
                    reason: `Ventana/puerta demasiado lejos del food truck`
                };
            }
        } else {
            // Para equipamientos regulares, verificar límites estrictos
            if (x < 0 || y < 0 || 
                x + equipmentWidth > truckLength || 
                y + equipmentHeight > truckWidth) {
                return {
                    valid: false,
                    reason: `Equipamiento debe estar completamente dentro del food truck`
                };
            }
        }
        
        // Si no hay radio de esquinas, validación básica es suficiente
        if (cornerRadius <= 0) {
            return { valid: true };
        }
        
        // Validación EXACTA de la forma del food truck con esquinas redondeadas
        // Verificar cada esquina del equipamiento contra la forma EXACTA del truck
        const equipmentCorners = [
            { x: x, y: y }, // Superior izquierda
            { x: x + equipmentWidth, y: y }, // Superior derecha  
            { x: x, y: y + equipmentHeight }, // Inferior izquierda
            { x: x + equipmentWidth, y: y + equipmentHeight } // Inferior derecha
        ];
        
        for (let corner of equipmentCorners) {
            // Verificar si la esquina está dentro de la forma exacta del truck
            if (!this.isPointInsideTruckShape(corner.x, corner.y, truckLength, truckWidth, cornerRadius)) {
                return {
                    valid: false,
                    reason: `Equipamiento sale de la forma exacta del food truck`
                };
            }
        }
        
        return { valid: true };
    }
    
    /**
     * Verificar si un punto está dentro de la forma exacta del food truck
     */
    isPointInsideTruckShape(x, y, truckLength, truckWidth, cornerRadius) {
        // Si no hay radio, es un rectángulo simple
        if (cornerRadius <= 0) {
            return x >= 0 && x <= truckLength && y >= 0 && y <= truckWidth;
        }
        
        // Verificar si está dentro del rectángulo básico
        if (x < 0 || x > truckLength || y < 0 || y > truckWidth) {
            return false;
        }
        
        // Verificar las 4 esquinas redondeadas
        // Esquina superior izquierda
        if (x < cornerRadius && y < cornerRadius) {
            const dx = x - cornerRadius;
            const dy = y - cornerRadius;
            const distance = Math.sqrt(dx * dx + dy * dy);
            return distance <= cornerRadius;
        }
        
        // Esquina superior derecha
        if (x > truckLength - cornerRadius && y < cornerRadius) {
            const dx = x - (truckLength - cornerRadius);
            const dy = y - cornerRadius;
            const distance = Math.sqrt(dx * dx + dy * dy);
            return distance <= cornerRadius;
        }
        
        // Esquina inferior izquierda
        if (x < cornerRadius && y > truckWidth - cornerRadius) {
            const dx = x - cornerRadius;
            const dy = y - (truckWidth - cornerRadius);
            const distance = Math.sqrt(dx * dx + dy * dy);
            return distance <= cornerRadius;
        }
        
        // Esquina inferior derecha
        if (x > truckLength - cornerRadius && y > truckWidth - cornerRadius) {
            const dx = x - (truckLength - cornerRadius);
            const dy = y - (truckWidth - cornerRadius);
            const distance = Math.sqrt(dx * dx + dy * dy);
            return distance <= cornerRadius;
        }
        
        // Si no está en ninguna esquina, está en área rectangular válida
        return true;
    }
    
    /**
     * Mostrar guías visuales de snap
     */
    showSnapGuides(snapInfo) {
        // Remover guías existentes
        this.removeSnapGuides();
        
        if (!snapInfo.snapped) return;
        
        const canvas = document.getElementById('foodtruck-canvas');
        const outline = document.querySelector('.foodtruck-outline');
        
        snapInfo.snapInfo.forEach(snapType => {
            const guide = document.createElement('div');
            guide.className = 'snap-guide';
            guide.style.cssText = `
                position: absolute;
                background: #27ae60;
                box-shadow: 0 0 8px rgba(39, 174, 96, 0.6);
                z-index: 5;
                pointer-events: none;
                opacity: 0.8;
            `;
            
            const outlineRect = outline.getBoundingClientRect();
            const canvasRect = canvas.getBoundingClientRect();
            
            if (snapType.includes('horizontal') || snapType === 'izquierdo' || snapType === 'derecho' || snapType.includes('vertical')) {
                // Línea vertical para bordes y alineación vertical
                guide.style.width = '2px';
                guide.style.height = `${outlineRect.height}px`;
                guide.style.top = `${outline.offsetTop}px`;
                
                if (snapType === 'izquierdo') {
                    guide.style.left = `${outline.offsetLeft}px`;
                } else if (snapType === 'derecho') {
                    guide.style.left = `${outline.offsetLeft + outlineRect.width - 2}px`;
                } else if (snapType === 'centro horizontal') {
                    guide.style.left = `${outline.offsetLeft + outlineRect.width / 2}px`;
                } else if (snapType.includes('alineación vertical') || snapType.includes('centrado vertical')) {
                    // Para alineación entre equipamientos, línea más corta
                    guide.style.background = '#e67e22'; // Color naranja para diferenciarlo
                    guide.style.height = '60px';
                    guide.style.top = `${outline.offsetTop + outlineRect.height / 2 - 30}px`;
                }
            }
            
            if (snapType.includes('vertical') || snapType === 'superior' || snapType === 'inferior' || snapType.includes('horizontal')) {
                // Línea horizontal para bordes y alineación horizontal
                if (!snapType.includes('alineación vertical') && !snapType.includes('centrado vertical')) {
                    guide.style.width = `${outlineRect.width}px`;
                    guide.style.height = '2px';
                    guide.style.left = `${outline.offsetLeft}px`;
                    
                    if (snapType === 'superior') {
                        guide.style.top = `${outline.offsetTop}px`;
                    } else if (snapType === 'inferior') {
                        guide.style.top = `${outline.offsetTop + outlineRect.height - 2}px`;
                    } else if (snapType === 'centro vertical') {
                        guide.style.top = `${outline.offsetTop + outlineRect.height / 2}px`;
                    } else if (snapType.includes('alineación horizontal') || snapType.includes('centrado horizontal')) {
                        // Para alineación entre equipamientos, línea más corta
                        guide.style.background = '#e67e22'; // Color naranja para diferenciarlo
                        guide.style.width = '60px';
                        guide.style.left = `${outline.offsetLeft + outlineRect.width / 2 - 30}px`;
                    }
                }
            }
            
            canvas.appendChild(guide);
            
            // Remover guía después de 800ms (más rápido, menos spam)
            setTimeout(() => {
                if (guide.parentNode) {
                    guide.parentNode.removeChild(guide);
                }
            }, 800);
        });
        
        // Mostrar mensaje de snap solo en console (no spam visual)
        if (snapInfo.snapped) {
            console.log(`🧲 Snap automático aplicado: ${snapInfo.snapInfo.join(', ')}`);
        }
    }
    
    /**
     * Remover guías de snap
     */
    removeSnapGuides() {
        const guides = document.querySelectorAll('.snap-guide');
        guides.forEach(guide => guide.remove());
    }
    
    /**
     * Funciones de zoom
     */
    zoomIn() {
        this.currentZoom = Math.min(this.currentZoom * 1.2, this.maxZoom);
        this.updateZoom();
        console.log('🔍➕ Zoom in:', this.currentZoom);
    }
    
    zoomOut() {
        this.currentZoom = Math.max(this.currentZoom / 1.2, this.minZoom);
        this.updateZoom();
        console.log('🔍➖ Zoom out:', this.currentZoom);
    }
    
    zoomFit() {
        this.currentZoom = 1.0;
        this.updateZoom();
        console.log('📐 Zoom fit:', this.currentZoom);
    }
    
    handleWheel(e) {
        if (e.ctrlKey || e.metaKey) {
            e.preventDefault();
            
            const zoomDelta = e.deltaY > 0 ? 0.9 : 1.1;
            this.currentZoom = Math.max(this.minZoom, Math.min(this.maxZoom, this.currentZoom * zoomDelta));
            
            this.updateZoom();
            console.log('🖱️ Zoom con rueda:', this.currentZoom);
        }
    }
    
    updateZoom() {
        // Actualizar indicador de zoom
        const zoomIndicator = document.getElementById('zoom-level');
        if (zoomIndicator) {
            zoomIndicator.textContent = `${Math.round(this.currentZoom * 100)}%`;
        }
        
        // Solo actualizar outline sin recrear todo el canvas
        if (this.currentFoodTruck) {
            this.updateCanvasZoom();
        }
        
        // Actualizar posiciones de equipamientos existentes
        this.updateEquipmentPositions();
    }
    
    /**
     * Actualizar solo el zoom del canvas sin recrear contenido
     */
    updateCanvasZoom() {
        const canvas = document.getElementById('foodtruck-canvas');
        const outline = document.querySelector('.foodtruck-outline');
        
        if (!canvas || !outline || !this.currentFoodTruck) {
            console.warn('⚠️ No se puede actualizar zoom - elementos faltantes');
            return;
        }
        
        // Obtener dimensiones del canvas
        const canvasRect = canvas.getBoundingClientRect();
        
        // Extraer dimensiones del food truck
        const ftLength = this.currentFoodTruck.dimensions?.length || 5;
        const ftWidth = this.currentFoodTruck.dimensions?.width || 2;
        const cornerRadius = this.currentFoodTruck.dimensions?.cornerRadius || 0;
        
        // Calcular nueva escala con zoom
        this.scale = this.baseScale * this.currentZoom;
        
        const displayWidth = ftLength * this.scale;
        const displayHeight = ftWidth * this.scale;
        
        // Centrar el outline en el canvas
        const centerX = (canvasRect.width - displayWidth) / 2;
        const centerY = (canvasRect.height - displayHeight) / 2;
        
        // Aplicar nuevas dimensiones y posición
        const borderRadiusPx = cornerRadius * this.scale;
        
        outline.style.width = `${displayWidth}px`;
        outline.style.height = `${displayHeight}px`;
        outline.style.left = `${centerX}px`;
        outline.style.top = `${centerY}px`;
        outline.style.borderRadius = `${borderRadiusPx}px`;
        
        // Actualizar líneas de dimensiones con el nuevo zoom
        this.addDimensionLines(centerX, centerY, displayWidth, displayHeight, ftLength, ftWidth, cornerRadius);
        
        console.log('🔄 Zoom actualizado - Escala:', this.scale, 'Dimensiones:', displayWidth, 'x', displayHeight);
    }
    
    handleKeyboard(e) {
        // Solo si no estamos escribiendo en un input
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
            return;
        }
        
        switch(e.key) {
            case '+':
            case '=':
                e.preventDefault();
                this.zoomIn();
                break;
            case '-':
                e.preventDefault();
                this.zoomOut();
                break;
            case '0':
                e.preventDefault();
                this.zoomFit();
                break;
        }
    }
    
    updateEquipmentPositions() {
        const equipmentItems = document.querySelectorAll('.equipment-item');
        
        // Calcular escala actual considerando zoom
        const currentScale = this.baseScale * this.currentZoom;
        
        console.log('🔄 Actualizando equipamientos con escala:', currentScale, 'zoom:', this.currentZoom);
        
        equipmentItems.forEach(item => {
            const x = parseFloat(item.dataset.x);
            const y = parseFloat(item.dataset.y);
            const equipmentId = item.dataset.equipmentId;
            
            console.log('📦 Actualizando equipamiento:', equipmentId, 'posición:', { x, y });
            
            // Buscar el equipamiento para obtener sus dimensiones
            const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
            if (equipment) {
                let width, height;
                
                // Verificar si es ventana/puerta o equipamiento regular
                if (item.classList.contains('window-door-placed')) {
                    // Para ventanas/puertas usar dimensiones por defecto
                    const defaultDims = this.getDefaultDimensionsObject(equipment.id);
                    width = defaultDims.width * currentScale;
                    height = defaultDims.height * currentScale;
                    
                    // Mantener rotación existente
                    const currentRotation = item.style.transform || 'rotate(0deg)';
                    item.style.transform = currentRotation;
                    item.style.transformOrigin = 'center center';
                } else {
                    // Para equipamientos regulares
                    width = equipment.dimensions.width * currentScale;
                    height = equipment.dimensions.height * currentScale;
                }
                
                const left = x * currentScale;
                const top = y * currentScale;
                
                console.log('📐 Dimensiones calculadas:', { width, height, left, top });
                
                item.style.width = `${width}px`;
                item.style.height = `${height}px`;
                item.style.left = `${left}px`;
                item.style.top = `${top}px`;
                
                // Asegurar que el elemento sea visible
                item.style.display = 'block';
                item.style.opacity = '1';
                item.style.visibility = 'visible';
            } else {
                console.warn('⚠️ No se encontró equipamiento con ID:', equipmentId);
            }
        });
        
        console.log('✅ Equipamientos actualizados. Total:', equipmentItems.length);
    }
    
    /**
     * Abrir panel de personalización de food truck
     */
    openCustomTruckPanel() {
        const customPanel = document.getElementById('custom-truck-panel');
        const selector = document.getElementById('foodtruck-selector');
        
        if (customPanel) {
            customPanel.style.display = 'block';
        }
        
        // Configurar event listeners del formulario personalizado
        this.setupCustomTruckListeners();
        
        // Actualizar vista previa inicial
        this.updateCustomPreview();
        
        this.showMessage('Personaliza las dimensiones de tu food truck', 'info');
        console.log('🎨 Panel de personalización abierto');
    }
    
    /**
     * Configurar event listeners del panel personalizado
     */
    setupCustomTruckListeners() {
        // Formulario de personalización
        const customForm = document.getElementById('custom-truck-form');
        if (customForm) {
            customForm.addEventListener('submit', this.createCustomTruck.bind(this));
        }
        
        // Botón cancelar
        const cancelBtn = document.getElementById('cancel-custom');
        if (cancelBtn) {
            cancelBtn.addEventListener('click', this.closeCustomTruckPanel.bind(this));
        }
        
        // Inputs para vista previa en tiempo real
        const inputs = ['custom-length', 'custom-width', 'custom-height', 'custom-radius', 'custom-axles'];
        inputs.forEach(inputId => {
            const input = document.getElementById(inputId);
            if (input) {
                input.addEventListener('input', this.updateCustomPreview.bind(this));
            }
        });
    }
    
    /**
     * Actualizar vista previa del food truck personalizado
     */
    updateCustomPreview() {
        const length = parseFloat(document.getElementById('custom-length')?.value || 5);
        const width = parseFloat(document.getElementById('custom-width')?.value || 2.4);
        const height = parseFloat(document.getElementById('custom-height')?.value || 2.8);
        const radius = parseFloat(document.getElementById('custom-radius')?.value || 0.15);
        const axles = parseInt(document.getElementById('custom-axles')?.value || 2);
        
        // Actualizar vista previa
        const previewTruck = document.querySelector('.preview-truck');
        const previewDimensions = document.querySelector('.preview-dimensions');
        const previewDetails = document.querySelector('.preview-details');
        
        if (previewTruck) {
            // Calcular proporción para la vista previa
            const aspectRatio = length / width;
            let previewWidth = 60;
            let previewHeight = 60 / aspectRatio;
            
            if (previewHeight > 40) {
                previewHeight = 40;
                previewWidth = 40 * aspectRatio;
            }
            
            previewTruck.style.width = `${previewWidth}px`;
            previewTruck.style.height = `${previewHeight}px`;
            previewTruck.style.borderRadius = `${radius * 10}px`; // Escalar el radius para la vista previa
        }
        
        if (previewDimensions) {
            previewDimensions.textContent = `${length}m × ${width}m × ${height}m`;
        }
        
        if (previewDetails) {
            previewDetails.textContent = `${axles} ejes, radio ${radius}m`;
        }
    }
    
    /**
     * Crear food truck personalizado
     */
    createCustomTruck(e) {
        e.preventDefault();
        
        const length = parseFloat(document.getElementById('custom-length').value);
        const width = parseFloat(document.getElementById('custom-width').value);
        const height = parseFloat(document.getElementById('custom-height').value);
        const radius = parseFloat(document.getElementById('custom-radius').value);
        const axles = parseInt(document.getElementById('custom-axles').value);
        const weight = parseInt(document.getElementById('custom-weight').value);
        
        // Validaciones básicas
        if (length < 3 || length > 12) {
            this.showMessage('La longitud debe estar entre 3 y 12 metros', 'warning');
            return;
        }
        
        if (width < 1.8 || width > 3.5) {
            this.showMessage('El ancho debe estar entre 1.8 y 3.5 metros', 'warning');
            return;
        }
        
        // Crear objeto de food truck personalizado
        const customTruck = {
            id: `custom_${Date.now()}`,
            name: `Personalizado ${length}x${width}m`,
            description: `Food truck personalizado de ${length}m x ${width}m`,
            dimensions: {
                length: length,
                width: width,
                height: height,
                cornerRadius: radius
            },
            base_weight: weight,
            axles: {
                count: axles,
                positions: []
            },
            pricing: {
                base_cost: 0,
                final_price: 0,
                price_per_m2: 1500
            },
            fixed_dimensions: false
        };
        
        // Seleccionar el food truck personalizado
        this.currentFoodTruck = customTruck;
        
        // Cerrar panel de personalización
        this.closeCustomTruckPanel();
        
        // Configurar canvas
        this.setupCanvas();
        
        // Mostrar botón de confirmar
        const confirmContainer = document.getElementById('confirm-truck-container');
        if (confirmContainer) {
            confirmContainer.style.display = 'block';
        }
        
        this.showMessage(`Food Truck personalizado creado: ${length}m x ${width}m`, 'success');
        console.log('✨ Food truck personalizado creado:', customTruck);
    }
    
    /**
     * Cerrar panel de personalización
     */
    closeCustomTruckPanel() {
        const customPanel = document.getElementById('custom-truck-panel');
        if (customPanel) {
            customPanel.style.display = 'none';
        }
        
        // Deseleccionar opción personalizada
        document.querySelectorAll('.foodtruck-option').forEach(opt => {
            opt.classList.remove('selected');
        });
        
        console.log('❌ Panel de personalización cerrado');
    }
    
    /**
     * Renderizar lista de equipamientos
     */
    renderEquipmentList() {
        const container = document.getElementById('equipment-list');
        if (!container) return;
        
        container.innerHTML = '';
        
        // Separar equipamientos regulares y ventanas/puertas
        const regularEquipment = this.equipmentList.filter(eq => eq.itemType !== 'window-door');
        const windowsDoors = this.equipmentList.filter(eq => eq.itemType === 'window-door');
        
        // Agrupar equipamientos regulares por tipo
        const equipmentByCategory = {};
        regularEquipment.forEach(equipment => {
            const categoryName = equipment.equipment_type ? equipment.equipment_type.name : 'Sin categoría';
            const categoryColor = equipment.equipment_type ? equipment.equipment_type.color : '#95a5a6';
            const categoryEmoji = equipment.equipment_type ? equipment.equipment_type.emoji : '⚙️';
            
            if (!equipmentByCategory[categoryName]) {
                equipmentByCategory[categoryName] = {
                    items: [],
                    color: categoryColor,
                    emoji: categoryEmoji
                };
            }
            equipmentByCategory[categoryName].items.push(equipment);
        });
        
        // Agregar categoría de ventanas y puertas si existen
        if (windowsDoors.length > 0) {
            equipmentByCategory['Ventanas y Puertas'] = {
                items: windowsDoors,
                color: '#667eea',
                emoji: '🚪🪟'
            };
        }
        
        // Renderizar cada categoría
        Object.keys(equipmentByCategory).forEach(categoryName => {
            const categoryData = equipmentByCategory[categoryName];
            const categoryDiv = document.createElement('div');
            categoryDiv.className = 'equipment-category';
            
            const header = document.createElement('div');
            header.className = 'category-header';
            header.style.backgroundColor = categoryData.color;
            header.innerHTML = `
                ${categoryData.emoji} ${categoryName}
                <span>▼</span>
            `;
            
            const itemsDiv = document.createElement('div');
            itemsDiv.className = 'category-items';
            
            categoryData.items.forEach(equipment => {
                const card = this.createEquipmentCard(equipment);
                itemsDiv.appendChild(card);
            });
            
            // Toggle categoría
            header.addEventListener('click', () => {
                itemsDiv.classList.toggle('collapsed');
                const arrow = header.querySelector('span');
                arrow.textContent = itemsDiv.classList.contains('collapsed') ? '▶' : '▼';
            });
            
            categoryDiv.appendChild(header);
            categoryDiv.appendChild(itemsDiv);
            container.appendChild(categoryDiv);
        });
    }
    
    /**
     * Crear tarjeta de equipamiento
     */
    createEquipmentCard(equipment) {
        const card = document.createElement('div');
        card.className = 'equipment-card';
        card.draggable = true;
        card.dataset.equipmentId = equipment.id;
        
        // Determinar si es ventana/puerta o equipamiento regular
        let dimensions, price, placementInfo = '';
        
        if (equipment.itemType === 'window-door') {
            dimensions = this.getDefaultDimensions(equipment.id);
            price = equipment.final_price || 0;
            placementInfo = '<div class="equipment-placement-info">📍 Solo en bordes</div>';
            card.className = 'equipment-card window-door-item';
            card.dataset.equipmentType = 'window-door';
        } else {
            dimensions = `${equipment.dimensions?.width || 0}m × ${equipment.dimensions?.height || 0}m`;
            price = equipment.equipment_type?.pricing?.final_price || 0;
            card.className = 'equipment-card';
            card.dataset.equipmentType = 'equipment';
        }
        
        card.innerHTML = `
            <div class="equipment-name">${equipment.name}</div>
            <div class="equipment-details">
                ${dimensions} (${equipment.dimensions?.weight || 0}kg)
            </div>
            ${price ? `<div class="equipment-price">€${price.toLocaleString()}</div>` : ''}
            ${placementInfo}
        `;
        
        // Eventos de arrastre
        card.addEventListener('dragstart', this.handleDragStart.bind(this));
        card.addEventListener('dragend', this.handleDragEnd.bind(this));
        
        return card;
    }
    
    /**
     * Manejar inicio de arrastre
     */
    handleDragStart(e) {
        const equipmentId = e.target.dataset.equipmentId; // No parsear a int, mantener como string
        this.draggedItem = this.equipmentList.find(eq => eq.id === equipmentId);
        e.target.classList.add('dragging');
        
        if (this.draggedItem) {
            this.draggedItemType = this.draggedItem.itemType || 'equipment';
            console.log('🎯 Item seleccionado para drag:', this.draggedItem.name, 'tipo:', this.draggedItemType);
        } else {
            console.warn('⚠️ No se encontró item con ID:', equipmentId);
        }
        
        e.dataTransfer.setData('text/plain', equipmentId);
        e.dataTransfer.effectAllowed = 'copy';
    }
    
    /**
     * Manejar fin de arrastre
     */
    handleDragEnd(e) {
        e.target.classList.remove('dragging');
        this.draggedItem = null;
    }
    
    /**
     * Manejar arrastre sobre canvas
     */
    handleDragOver(e) {
        e.preventDefault();
        e.dataTransfer.dropEffect = 'copy';
    }
    
    /**
     * Manejar soltar en canvas
     */
    async handleDrop(e) {
        e.preventDefault();
        
        console.log('🎯 Intentando soltar equipamiento:', {
            currentFoodTruck: !!this.currentFoodTruck,
            truckConfirmed: this.truckConfirmed,
            draggedItem: !!this.draggedItem,
            draggedItemName: this.draggedItem?.name
        });
        
        if (!this.currentFoodTruck) {
            this.showMessage('Selecciona un Food Truck primero', 'warning');
            return;
        }
        
        if (!this.truckConfirmed) {
            this.showMessage('Confirma el Food Truck primero', 'warning');
            return;
        }
        
        if (!this.draggedItem) {
            this.showMessage('No hay equipamiento seleccionado para arrastrar', 'warning');
            return;
        }
        
        // Manejar ventanas y puertas con lógica especial
        if (this.draggedItemType === 'window-door') {
            this.handleWindowDoorDrop(e);
            return;
        }
        
        const canvas = document.getElementById('foodtruck-canvas');
        const canvasRect = canvas.getBoundingClientRect();
        const outline = document.querySelector('.foodtruck-outline');
        const outlineRect = outline.getBoundingClientRect();
        
        // Calcular posición relativa al food truck
        const x = e.clientX - outlineRect.left;
        const y = e.clientY - outlineRect.top;
        
        // Convertir píxeles a metros
        const positionX = x / this.scale;
        const positionY = y / this.scale;
        
        console.log('📍 Posición calculada:', {
            positionX: positionX,
            positionY: positionY,
            equipmentDimensions: this.draggedItem.dimensions,
            truckDimensions: this.currentFoodTruck.dimensions
        });
        
        // Obtener dimensiones del equipamiento
        const equipWidth = this.draggedItem.dimensions.width;
        const equipHeight = this.draggedItem.dimensions.height;
        
        console.log('📍 Posición inicial:', { positionX, positionY, equipWidth, equipHeight });
        
        // Validar límites estrictos ANTES del snap
        const boundsCheck = this.validateEquipmentBounds(positionX, positionY, equipWidth, equipHeight, false);
        if (!boundsCheck.valid) {
            this.showMessage(boundsCheck.reason, 'warning');
            return;
        }
        
        // Aplicar snap automático
        const snapResult = this.applySnapToPosition(positionX, positionY, equipWidth, equipHeight);
        
        console.log('🧲 Resultado del snap:', snapResult);
        
        // Usar posición con snap
        const finalX = snapResult.x;
        const finalY = snapResult.y;
        
        // Validar posición final después del snap
        const finalBoundsCheck = this.validateEquipmentBounds(finalX, finalY, equipWidth, equipHeight, false);
        if (!finalBoundsCheck.valid) {
            this.showMessage('No se puede colocar el equipamiento en esa posición', 'warning');
            return;
        }
        
        // Mostrar guías visuales si hubo snap
        if (snapResult.snapped) {
            this.showSnapGuides(snapResult);
        }
        
        // Agregar equipamiento al canvas con posición final
        this.addEquipmentToCanvas(this.draggedItem, finalX, finalY);
    }
    
    /**
     * Agregar equipamiento al canvas
     */
    addEquipmentToCanvas(equipment, x, y) {
        const canvas = document.getElementById('foodtruck-canvas');
        const outline = document.querySelector('.foodtruck-outline');
        
        const equipmentDiv = document.createElement('div');
        equipmentDiv.className = 'equipment-item';
        equipmentDiv.dataset.equipmentId = equipment.id;
        equipmentDiv.dataset.x = x;
        equipmentDiv.dataset.y = y;
        
        // Calcular escala actual considerando zoom
        const currentScale = this.baseScale * this.currentZoom;
        
        console.log('➕ Agregando equipamiento al canvas:', {
            equipmentId: equipment.id,
            position: { x, y },
            currentScale: currentScale,
            zoom: this.currentZoom,
            baseScale: this.baseScale
        });
        
        // Calcular tamaño en píxeles (usar height en lugar de depth)
        const width = equipment.dimensions.width * currentScale;
        const height = equipment.dimensions.height * currentScale;
        
        equipmentDiv.style.width = `${width}px`;
        equipmentDiv.style.height = `${height}px`;
        equipmentDiv.style.left = `${x * currentScale}px`;
        equipmentDiv.style.top = `${y * currentScale}px`;
        
        // Crear contenido del equipamiento con botón de eliminar
        equipmentDiv.innerHTML = `
            <span class="equipment-name">${equipment.name}</span>
            <button class="equipment-delete-btn" title="Eliminar equipamiento">
                ✕
            </button>
        `;
        
        // Color basado en tipo de equipamiento
        if (equipment.equipment_type && equipment.equipment_type.color) {
            equipmentDiv.style.backgroundColor = equipment.equipment_type.color;
        } else {
            equipmentDiv.style.backgroundColor = '#e74c3c'; // Color por defecto
        }
        
        // Eventos
        equipmentDiv.addEventListener('click', (e) => {
            e.stopPropagation();
            this.selectEquipment(equipmentDiv, equipment);
        });
        
        // Agregar evento para eliminar
        const deleteBtn = equipmentDiv.querySelector('.equipment-delete-btn');
        deleteBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // Evitar que se active el movimiento
            this.showDeleteConfirmation(equipmentDiv, equipment);
        });
        
        // Hacer el equipamiento movible después de colocarlo
        equipmentDiv.addEventListener('mousedown', this.startMoveEquipment.bind(this));
        
        outline.appendChild(equipmentDiv);
        
        // Actualizar costos
        this.updateCostSummary();
        
        // Actualizar lista de equipamientos
        this.updateEquipmentList();
        
        this.showMessage(`${equipment.name} agregado al Food Truck`, 'success');
        
        // Actualizar zebrado de equipamientos superpuestos
        this.updateOverlappingEquipment();
    }
    
    /**
     * Manejar drop de ventanas y puertas (solo en bordes)
     */
    handleWindowDoorDrop(e) {
        const canvas = document.getElementById('foodtruck-canvas');
        const canvasRect = canvas.getBoundingClientRect();
        const outline = document.querySelector('.foodtruck-outline');
        const outlineRect = outline.getBoundingClientRect();
        
        // Calcular posición del mouse relativa al outline
        const mouseX = e.clientX - outlineRect.left;
        const mouseY = e.clientY - outlineRect.top;
        
        // Convertir a metros
        const currentScale = this.baseScale * this.currentZoom;
        const positionX = mouseX / currentScale;
        const positionY = mouseY / currentScale;
        
        console.log('🚪 Intentando colocar ventana/puerta en:', { positionX, positionY });
        
        // Obtener dimensiones del food truck
        const truckLength = this.currentFoodTruck.dimensions.length;
        const truckWidth = this.currentFoodTruck.dimensions.width;
        
        // Obtener dimensiones por defecto del tipo
        const defaultDims = this.getDefaultDimensionsObject(this.draggedItem.id);
        const itemWidth = defaultDims.width;
        const itemHeight = defaultDims.height;
        
        // Determinar en qué borde colocar
        const snapToBorder = this.snapWindowDoorToBorder(positionX, positionY, itemWidth, itemHeight, truckLength, truckWidth);
        
        if (!snapToBorder.valid) {
            this.showMessage(snapToBorder.reason, 'warning');
            return;
        }
        
        // Colocar en el borde calculado
        this.addWindowDoorToCanvas(this.draggedItem, snapToBorder.x, snapToBorder.y, snapToBorder.side);
        
        // Limpiar drag
        this.draggedItem = null;
        this.draggedItemType = null;
    }
    
    /**
     * Calcular snap de ventana/puerta al borde más cercano
     */
    snapWindowDoorToBorder(x, y, itemWidth, itemHeight, truckLength, truckWidth) {
        const tolerance = 0.5; // 50cm de tolerancia para snap
        
        // Calcular distancias a cada borde
        const distToLeft = x;
        const distToRight = truckLength - x;
        const distToTop = y;
        const distToBottom = truckWidth - y;
        
        // Encontrar el borde más cercano
        const minDist = Math.min(distToLeft, distToRight, distToTop, distToBottom);
        
        let snapPosition = { valid: false };
        
        if (minDist > tolerance) {
            return {
                valid: false,
                reason: 'Las ventanas y puertas deben colocarse cerca de un borde del food truck'
            };
        }
        
        // Snap al borde correspondiente
        if (minDist === distToLeft) {
            // Borde izquierdo - ventana/puerta pegada al borde
            snapPosition = {
                valid: true,
                x: -itemWidth/2, // Mitad fuera, mitad dentro
                y: Math.max(0, Math.min(y - itemHeight/2, truckWidth - itemHeight)),
                side: 'left'
            };
        } else if (minDist === distToRight) {
            // Borde derecho - ventana/puerta pegada al borde
            snapPosition = {
                valid: true,
                x: truckLength - itemWidth/2, // Mitad fuera, mitad dentro
                y: Math.max(0, Math.min(y - itemHeight/2, truckWidth - itemHeight)),
                side: 'right'
            };
        } else if (minDist === distToTop) {
            // Borde superior - ventana/puerta pegada al borde
            snapPosition = {
                valid: true,
                x: Math.max(0, Math.min(x - itemWidth/2, truckLength - itemWidth)),
                y: -itemHeight/2, // Mitad fuera, mitad dentro
                side: 'top'
            };
        } else if (minDist === distToBottom) {
            // Borde inferior - ventana/puerta pegada al borde
            snapPosition = {
                valid: true,
                x: Math.max(0, Math.min(x - itemWidth/2, truckLength - itemWidth)),
                y: truckWidth - itemHeight/2, // Mitad fuera, mitad dentro
                side: 'bottom'
            };
        }
        
        console.log('🎯 Snap calculado:', snapPosition);
        return snapPosition;
    }
    
    /**
     * Agregar ventana/puerta al canvas
     */
    addWindowDoorToCanvas(windowDoor, x, y, side) {
        const outline = document.querySelector('.foodtruck-outline');
        const currentScale = this.baseScale * this.currentZoom;
        
        const windowDoorDiv = document.createElement('div');
        windowDoorDiv.className = 'equipment-item window-door-placed';
        windowDoorDiv.dataset.equipmentId = windowDoor.id;
        windowDoorDiv.dataset.x = x;
        windowDoorDiv.dataset.y = y;
        windowDoorDiv.dataset.side = side;
        
        // Calcular tamaño en píxeles usando dimensiones por defecto
        const defaultDims = this.getDefaultDimensionsObject(windowDoor.id);
        const width = defaultDims.width * currentScale;
        const height = defaultDims.height * currentScale;
        
        windowDoorDiv.style.width = `${width}px`;
        windowDoorDiv.style.height = `${height}px`;
        windowDoorDiv.style.left = `${x * currentScale}px`;
        windowDoorDiv.style.top = `${y * currentScale}px`;
        
        // Solo mostrar texto si está seleccionado, agregar rotación según lado
        const sideEmoji = {
            'left': '⬅️',
            'right': '➡️', 
            'top': '⬆️',
            'bottom': '⬇️'
        };
        
        // Aplicar rotación según el lado
        let rotation = 0;
        
        if (side === 'left' || side === 'right') {
            // Para laterales: rotar 90 grados - la ventana debe ser vertical
            rotation = 90;
            console.log('🔄 Aplicando rotación 90° para lateral:', side);
        } else {
            // Para arriba/abajo: sin rotación - la ventana debe ser horizontal
            rotation = 0;
            console.log('🔄 Sin rotación para lado horizontal:', side);
        }
        
        // Aplicar rotación (sin cambiar dimensiones del div, CSS se encarga)
        windowDoorDiv.style.width = `${width}px`;
        windowDoorDiv.style.height = `${height}px`;
        windowDoorDiv.style.transform = `rotate(${rotation}deg)`;
        windowDoorDiv.style.transformOrigin = 'center center';
        
        console.log('🔄 Rotación aplicada:', {
            side: side,
            rotation: rotation,
            originalWidth: width,
            originalHeight: height,
            finalWidth: finalWidth,
            finalHeight: finalHeight
        });
        
        windowDoorDiv.innerHTML = `
            <span class="window-door-side">${sideEmoji[side]}</span>
            <button class="equipment-delete-btn" title="Eliminar ventana/puerta">
                ✕
            </button>
        `;
        
        // Color basado en tipo
        windowDoorDiv.style.backgroundColor = windowDoor.color || '#6c757d';
        
        // Borde especial para ventanas/puertas
        windowDoorDiv.style.border = '3px solid #2c3e50';
        windowDoorDiv.style.borderRadius = '4px';
        
        // Eventos
        const deleteBtn = windowDoorDiv.querySelector('.equipment-delete-btn');
        deleteBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.showDeleteConfirmation(windowDoorDiv, windowDoor);
        });
        
        windowDoorDiv.addEventListener('click', (e) => {
            e.stopPropagation();
            this.selectEquipment(windowDoorDiv, windowDoor);
        });
        
        // Hacer la ventana/puerta movible después de colocarla
        windowDoorDiv.addEventListener('mousedown', this.startMoveWindowDoor.bind(this));
        
        outline.appendChild(windowDoorDiv);
        
        // Actualizar costos y lista
        this.updateCostSummary();
        this.updateEquipmentList();
        
        this.showMessage(`${windowDoor.name} agregado al borde ${side}`, 'success');
        console.log('🚪 Ventana/puerta agregada:', windowDoor.name, 'lado:', side);
    }
    
    /**
     * Iniciar movimiento de ventana/puerta ya colocada
     */
    startMoveWindowDoor(e) {
        // Solo permitir mover si se hace clic en la ventana/puerta (no en botones)
        if (e.target.tagName === 'BUTTON') {
            return;
        }
        
        e.preventDefault();
        
        const windowDoorElement = e.currentTarget;
        const startX = e.clientX;
        const startY = e.clientY;
        const startLeft = parseInt(windowDoorElement.style.left);
        const startTop = parseInt(windowDoorElement.style.top);
        
        // Obtener datos de la ventana/puerta
        const windowDoorId = windowDoorElement.dataset.equipmentId;
        const windowDoor = this.equipmentList.find(eq => eq.id === windowDoorId);
        
        if (!windowDoor) {
            console.warn('No se encontró ventana/puerta para mover');
            return;
        }
        
        // Seleccionar la ventana/puerta
        this.selectEquipment(windowDoorElement, windowDoor);
        
        console.log('🚪 Iniciando movimiento de ventana/puerta:', windowDoor.name);
        
        // Función de movimiento
        const moveHandler = (moveEvent) => {
            const deltaX = moveEvent.clientX - startX;
            const deltaY = moveEvent.clientY - startY;
            
            const newLeft = startLeft + deltaX;
            const newTop = startTop + deltaY;
            
            // Calcular escala actual
            const currentScale = this.baseScale * this.currentZoom;
            
            // Convertir a metros
            let newX = newLeft / currentScale;
            let newY = newTop / currentScale;
            
            // Obtener dimensiones
            const defaultDims = this.getDefaultDimensionsObject(windowDoor.id);
            const itemWidth = defaultDims.width;
            const itemHeight = defaultDims.height;
            
            // Aplicar snap a bordes (solo para ventanas/puertas)
            const snapToBorder = this.snapWindowDoorToBorder(newX, newY, itemWidth, itemHeight, 
                this.currentFoodTruck.dimensions.length, this.currentFoodTruck.dimensions.width);
            
            if (snapToBorder.valid) {
                // Convertir de vuelta a píxeles
                const finalLeft = snapToBorder.x * currentScale;
                const finalTop = snapToBorder.y * currentScale;
                
                // Aplicar rotación según el nuevo lado
                let rotation = 0;
                
                if (snapToBorder.side === 'left' || snapToBorder.side === 'right') {
                    // Para laterales: rotar 90 grados
                    rotation = 90;
                } else {
                    // Para arriba/abajo: sin rotación
                    rotation = 0;
                }
                
                // Obtener dimensiones base
                const defaultDims = this.getDefaultDimensionsObject(windowDoor.id);
                const baseWidth = defaultDims.width * currentScale;
                const baseHeight = defaultDims.height * currentScale;
                
                windowDoorElement.style.left = `${finalLeft}px`;
                windowDoorElement.style.top = `${finalTop}px`;
                windowDoorElement.style.width = `${baseWidth}px`;
                windowDoorElement.style.height = `${baseHeight}px`;
                windowDoorElement.style.transform = `rotate(${rotation}deg)`;
                windowDoorElement.style.transformOrigin = 'center center';
                windowDoorElement.dataset.x = snapToBorder.x;
                windowDoorElement.dataset.y = snapToBorder.y;
                windowDoorElement.dataset.side = snapToBorder.side;
                
                console.log('🔄 Movimiento - rotación aplicada:', {
                    newSide: snapToBorder.side,
                    rotation: rotation,
                    finalWidth: finalWidth,
                    finalHeight: finalHeight
                });
                
                // Actualizar emoji direccional
                const sideEmoji = {
                    'left': '⬅️',
                    'right': '➡️', 
                    'top': '⬆️',
                    'bottom': '⬇️'
                };
                
                const sideIndicator = windowDoorElement.querySelector('.window-door-side');
                if (sideIndicator) {
                    sideIndicator.textContent = sideEmoji[snapToBorder.side];
                }
            }
        };
        
        // Función para terminar movimiento
        const stopHandler = () => {
            document.removeEventListener('mousemove', moveHandler);
            document.removeEventListener('mouseup', stopHandler);
            console.log('🚪 Movimiento de ventana/puerta terminado');
        };
        
        // Agregar event listeners
        document.addEventListener('mousemove', moveHandler);
        document.addEventListener('mouseup', stopHandler);
    }
    
    /**
     * Detectar y crear zonas de intersección con zebrado
     */
    updateOverlappingEquipment() {
        // Limpiar intersecciones existentes
        const existingIntersections = document.querySelectorAll('.intersection-zone');
        existingIntersections.forEach(zone => zone.remove());
        
        // Limpiar clases overlapping
        const equipmentItems = document.querySelectorAll('.equipment-item');
        equipmentItems.forEach(item => {
            item.classList.remove('overlapping');
        });
        
        const outline = document.querySelector('.foodtruck-outline');
        if (!outline) return;
        
        // Verificar intersecciones entre todos los equipamientos
        for (let i = 0; i < equipmentItems.length; i++) {
            for (let j = i + 1; j < equipmentItems.length; j++) {
                const item1 = equipmentItems[i];
                const item2 = equipmentItems[j];
                
                const rect1 = this.getEquipmentBounds(item1);
                const rect2 = this.getEquipmentBounds(item2);
                
                if (this.isOverlapping(rect1, rect2)) {
                    // Calcular zona de intersección
                    const intersection = this.calculateIntersection(rect1, rect2);
                    if (intersection) {
                        // Crear elemento visual para la intersección
                        this.createIntersectionZone(intersection, [
                            this.getEquipmentColor(item1),
                            this.getEquipmentColor(item2)
                        ]);
                        
                        // Marcar equipamientos como superpuestos
                        item1.classList.add('overlapping');
                        item2.classList.add('overlapping');
                    }
                }
            }
        }
    }
    
    /**
     * Obtener bounds de un equipamiento en metros
     */
    getEquipmentBounds(equipmentElement) {
        const x = parseFloat(equipmentElement.dataset.x);
        const y = parseFloat(equipmentElement.dataset.y);
        const equipmentId = equipmentElement.dataset.equipmentId;
        const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
        
        if (!equipment) return null;
        
        return {
            x: x,
            y: y,
            width: equipment.dimensions.width,
            height: equipment.dimensions.height,
            x2: x + equipment.dimensions.width,
            y2: y + equipment.dimensions.height
        };
    }
    
    /**
     * Verificar si dos rectángulos se superponen
     */
    isOverlapping(rect1, rect2) {
        if (!rect1 || !rect2) return false;
        
        return !(rect1.x2 <= rect2.x || 
                 rect2.x2 <= rect1.x || 
                 rect1.y2 <= rect2.y || 
                 rect2.y2 <= rect1.y);
    }
    
    /**
     * Obtener color de un equipamiento
     */
    getEquipmentColor(equipmentElement) {
        const equipmentId = equipmentElement.dataset.equipmentId;
        const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
        return equipment?.equipment_type?.color || '#6c757d';
    }
    
    /**
     * Calcular área exacta de intersección entre dos rectángulos
     */
    calculateIntersection(rect1, rect2) {
        const left = Math.max(rect1.x, rect2.x);
        const right = Math.min(rect1.x2, rect2.x2);
        const top = Math.max(rect1.y, rect2.y);
        const bottom = Math.min(rect1.y2, rect2.y2);
        
        // Si no hay intersección válida
        if (left >= right || top >= bottom) {
            return null;
        }
        
        return {
            x: left,
            y: top,
            width: right - left,
            height: bottom - top,
            x2: right,
            y2: bottom
        };
    }
    
    /**
     * Crear zona visual de intersección con zebrado
     */
    createIntersectionZone(intersection, colors) {
        const outline = document.querySelector('.foodtruck-outline');
        if (!outline) return;
        
        // Calcular escala actual
        const currentScale = this.baseScale * this.currentZoom;
        
        // Convertir coordenadas de metros a píxeles
        const left = intersection.x * currentScale;
        const top = intersection.y * currentScale;
        const width = intersection.width * currentScale;
        const height = intersection.height * currentScale;
        
        // Crear elemento de intersección
        const intersectionZone = document.createElement('div');
        intersectionZone.className = 'intersection-zone';
        intersectionZone.style.cssText = `
            position: absolute;
            left: ${left}px;
            top: ${top}px;
            width: ${width}px;
            height: ${height}px;
            pointer-events: none;
            z-index: 15;
            border: 2px solid rgba(44, 62, 80, 0.8);
            border-radius: 3px;
        `;
        
        // Aplicar zebrado solo a esta zona
        this.applyZebraPatternToZone(intersectionZone, colors);
        
        outline.appendChild(intersectionZone);
        
        console.log(`🎯 Zona de intersección creada: ${intersection.width.toFixed(2)}m × ${intersection.height.toFixed(2)}m`);
    }
    
    /**
     * Aplicar patrón zebrado a zona de intersección
     */
    applyZebraPatternToZone(zoneElement, colors) {
        if (colors.length < 2) return;
        
        // Crear gradiente zebrado inclinado
        const stripeWidth = 100 / colors.length;
        let gradientStops = [];
        
        colors.forEach((color, index) => {
            const start = index * stripeWidth;
            const end = (index + 1) * stripeWidth;
            
            gradientStops.push(`${color} ${start}%`);
            gradientStops.push(`${color} ${end}%`);
        });
        
        const zebraGradient = `repeating-linear-gradient(
            45deg,
            ${gradientStops.join(', ')}
        )`;
        
        zoneElement.style.background = zebraGradient;
        zoneElement.style.backgroundSize = '15px 15px';
        zoneElement.style.opacity = '0.8';
        
        console.log(`🦓 Zebrado aplicado a zona de intersección con colores:`, colors);
    }
    
    /**
     * Mostrar confirmación personalizada para eliminar equipamiento
     */
    showDeleteConfirmation(equipmentElement, equipment) {
        const modal = document.getElementById('delete-confirmation-modal');
        const message = document.getElementById('delete-confirmation-message');
        const preview = document.getElementById('delete-equipment-preview');
        const confirmBtn = document.getElementById('confirm-delete');
        const cancelBtn = document.getElementById('cancel-delete');
        
        // Configurar mensaje
        message.textContent = `¿Estás seguro de que quieres eliminar "${equipment.name}"?`;
        
        // Configurar preview del equipamiento
        const equipmentColor = equipment.equipment_type?.color || '#6c757d';
        const equipmentEmoji = equipment.equipment_type?.emoji || '📦';
        const equipmentDimensions = `${equipment.dimensions?.width || 0}m × ${equipment.dimensions?.height || 0}m`;
        
        preview.innerHTML = `
            <div class="equipment-preview-icon" style="background-color: ${equipmentColor};">
                ${equipmentEmoji}
            </div>
            <div class="equipment-preview-info">
                <div class="equipment-preview-name">${equipment.name}</div>
                <div class="equipment-preview-details">${equipmentDimensions}</div>
            </div>
        `;
        
        // Mostrar modal
        modal.style.display = 'flex';
        
        // Configurar eventos (limpiar eventos anteriores)
        const newConfirmBtn = confirmBtn.cloneNode(true);
        const newCancelBtn = cancelBtn.cloneNode(true);
        confirmBtn.parentNode.replaceChild(newConfirmBtn, confirmBtn);
        cancelBtn.parentNode.replaceChild(newCancelBtn, cancelBtn);
        
        // Evento confirmar
        newConfirmBtn.addEventListener('click', () => {
            this.hideDeleteConfirmation();
            this.deleteEquipment(equipmentElement, equipment);
        });
        
        // Evento cancelar
        newCancelBtn.addEventListener('click', () => {
            this.hideDeleteConfirmation();
        });
        
        // Cerrar con click en overlay
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                this.hideDeleteConfirmation();
            }
        });
        
        // Cerrar con Escape
        const escapeHandler = (e) => {
            if (e.key === 'Escape') {
                this.hideDeleteConfirmation();
                document.removeEventListener('keydown', escapeHandler);
            }
        };
        document.addEventListener('keydown', escapeHandler);
    }
    
    /**
     * Ocultar modal de confirmación
     */
    hideDeleteConfirmation() {
        const modal = document.getElementById('delete-confirmation-modal');
        modal.style.display = 'none';
    }
    
    /**
     * Eliminar equipamiento del canvas
     */
    deleteEquipment(equipmentElement, equipment) {
        // Remover del DOM
        equipmentElement.remove();
        
        // Actualizar costos
        this.updateCostSummary();
        
        // Limpiar selección si era el equipamiento seleccionado
        if (this.selectedEquipment && this.selectedEquipment.element === equipmentElement) {
            this.selectedEquipment = null;
        }
        
        this.showMessage(`${equipment.name} eliminado del Food Truck`, 'info');
        console.log('🗑️ Equipamiento eliminado:', equipment.name);
        
        // Actualizar lista de equipamientos
        this.updateEquipmentList();
        
        // Actualizar zebrado después de eliminar
        this.updateOverlappingEquipment();
    }
    
    /**
     * Actualizar lista de equipamientos en el panel derecho
     */
    updateEquipmentList() {
        const inventoryContainer = document.getElementById('equipment-inventory');
        if (!inventoryContainer) return;
        
        const equipmentItems = document.querySelectorAll('.equipment-item');
        
        if (equipmentItems.length === 0) {
            inventoryContainer.innerHTML = '<p class="no-equipment">No hay equipamientos agregados</p>';
            return;
        }
        
        // Agrupar equipamientos por tipo
        const equipmentGroups = {};
        
        equipmentItems.forEach(item => {
            const equipmentId = item.dataset.equipmentId;
            const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
            
            if (equipment) {
                const key = equipment.name;
                if (!equipmentGroups[key]) {
                    equipmentGroups[key] = {
                        equipment: equipment,
                        count: 0,
                        elements: []
                    };
                }
                equipmentGroups[key].count++;
                equipmentGroups[key].elements.push(item);
            }
        });
        
        // Generar HTML de la lista
        let listHTML = '';
        Object.values(equipmentGroups).forEach(group => {
            const equipment = group.equipment;
            const color = equipment.equipment_type?.color || '#6c757d';
            const emoji = equipment.equipment_type?.emoji || '📦';
            const dimensions = `${equipment.dimensions?.width || 0}m × ${equipment.dimensions?.height || 0}m`;
            const price = equipment.equipment_type?.pricing?.final_price || 0;
            
            listHTML += `
                <div class="equipment-list-item" data-equipment-name="${equipment.name}">
                    <div class="equipment-icon" style="background-color: ${color};">
                        ${emoji}
                    </div>
                    <div class="equipment-info">
                        <div class="equipment-name">${equipment.name}</div>
                        <div class="equipment-details">${dimensions} • €${price}</div>
                    </div>
                    <div class="equipment-actions">
                        <span class="equipment-count">${group.count}</span>
                        <button class="equipment-remove-btn" onclick="configurator.removeEquipmentFromList('${equipment.name}')" title="Eliminar uno">
                            ✕
                        </button>
                    </div>
                </div>
            `;
        });
        
        inventoryContainer.innerHTML = listHTML;
        
        console.log('📋 Lista de equipamientos actualizada:', Object.keys(equipmentGroups).length, 'tipos');
    }
    
    /**
     * Eliminar un equipamiento desde la lista
     */
    removeEquipmentFromList(equipmentName) {
        const equipmentItems = document.querySelectorAll('.equipment-item');
        
        // Buscar el primer equipamiento con ese nombre
        for (let item of equipmentItems) {
            const equipmentId = item.dataset.equipmentId;
            const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
            
            if (equipment && equipment.name === equipmentName) {
                // Usar la función de eliminación existente
                this.showDeleteConfirmation(item, equipment);
                break;
            }
        }
    }
    
    /**
     * Seleccionar equipamiento en el canvas
     */
    selectEquipment(element, equipment) {
        // Deseleccionar anterior y ocultar texto
        document.querySelectorAll('.equipment-item').forEach(item => {
            item.classList.remove('selected');
            // Ocultar texto de ventanas/puertas no seleccionadas
            if (item.classList.contains('window-door-placed')) {
                const nameSpan = item.querySelector('.equipment-name-temp');
                if (nameSpan) nameSpan.remove();
            }
        });
        
        // Seleccionar actual
        element.classList.add('selected');
        this.selectedEquipment = { element, equipment };
        
        // Mostrar texto solo si es ventana/puerta y está seleccionada
        if (element.classList.contains('window-door-placed')) {
            const nameSpan = document.createElement('span');
            nameSpan.className = 'equipment-name-temp';
            nameSpan.textContent = equipment.name;
            nameSpan.style.cssText = `
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                background: rgba(0, 0, 0, 0.8);
                color: white;
                padding: 2px 6px;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
                pointer-events: none;
                z-index: 20;
            `;
            element.appendChild(nameSpan);
        }
        
        // Mostrar propiedades
        this.showEquipmentProperties(equipment, element);
    }
    
    /**
     * Configurar evento global para deseleccionar
     */
    setupGlobalClickHandler() {
        document.addEventListener('click', (e) => {
            // Si el click no es en un equipamiento, deseleccionar todo
            if (!e.target.closest('.equipment-item') && 
                !e.target.closest('.equipment-card') &&
                !e.target.closest('#equipment-properties')) {
                
                // Deseleccionar todos los equipamientos
                document.querySelectorAll('.equipment-item').forEach(item => {
                    item.classList.remove('selected');
                    // Ocultar texto temporal de ventanas/puertas
                    const nameSpan = item.querySelector('.equipment-name-temp');
                    if (nameSpan) nameSpan.remove();
                });
                
                // Limpiar selección
                this.selectedEquipment = null;
                
                console.log('👆 Click fuera - deseleccionando equipamientos');
            }
        });
    }
    
    /**
     * Mostrar propiedades del equipamiento seleccionado
     */
    showEquipmentProperties(equipment, element) {
        const panel = document.getElementById('properties-panel');
        if (!panel) return;
        
        const x = parseFloat(element.dataset.x);
        const y = parseFloat(element.dataset.y);
        
        panel.innerHTML = `
            <h3>Propiedades</h3>
            <div class=\"equipment-info\">
                <h4>${equipment.name}</h4>
                <p>${equipment.description || 'Sin descripción'}</p>
            </div>
            
            <form id=\"position-form\">
                <div class=\"form-group\">
                    <label for=\"pos-x\">Posición X (m):</label>
                    <input type=\"number\" id=\"pos-x\" class=\"form-control\" value=\"${x.toFixed(2)}\" step=\"0.1\">
                </div>
                
                <div class=\"form-group\">
                    <label for=\"pos-y\">Posición Y (m):</label>
                    <input type=\"number\" id=\"pos-y\" class=\"form-control\" value=\"${y.toFixed(2)}\" step=\"0.1\">
                </div>
                
                <div class=\"form-group\">
                    <label for=\"rotation\">Rotación (°):</label>
                    <input type=\"number\" id=\"rotation\" class=\"form-control\" value=\"0\" min=\"0\" max=\"360\" step=\"15\">
                </div>
                
                <div class=\"form-group\">
                    <button type=\"submit\" class=\"btn btn-primary\">Actualizar</button>
                    <button type=\"button\" class=\"btn btn-danger\" onclick=\"configurator.removeSelectedEquipment()\">Eliminar</button>
                </div>
            </form>
            
            <div class=\"equipment-details-panel\">
                <h4>Detalles Técnicos</h4>
                <p><strong>Dimensiones:</strong> ${equipment.dimensions.width}m x ${equipment.dimensions.height}m</p>
                <p><strong>Peso:</strong> ${equipment.dimensions.weight}kg</p>
                <p><strong>Tipo:</strong> ${equipment.equipment_type ? equipment.equipment_type.emoji + ' ' + equipment.equipment_type.name : 'Sin tipo'}</p>
                ${equipment.equipment_type && equipment.equipment_type.pricing && equipment.equipment_type.pricing.final_price ? 
                    `<p><strong>Precio:</strong> €${equipment.equipment_type.pricing.final_price.toLocaleString()}</p>` : 
                    '<p><strong>Precio:</strong> No definido</p>'
                }
                ${equipment.equipment_type && equipment.equipment_type.supplier ? 
                    `<p><strong>Proveedor:</strong> ${equipment.equipment_type.supplier}</p>` : ''
                }
            </div>
        `;
        
        // Reconfigurar eventos del formulario
        const form = document.getElementById('position-form');
        if (form) {
            form.addEventListener('submit', this.updateEquipmentPosition.bind(this));
        }
    }
    
    /**
     * Actualizar posición del equipamiento
     */
    updateEquipmentPosition(e) {
        e.preventDefault();
        
        if (!this.selectedEquipment) return;
        
        const newX = parseFloat(document.getElementById('pos-x').value);
        const newY = parseFloat(document.getElementById('pos-y').value);
        const rotation = parseFloat(document.getElementById('rotation').value);
        
        const { element, equipment } = this.selectedEquipment;
        
        // Validar posición
        if (newX < 0 || newY < 0 || 
            newX + equipment.dimensions.width > this.currentFoodTruck.dimensions.length ||
            newY + equipment.dimensions.height > this.currentFoodTruck.dimensions.width) {
            this.showMessage('Posición inválida', 'warning');
            return;
        }
        
        // Actualizar posición
        element.dataset.x = newX;
        element.dataset.y = newY;
        element.style.left = `${newX * this.scale}px`;
        element.style.top = `${newY * this.scale}px`;
        element.style.transform = `rotate(${rotation}deg)`;
        
        this.showMessage('Posición actualizada', 'success');
    }
    
    /**
     * Iniciar movimiento de equipamiento ya colocado
     */
    startMoveEquipment(e) {
        // Solo permitir mover si se hace clic en el equipamiento (no en inputs)
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'BUTTON') {
            return;
        }
        
        e.preventDefault();
        
        const equipmentElement = e.currentTarget;
        const startX = e.clientX;
        const startY = e.clientY;
        const startLeft = parseInt(equipmentElement.style.left);
        const startTop = parseInt(equipmentElement.style.top);
        
        // Seleccionar el equipamiento
        const equipmentId = equipmentElement.dataset.equipmentId;
        const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
        if (equipment) {
            this.selectEquipment(equipmentElement, equipment);
        }
        
        // Función para mover
        const moveHandler = (moveEvent) => {
            const deltaX = moveEvent.clientX - startX;
            const deltaY = moveEvent.clientY - startY;
            
            const newLeft = startLeft + deltaX;
            const newTop = startTop + deltaY;
            
            // Calcular escala actual considerando zoom
            const currentScale = this.baseScale * this.currentZoom;
            
            // Convertir a metros para validar
            let newX = newLeft / currentScale;
            let newY = newTop / currentScale;
            
            // Aplicar snap automático
            const snapResult = this.applySnapToPosition(newX, newY, equipment.dimensions.width, equipment.dimensions.height);
            newX = snapResult.x;
            newY = snapResult.y;
            
            // Validar límites estrictos
            const boundsCheck = this.validateEquipmentBounds(newX, newY, equipment.dimensions.width, equipment.dimensions.height, false);
            
            if (boundsCheck.valid) {
                // Convertir de vuelta a píxeles usando la escala actual
                const finalLeft = newX * currentScale;
                const finalTop = newY * currentScale;
                
                equipmentElement.style.left = `${finalLeft}px`;
                equipmentElement.style.top = `${finalTop}px`;
                equipmentElement.dataset.x = newX;
                equipmentElement.dataset.y = newY;
                
                // Mostrar guías si hubo snap
                if (snapResult.snapped) {
                    this.showSnapGuides(snapResult);
                }
                
                // Actualizar panel de propiedades si está seleccionado
                if (this.selectedEquipment && this.selectedEquipment.element === equipmentElement) {
                    const posXInput = document.getElementById('pos-x');
                    const posYInput = document.getElementById('pos-y');
                    if (posXInput) posXInput.value = newX.toFixed(2);
                    if (posYInput) posYInput.value = newY.toFixed(2);
                }
                
                // Actualizar zebrado después del movimiento
                this.updateOverlappingEquipment();
            }
        };
        
        // Función para terminar movimiento
        const stopHandler = () => {
            document.removeEventListener('mousemove', moveHandler);
            document.removeEventListener('mouseup', stopHandler);
            equipmentElement.style.cursor = 'move';
        };
        
        // Agregar event listeners temporales
        document.addEventListener('mousemove', moveHandler);
        document.addEventListener('mouseup', stopHandler);
        
        // Cambiar cursor
        equipmentElement.style.cursor = 'grabbing';
    }
    
    /**
     * Eliminar equipamiento seleccionado
     */
    removeSelectedEquipment() {
        if (!this.selectedEquipment) return;
        
        this.selectedEquipment.element.remove();
        this.selectedEquipment = null;
        
        // Limpiar panel de propiedades
        const panel = document.getElementById('properties-panel');
        if (panel) {
            panel.innerHTML = '<h3>Propiedades</h3><p>Selecciona un equipamiento para ver sus propiedades.</p>';
        }
        
        this.updateCostSummary();
        this.showMessage('Equipamiento eliminado', 'success');
    }
    
    /**
     * Manejar clic en canvas
     */
    handleCanvasClick(e) {
        // Deseleccionar si se hace clic en área vacía
        if (e.target.id === 'foodtruck-canvas' || e.target.classList.contains('foodtruck-outline')) {
            document.querySelectorAll('.equipment-item').forEach(item => {
                item.classList.remove('selected');
            });
            this.selectedEquipment = null;
            
            const panel = document.getElementById('properties-panel');
            if (panel) {
                panel.innerHTML = '<h3>Propiedades</h3><p>Selecciona un equipamiento para ver sus propiedades.</p>';
            }
        }
    }
    
    /**
     * Actualizar resumen de costos
     */
    updateCostSummary() {
        const summary = document.getElementById('cost-summary');
        if (!summary) return;
        
        const equipmentItems = document.querySelectorAll('.equipment-item');
        let totalCost = 0;
        let totalItems = equipmentItems.length;
        
        equipmentItems.forEach(item => {
            const equipmentId = item.dataset.equipmentId; // Mantener como string
            const equipment = this.equipmentList.find(eq => eq.id === equipmentId);
            if (equipment && equipment.equipment_type && equipment.equipment_type.pricing && equipment.equipment_type.pricing.final_price) {
                totalCost += equipment.equipment_type.pricing.final_price;
            }
        });
        
        summary.innerHTML = `
            <div class=\"cost-item\">
                <span>Equipamientos:</span>
                <span>${totalItems}</span>
            </div>
            <div class=\"cost-item\">
                <span>Costo equipamiento:</span>
                <span>€${totalCost.toLocaleString()}</span>
            </div>
            <div class=\"cost-item\">
                <span>Instalación (est.):</span>
                <span>€${(totalCost * 0.15).toLocaleString()}</span>
            </div>
            <div class=\"cost-item cost-total\">
                <span>Total estimado:</span>
                <span>€${(totalCost * 1.15).toLocaleString()}</span>
            </div>
        `;
    }
    
    /**
     * Limpiar canvas
     */
    clearCanvas() {
        if (confirm('¿Estás seguro de que quieres limpiar toda la configuración?')) {
            const outline = document.querySelector('.foodtruck-outline');
            if (outline) {
                outline.querySelectorAll('.equipment-item').forEach(item => item.remove());
            }
            
            this.selectedEquipment = null;
            this.updateCostSummary();
            
            const panel = document.getElementById('properties-panel');
            if (panel) {
                panel.innerHTML = '<h3>Propiedades</h3><p>Selecciona un equipamiento para ver sus propiedades.</p>';
            }
            
            this.showMessage('Canvas limpiado', 'success');
        }
    }
    
    /**
     * Guardar configuración
     */
    async saveConfiguration() {
        if (!this.currentFoodTruck) {
            this.showMessage('Selecciona un Food Truck primero', 'warning');
            return;
        }
        
        const configName = prompt('Nombre de la configuración:');
        if (!configName) return;
        
        const equipmentItems = [];
        document.querySelectorAll('.equipment-item').forEach(item => {
            const equipmentId = item.dataset.equipmentId; // Mantener como string
            const x = parseFloat(item.dataset.x);
            const y = parseFloat(item.dataset.y);
            const rotation = item.style.transform ? 
                parseFloat(item.style.transform.match(/rotate\\(([^)]+)deg\\)/)?.[1] || 0) : 0;
            
            equipmentItems.push({
                equipment_id: equipmentId,
                position_x: x,
                position_y: y,
                rotation: rotation,
                quantity: 1
            });
        });
        
        try {
            // Crear configuración
            const configResponse = await fetch('/api/configurations/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name: configName,
                    foodtruck_id: this.currentFoodTruck.id,
                    description: `Configuración creada el ${new Date().toLocaleDateString()}`
                })
            });
            
            const configData = await configResponse.json();
            
            if (!configData.success) {
                throw new Error(configData.message);
            }
            
            const configurationId = configData.data.id;
            
            // Agregar equipamientos
            for (const item of equipmentItems) {
                const itemResponse = await fetch(`/api/configurations/${configurationId}/items`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(item)
                });
                
                const itemData = await itemResponse.json();
                if (!itemData.success) {
                    console.warn('Error al agregar item:', itemData.message);
                }
            }
            
            this.currentConfiguration = configData.data;
            this.showMessage(`Configuración \"${configName}\" guardada exitosamente`, 'success');
            
        } catch (error) {
            console.error('Error al guardar configuración:', error);
            this.showMessage('Error al guardar la configuración', 'error');
        }
    }
    
    /**
     * Cargar configuración
     */
    async loadConfiguration() {
        // Por ahora, mostrar un prompt simple
        // En una implementación completa, esto sería un modal con lista de configuraciones
        const configId = prompt('ID de la configuración a cargar:');
        if (!configId) return;
        
        try {
            const response = await fetch(`/api/configurations/${configId}`);
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.message);
            }
            
            const configuration = data.data;
            
            // Seleccionar food truck
            const foodtruck = configuration.foodtruck;
            this.selectFoodTruck(foodtruck);
            
            // Limpiar canvas
            this.clearCanvas();
            
            // Agregar equipamientos
            configuration.items.forEach(item => {
                const equipment = item.equipment;
                this.addEquipmentToCanvas(equipment, item.position.x, item.position.y);
                
                // Aplicar rotación si existe
                if (item.position.rotation) {
                    const equipmentElement = document.querySelector(`[data-equipment-id=\"${equipment.id}\"]`);
                    if (equipmentElement) {
                        equipmentElement.style.transform = `rotate(${item.position.rotation}deg)`;
                    }
                }
            });
            
            this.currentConfiguration = configuration;
            this.showMessage(`Configuración \"${configuration.name}\" cargada exitosamente`, 'success');
            
            // Actualizar lista y zebrado después de cargar configuración
            setTimeout(() => {
                this.updateEquipmentList();
                this.updateOverlappingEquipment();
            }, 100);
            
        } catch (error) {
            console.error('Error al cargar configuración:', error);
            this.showMessage('Error al cargar la configuración', 'error');
        }
    }
    
    /**
     * Mostrar mensaje al usuario
     */
    showMessage(message, type = 'info') {
        // Crear elemento de mensaje
        const messageDiv = document.createElement('div');
        messageDiv.className = `alert alert-${type}`;
        messageDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 10000;
            max-width: 300px;
            animation: slideIn 0.3s ease;
        `;
        
        // Color según tipo
        const colors = {
            success: '#27ae60',
            error: '#e74c3c',
            warning: '#f39c12',
            info: '#3498db'
        };
        
        messageDiv.style.backgroundColor = colors[type] || colors.info;
        messageDiv.textContent = message;
        
        document.body.appendChild(messageDiv);
        
        // Remover después de 3 segundos
        setTimeout(() => {
            messageDiv.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                if (messageDiv.parentNode) {
                    messageDiv.parentNode.removeChild(messageDiv);
                }
            }, 300);
        }, 3000);
        
        // Agregar estilos de animación si no existen
        if (!document.getElementById('message-styles')) {
            const style = document.createElement('style');
            style.id = 'message-styles';
            style.textContent = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                @keyframes slideOut {
                    from { transform: translateX(0); opacity: 1; }
                    to { transform: translateX(100%); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }
    }
    
    /**
     * Mostrar indicador de carga
     */
    showLoading(message = 'Cargando...') {
        const loadingDiv = document.createElement('div');
        loadingDiv.id = 'loading-overlay';
        loadingDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 10000;
            color: white;
            font-size: 1.2rem;
        `;
        
        loadingDiv.innerHTML = `
            <div class=\"spinner\"></div>
            <p style=\"margin-top: 1rem;\">${message}</p>
        `;
        
        document.body.appendChild(loadingDiv);
    }
    
    /**
     * Ocultar indicador de carga
     */
    hideLoading() {
        const loadingDiv = document.getElementById('loading-overlay');
        if (loadingDiv) {
            loadingDiv.remove();
        }
    }
}

// Inicializar aplicación cuando se carga la página
let configurator;
document.addEventListener('DOMContentLoaded', () => {
    configurator = new FoodTruckConfigurator();
});
