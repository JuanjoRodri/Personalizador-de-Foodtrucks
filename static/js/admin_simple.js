/**
 * Panel de Administración Simplificado - Conexión directa a Supabase
 */

class SimpleAdminPanel {
    constructor() {
        this.supabaseUrl = 'https://pxnxrtngzwkgnncbxloz.supabase.co';
        this.supabaseKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB4bnhydG5nendrZ25uY2J4bG96Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwOTc5MDUsImV4cCI6MjA3MzY3MzkwNX0.-7aWS2vNLFG2o0OVy47hR7KNmeZY_mhr_VTqurBLsBQ';
        
        this.headers = {
            'apikey': this.supabaseKey,
            'Authorization': `Bearer ${this.supabaseKey}`,
            'Content-Type': 'application/json',
            'Prefer': 'return=representation'
        };
        
        this.currentSection = 'trucks';
        this.init();
    }
    
    async init() {
        try {
            this.showLoading('Cargando panel de administración...');
            this.setupNavigation();
            await this.loadCurrentSection();
            this.hideLoading();
            this.showMessage('Panel de administración listo', 'success');
        } catch (error) {
            console.error('Error al inicializar admin:', error);
            this.showMessage('Error al cargar el panel de administración', 'error');
        }
    }
    
    setupNavigation() {
        const navButtons = document.querySelectorAll('.nav-btn');
        navButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                const section = btn.dataset.section;
                this.switchSection(section);
            });
        });
        
        // Configurar botones de agregar
        this.setupAddButtons();
    }
    
    setupAddButtons() {
        const addTruckBtn = document.getElementById('add-truck-btn');
        if (addTruckBtn) {
            addTruckBtn.addEventListener('click', () => this.showCreateForm('truck'));
        }
        
        const addTypeBtn = document.getElementById('add-equipment-type-btn');
        if (addTypeBtn) {
            addTypeBtn.addEventListener('click', () => this.showCreateForm('equipment-type'));
        }
        
        const addVariantBtn = document.getElementById('add-variant-btn');
        if (addVariantBtn) {
            addVariantBtn.addEventListener('click', () => this.showCreateForm('variant'));
        }
    }
    
    switchSection(section) {
        document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelector(`[data-section="${section}"]`).classList.add('active');
        
        document.querySelectorAll('.admin-section').forEach(sec => sec.classList.remove('active'));
        document.getElementById(`${section}-section`).classList.add('active');
        
        this.currentSection = section;
        this.loadCurrentSection();
    }
    
    async loadCurrentSection() {
        switch (this.currentSection) {
            case 'trucks':
                await this.loadTruckModels();
                break;
            case 'equipment-types':
                await this.loadEquipmentTypes();
                break;
            case 'equipment-variants':
                await this.loadEquipmentVariants();
                break;
            case 'projects':
                await this.loadProjects();
                break;
        }
    }
    
    async loadTruckModels() {
        try {
            const response = await fetch(`${this.supabaseUrl}/rest/v1/truck_models`, {
                headers: this.headers
            });
            
            const trucks = await response.json();
            this.renderTruckModelsTable(trucks);
        } catch (error) {
            console.error('Error cargando modelos:', error);
            this.showMessage('Error al cargar modelos de camiones', 'error');
        }
    }
    
    renderTruckModelsTable(trucks) {
        const tbody = document.querySelector('#trucks-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        trucks.forEach(truck => {
            const row = document.createElement('tr');
            
            const dimensions = truck.dimensions || {};
            
            row.innerHTML = `
                <td><code>${truck.id}</code></td>
                <td><strong>${truck.name}</strong></td>
                <td>${dimensions.length || 0}m × ${dimensions.width || 0}m × ${dimensions.height || 0}m</td>
                <td>${truck.base_weight || 0} kg</td>
                <td>${truck.axles?.count || 0} ejes</td>
                <td>${dimensions.cornerRadius || 0}m</td>
                <td>€${(truck.final_price || 0).toLocaleString()}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="adminSimple.editItem('truck', '${truck.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="adminSimple.deleteItem('truck_models', '${truck.id}', '${truck.name}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📊 ${trucks.length} modelos de camiones cargados`);
    }
    
    async loadEquipmentTypes() {
        try {
            const response = await fetch(`${this.supabaseUrl}/rest/v1/equipment_types`, {
                headers: this.headers
            });
            
            const types = await response.json();
            this.renderEquipmentTypesTable(types);
        } catch (error) {
            console.error('Error cargando tipos:', error);
            this.showMessage('Error al cargar tipos de equipamiento', 'error');
        }
    }
    
    renderEquipmentTypesTable(types) {
        const tbody = document.querySelector('#equipment-types-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        types.forEach(type => {
            const row = document.createElement('tr');
            
            row.innerHTML = `
                <td><code>${type.id}</code></td>
                <td style="font-size: 1.2rem;">${type.emoji}</td>
                <td><strong>${type.name}</strong></td>
                <td>
                    <div style="display: flex; align-items: center; gap: 0.5rem;">
                        <div style="width: 20px; height: 20px; background: ${type.color}; border-radius: 4px;"></div>
                        <code>${type.color}</code>
                    </div>
                </td>
                <td>€${(type.final_price || 0).toLocaleString()}</td>
                <td>${type.profit_margin || 0}%</td>
                <td>${type.supplier || 'Sin proveedor'}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="adminSimple.editItem('equipment-type', '${type.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="adminSimple.deleteItem('equipment_types', '${type.id}', '${type.name}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📂 ${types.length} tipos de equipamiento cargados`);
    }
    
    async loadEquipmentVariants() {
        try {
            // Cargar variantes y tipos en paralelo
            const [variantsResponse, typesResponse] = await Promise.all([
                fetch(`${this.supabaseUrl}/rest/v1/equipment_variants`, { headers: this.headers }),
                fetch(`${this.supabaseUrl}/rest/v1/equipment_types`, { headers: this.headers })
            ]);
            
            const variants = await variantsResponse.json();
            const types = await typesResponse.json();
            
            this.renderEquipmentVariantsGrouped(variants, types);
        } catch (error) {
            console.error('Error cargando variantes:', error);
            this.showMessage('Error al cargar variantes de equipamiento', 'error');
        }
    }
    
    renderEquipmentVariantsTable(variants) {
        const tbody = document.querySelector('#variants-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        variants.forEach(variant => {
            const row = document.createElement('tr');
            
            row.innerHTML = `
                <td><code>${variant.id}</code></td>
                <td><strong>${variant.name}</strong></td>
                <td>${variant.equipment_type_id}</td>
                <td>${variant.width || 0}m × ${variant.height || 0}m</td>
                <td>${variant.weight || 0} kg</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="adminSimple.editItem('variant', '${variant.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="adminSimple.deleteItem('equipment_variants', '${variant.id}', '${variant.name}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`🔧 ${variants.length} variantes de equipamiento cargadas`);
    }
    
    renderEquipmentVariantsGrouped(variants, types) {
        const container = document.querySelector('#equipment-variants-section .data-table-container');
        if (!container) return;
        
        // Crear mapa de tipos para acceso rápido
        const typesMap = {};
        types.forEach(type => {
            typesMap[type.id] = type;
        });
        
        // Agrupar variantes por tipo
        const variantsByType = {};
        variants.forEach(variant => {
            const typeId = variant.equipment_type_id;
            if (!variantsByType[typeId]) {
                variantsByType[typeId] = [];
            }
            variantsByType[typeId].push(variant);
        });
        
        // Crear HTML agrupado
        let groupedHTML = `
            <div class="variants-grouped-container">
                <div class="variants-header">
                    <h3>⚙️ Variantes Agrupadas por Tipo</h3>
                </div>
        `;
        
        // Renderizar cada grupo
        Object.keys(variantsByType).forEach(typeId => {
            const type = typesMap[typeId];
            const typeVariants = variantsByType[typeId];
            
            if (!type) return; // Skip si no se encuentra el tipo
            
            const groupId = `group-${typeId}`;
            
            groupedHTML += `
                <div class="variant-group">
                    <div class="group-header" onclick="adminSimple.toggleGroup('${groupId}')">
                        <div class="group-info">
                            <span class="group-emoji" style="font-size: 1.2rem;">${type.emoji}</span>
                            <span class="group-name">${type.name}</span>
                            <span class="group-count">(${typeVariants.length} variantes)</span>
                        </div>
                        <div class="group-toggle">
                            <span id="toggle-${groupId}" class="toggle-icon">▼</span>
                        </div>
                    </div>
                    
                    <div id="${groupId}" class="group-content">
                        <table class="variants-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Nombre</th>
                                    <th>Dimensiones</th>
                                    <th>Peso</th>
                                    <th>Acciones</th>
                                </tr>
                            </thead>
                            <tbody>
            `;
            
            // Agregar variantes del grupo
            typeVariants.forEach(variant => {
                groupedHTML += `
                    <tr>
                        <td><code>${variant.id}</code></td>
                        <td><strong>${variant.name}</strong></td>
                        <td>${variant.width || 0}m × ${variant.height || 0}m</td>
                        <td>${variant.weight || 0} kg</td>
                        <td>
                            <div class="action-buttons">
                                <button class="btn-icon btn-edit" onclick="adminSimple.editItem('variant', '${variant.id}')" title="Editar">
                                    ✏️
                                </button>
                                <button class="btn-icon btn-delete" onclick="adminSimple.deleteItem('equipment_variants', '${variant.id}', '${variant.name}')" title="Eliminar">
                                    🗑️
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            });
            
            groupedHTML += `
                            </tbody>
                        </table>
                    </div>
                </div>
            `;
        });
        
        groupedHTML += `</div>`;
        
        // Reemplazar contenido
        container.innerHTML = groupedHTML;
        
        console.log(`🔧 ${variants.length} variantes agrupadas en ${Object.keys(variantsByType).length} tipos`);
    }
    
    toggleGroup(groupId) {
        const groupContent = document.getElementById(groupId);
        const toggleIcon = document.getElementById(`toggle-${groupId}`);
        
        if (groupContent && toggleIcon) {
            if (groupContent.style.display === 'none') {
                groupContent.style.display = 'block';
                toggleIcon.textContent = '▼';
                groupContent.style.animation = 'slideDown 0.3s ease';
            } else {
                groupContent.style.display = 'none';
                toggleIcon.textContent = '▶';
            }
        }
    }
    
    async loadProjects() {
        try {
            const response = await fetch(`${this.supabaseUrl}/rest/v1/projects`, {
                headers: this.headers
            });
            
            const projects = await response.json();
            this.renderProjectsTable(projects);
        } catch (error) {
            console.error('Error cargando proyectos:', error);
            this.showMessage('Error al cargar proyectos', 'error');
        }
    }
    
    renderProjectsTable(projects) {
        const tbody = document.querySelector('#projects-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        projects.forEach(project => {
            const row = document.createElement('tr');
            
            const equipment = project.equipment || [];
            const createdDate = new Date(project.created_date).toLocaleDateString();
            
            row.innerHTML = `
                <td><code>${project.id}</code></td>
                <td><strong>${project.client_name}</strong></td>
                <td>${project.truck_model}</td>
                <td>
                    <span class="badge badge-info">${equipment.length} items</span>
                </td>
                <td>${createdDate}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-view" onclick="adminSimple.viewProject('${project.id}')" title="Ver">
                            👁️
                        </button>
                        <button class="btn-icon btn-delete" onclick="adminSimple.deleteItem('projects', '${project.id}', '${project.client_name}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📋 ${projects.length} proyectos cargados`);
    }
    
    // ========== CRUD FUNCTIONS ==========
    
    async editItem(type, id) {
        try {
            this.showLoading('Cargando datos para edición...');
            
            let data = null;
            let table = '';
            
            // Obtener datos del item a editar
            if (type === 'truck') {
                table = 'truck_models';
            } else if (type === 'equipment-type') {
                table = 'equipment_types';
            } else if (type === 'variant') {
                table = 'equipment_variants';
            }
            
            const response = await fetch(`${this.supabaseUrl}/rest/v1/${table}?id=eq.${id}`, {
                headers: this.headers
            });
            
            const items = await response.json();
            
            this.hideLoading();
            
            if (items && items.length > 0) {
                data = items[0];
                this.showEditForm(type, data);
            } else {
                this.showMessage('Item no encontrado', 'error');
            }
            
        } catch (error) {
            this.hideLoading();
            console.error('Error cargando item para edición:', error);
            this.showMessage('Error al cargar datos para edición', 'error');
        }
    }
    
    showEditForm(type, data) {
        let formHTML = '';
        
        if (type === 'truck') {
            const dimensions = data.dimensions || {};
            
            formHTML = `
                <h3>✏️ Editar Modelo de Camión</h3>
                <form id="edit-truck-form">
                    <div style="margin-bottom: 1rem;">
                        <label>ID:</label>
                        <input type="text" id="edit-truck-id" class="form-control" value="${data.id}" readonly>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="edit-truck-name" class="form-control" value="${data.name || ''}" required>
                        </div>
                        <div>
                            <label>Peso base (kg):</label>
                            <input type="number" id="edit-truck-weight" class="form-control" value="${data.base_weight || 0}" min="500" max="5000">
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Longitud (m):</label>
                            <input type="number" id="edit-truck-length" class="form-control" value="${dimensions.length || 0}" step="0.1" min="3" max="12">
                        </div>
                        <div>
                            <label>Ancho (m):</label>
                            <input type="number" id="edit-truck-width" class="form-control" value="${dimensions.width || 0}" step="0.1" min="1.8" max="3.5">
                        </div>
                        <div>
                            <label>Alto (m):</label>
                            <input type="number" id="edit-truck-height" class="form-control" value="${dimensions.height || 0}" step="0.1" min="2" max="4">
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Radio esquinas (m):</label>
                            <input type="number" id="edit-truck-radius" class="form-control" value="${dimensions.cornerRadius || 0}" step="0.05" min="0" max="1.5">
                        </div>
                        <div>
                            <label>Precio final (€):</label>
                            <input type="number" id="edit-truck-price" class="form-control" value="${data.final_price || 0}" step="100" min="0">
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 1rem;">
                        <label>Descripción:</label>
                        <textarea id="edit-truck-description" class="form-control" rows="2">${data.description || ''}</textarea>
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">💾 Guardar Cambios</button>
                        <button type="button" onclick="adminSimple.hideEditForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
        } else if (type === 'equipment-type') {
            formHTML = `
                <h3>✏️ Editar Tipo de Equipamiento</h3>
                <form id="edit-type-form">
                    <div style="margin-bottom: 1rem;">
                        <label>ID:</label>
                        <input type="text" id="edit-type-id" class="form-control" value="${data.id}" readonly>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="edit-type-name" class="form-control" value="${data.name || ''}" required>
                        </div>
                        <div>
                            <label>Emoji:</label>
                            <input type="text" id="edit-type-emoji" class="form-control" value="${data.emoji || '⚙️'}" maxlength="2">
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Color:</label>
                            <input type="color" id="edit-type-color" class="form-control" value="${data.color || '#3498db'}">
                        </div>
                        <div>
                            <label>Precio (€):</label>
                            <input type="number" id="edit-type-price" class="form-control" value="${data.final_price || 0}" step="10" min="0">
                        </div>
                        <div>
                            <label>Margen (%):</label>
                            <input type="number" id="edit-type-margin" class="form-control" value="${data.profit_margin || 25}" step="5" min="0" max="100">
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 1rem;">
                        <label>Proveedor:</label>
                        <input type="text" id="edit-type-supplier" class="form-control" value="${data.supplier || ''}">
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">💾 Guardar Cambios</button>
                        <button type="button" onclick="adminSimple.hideEditForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
        } else if (type === 'variant') {
            formHTML = `
                <h3>✏️ Editar Variante de Equipamiento</h3>
                <form id="edit-variant-form">
                    <div style="margin-bottom: 1rem;">
                        <label>ID:</label>
                        <input type="text" id="edit-variant-id" class="form-control" value="${data.id}" readonly>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="edit-variant-name" class="form-control" value="${data.name || ''}" required>
                        </div>
                        <div>
                            <label>Tipo:</label>
                            <input type="text" id="edit-variant-type" class="form-control" value="${data.equipment_type_id}" readonly>
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Ancho (m):</label>
                            <input type="number" id="edit-variant-width" class="form-control" value="${data.width || 0}" step="0.1" min="0.1" max="5">
                        </div>
                        <div>
                            <label>Alto (m):</label>
                            <input type="number" id="edit-variant-height" class="form-control" value="${data.height || 0}" step="0.1" min="0.1" max="3">
                        </div>
                        <div>
                            <label>Peso (kg):</label>
                            <input type="number" id="edit-variant-weight" class="form-control" value="${data.weight || 0}" step="1" min="1" max="1000">
                        </div>
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">💾 Guardar Cambios</button>
                        <button type="button" onclick="adminSimple.hideEditForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
        }
        
        // Mostrar el formulario de edición
        const container = document.querySelector('.admin-container');
        let formContainer = document.getElementById('edit-form-container');
        
        if (!formContainer) {
            formContainer = document.createElement('div');
            formContainer.id = 'edit-form-container';
            formContainer.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.7);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
            `;
            document.body.appendChild(formContainer);
        }
        
        formContainer.innerHTML = `
            <div style="
                background: white;
                padding: 2rem;
                border-radius: 12px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                max-width: 600px;
                width: 90%;
                max-height: 80vh;
                overflow-y: auto;
            ">
                ${formHTML}
            </div>
        `;
        
        formContainer.style.display = 'flex';
        
        // Configurar evento del formulario
        this.setupEditFormEvents(type, data);
    }
    
    setupEditFormEvents(type, originalData) {
        const form = document.getElementById(`edit-${type}-form`);
        
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.updateItem(type, originalData.id);
            });
        }
    }
    
    async updateItem(type, id) {
        try {
            this.showLoading('Guardando cambios...');
            
            let data = {};
            let table = '';
            
            if (type === 'truck') {
                data = {
                    name: document.getElementById('edit-truck-name').value,
                    base_weight: parseInt(document.getElementById('edit-truck-weight').value),
                    description: document.getElementById('edit-truck-description').value,
                    dimensions: {
                        length: parseFloat(document.getElementById('edit-truck-length').value),
                        width: parseFloat(document.getElementById('edit-truck-width').value),
                        height: parseFloat(document.getElementById('edit-truck-height').value),
                        cornerRadius: parseFloat(document.getElementById('edit-truck-radius').value)
                    },
                    final_price: parseFloat(document.getElementById('edit-truck-price').value)
                };
                table = 'truck_models';
                
            } else if (type === 'equipment-type') {
                data = {
                    name: document.getElementById('edit-type-name').value,
                    emoji: document.getElementById('edit-type-emoji').value,
                    color: document.getElementById('edit-type-color').value,
                    final_price: parseFloat(document.getElementById('edit-type-price').value),
                    profit_margin: parseFloat(document.getElementById('edit-type-margin').value),
                    supplier: document.getElementById('edit-type-supplier').value
                };
                table = 'equipment_types';
                
            } else if (type === 'variant') {
                data = {
                    name: document.getElementById('edit-variant-name').value,
                    width: parseFloat(document.getElementById('edit-variant-width').value),
                    height: parseFloat(document.getElementById('edit-variant-height').value),
                    weight: parseInt(document.getElementById('edit-variant-weight').value)
                };
                table = 'equipment_variants';
            }
            
            const response = await fetch(`${this.supabaseUrl}/rest/v1/${table}?id=eq.${id}`, {
                method: 'PATCH',
                headers: this.headers,
                body: JSON.stringify(data)
            });
            
            this.hideLoading();
            
            if (response.status >= 200 && response.status < 300) {
                this.showMessage('Cambios guardados exitosamente', 'success');
                this.hideEditForm();
                await this.loadCurrentSection();
            } else {
                const errorText = await response.text();
                throw new Error(`HTTP ${response.status}: ${errorText}`);
            }
            
        } catch (error) {
            this.hideLoading();
            console.error('Error actualizando item:', error);
            this.showMessage(`Error al guardar cambios: ${error.message}`, 'error');
        }
    }
    
    hideEditForm() {
        const formContainer = document.getElementById('edit-form-container');
        if (formContainer) {
            formContainer.style.display = 'none';
        }
    }
    
    async viewProject(projectId) {
        try {
            const response = await fetch(`${this.supabaseUrl}/rest/v1/projects?id=eq.${projectId}`, {
                headers: this.headers
            });
            
            const projects = await response.json();
            
            if (projects && projects.length > 0) {
                const project = projects[0];
                
                alert(`📋 Proyecto: ${project.client_name}
                
🚚 Camión: ${project.truck_model}
📐 Dimensiones: ${project.truck_length}m x ${project.truck_width}m x ${project.truck_height}m
⚖️ Peso: ${project.total_weight} kg
⚙️ Equipamientos: ${project.equipment_count}
🪟 Ventanas: ${project.window_count}
📅 Creado: ${new Date(project.created_date).toLocaleDateString()}`);
            } else {
                this.showMessage('Proyecto no encontrado', 'error');
            }
        } catch (error) {
            console.error('Error viendo proyecto:', error);
            this.showMessage('Error al cargar proyecto', 'error');
        }
    }
    
    async deleteItem(table, id, name) {
        if (confirm(`¿Estás seguro de que quieres eliminar "${name}"?\n\n⚠️ Esta acción no se puede deshacer.`)) {
            try {
                this.showLoading('Eliminando...');
                
                const response = await fetch(`${this.supabaseUrl}/rest/v1/${table}?id=eq.${id}`, {
                    method: 'DELETE',
                    headers: this.headers
                });
                
                this.hideLoading();
                
                if (response.status_code !== 404 && (response.status_code < 200 || response.status_code >= 300)) {
                    throw new Error(`HTTP ${response.status_code}`);
                }
                
                this.showMessage(`"${name}" eliminado exitosamente`, 'success');
                await this.loadCurrentSection();
                
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando:', error);
                this.showMessage(`Error al eliminar "${name}"`, 'error');
            }
        }
    }
    
    showCreateForm(type) {
        let formHTML = '';
        
        if (type === 'truck') {
            formHTML = `
                <h3>🚚 Crear Nuevo Modelo de Camión</h3>
                <form id="create-truck-form">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>ID:</label>
                            <input type="text" id="new-truck-id" class="form-control" placeholder="ej: remolque_7x25_2ejes" required>
                        </div>
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="new-truck-name" class="form-control" placeholder="ej: Remolque 7x2.5m - 2 Ejes" required>
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Longitud (m):</label>
                            <input type="number" id="new-truck-length" class="form-control" step="0.1" min="3" max="12" value="5.0">
                        </div>
                        <div>
                            <label>Ancho (m):</label>
                            <input type="number" id="new-truck-width" class="form-control" step="0.1" min="1.8" max="3.5" value="2.4">
                        </div>
                        <div>
                            <label>Alto (m):</label>
                            <input type="number" id="new-truck-height" class="form-control" step="0.1" min="2" max="4" value="2.8">
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Radio esquinas (m):</label>
                            <input type="number" id="new-truck-radius" class="form-control" step="0.05" min="0" max="1.5" value="0.15">
                        </div>
                        <div>
                            <label>Peso base (kg):</label>
                            <input type="number" id="new-truck-weight" class="form-control" step="50" min="500" max="5000" value="1200">
                        </div>
                        <div>
                            <label>Número de ejes:</label>
                            <select id="new-truck-axles" class="form-control">
                                <option value="1">1 Eje</option>
                                <option value="2" selected>2 Ejes</option>
                                <option value="3">3 Ejes</option>
                            </select>
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 1rem;">
                        <label>Descripción:</label>
                        <textarea id="new-truck-description" class="form-control" rows="2" placeholder="Descripción del modelo"></textarea>
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">✨ Crear Modelo</button>
                        <button type="button" onclick="adminSimple.hideCreateForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
        } else if (type === 'equipment-type') {
            formHTML = `
                <h3>📂 Crear Nuevo Tipo de Equipamiento</h3>
                <form id="create-type-form">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>ID:</label>
                            <input type="text" id="new-type-id" class="form-control" placeholder="ej: horno" required>
                        </div>
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="new-type-name" class="form-control" placeholder="ej: Horno" required>
                        </div>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Emoji:</label>
                            <input type="text" id="new-type-emoji" class="form-control" placeholder="🔥" maxlength="2" value="⚙️">
                        </div>
                        <div>
                            <label>Color:</label>
                            <input type="color" id="new-type-color" class="form-control" value="#3498db">
                        </div>
                        <div>
                            <label>Precio (€):</label>
                            <input type="number" id="new-type-price" class="form-control" step="10" min="0" value="1000">
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 1rem;">
                        <label>Proveedor:</label>
                        <input type="text" id="new-type-supplier" class="form-control" placeholder="Nombre del proveedor">
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">✨ Crear Tipo</button>
                        <button type="button" onclick="adminSimple.hideCreateForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
        } else if (type === 'variant') {
            formHTML = `
                <h3>⚙️ Crear Nueva Variante de Equipamiento</h3>
                <form id="create-variant-form">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>ID:</label>
                            <input type="text" id="new-variant-id" class="form-control" placeholder="ej: plancha_industrial_120" required>
                        </div>
                        <div>
                            <label>Nombre:</label>
                            <input type="text" id="new-variant-name" class="form-control" placeholder="ej: Plancha Industrial 120cm" required>
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 1rem;">
                        <label>Tipo de Equipamiento:</label>
                        <select id="new-variant-type" class="form-control" required>
                            <option value="">Selecciona un tipo...</option>
                        </select>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div>
                            <label>Ancho (m):</label>
                            <input type="number" id="new-variant-width" class="form-control" step="0.1" min="0.1" max="5" value="1.0">
                        </div>
                        <div>
                            <label>Alto (m):</label>
                            <input type="number" id="new-variant-height" class="form-control" step="0.1" min="0.1" max="3" value="0.8">
                        </div>
                        <div>
                            <label>Peso (kg):</label>
                            <input type="number" id="new-variant-weight" class="form-control" step="1" min="1" max="1000" value="50">
                        </div>
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn btn-primary">✨ Crear Variante</button>
                        <button type="button" onclick="adminSimple.hideCreateForm()" class="btn btn-secondary">❌ Cancelar</button>
                    </div>
                </form>
            `;
            
            // Cargar tipos disponibles para el select
            this.loadTypesForSelect();
        }
        
        // Mostrar el formulario
        const container = document.querySelector('.admin-container');
        let formContainer = document.getElementById('create-form-container');
        
        if (!formContainer) {
            formContainer = document.createElement('div');
            formContainer.id = 'create-form-container';
            formContainer.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.7);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
            `;
            document.body.appendChild(formContainer);
        }
        
        formContainer.innerHTML = `
            <div style="
                background: white;
                padding: 2rem;
                border-radius: 12px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                max-width: 600px;
                width: 90%;
                max-height: 80vh;
                overflow-y: auto;
            ">
                ${formHTML}
            </div>
        `;
        
        formContainer.style.display = 'flex';
        
        // Configurar evento del formulario
        this.setupCreateFormEvents(type);
    }
    
    async loadTypesForSelect() {
        try {
            const response = await fetch(`${this.supabaseUrl}/rest/v1/equipment_types`, {
                headers: this.headers
            });
            
            const types = await response.json();
            const select = document.getElementById('new-variant-type');
            
            if (select) {
                types.forEach(type => {
                    const option = document.createElement('option');
                    option.value = type.id;
                    option.textContent = `${type.emoji} ${type.name}`;
                    select.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error cargando tipos para select:', error);
        }
    }
    
    setupCreateFormEvents(type) {
        const form = document.getElementById(`create-${type}-form`) || 
                     document.getElementById(`create-type-form`) || 
                     document.getElementById(`create-variant-form`);
        
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.createItem(type);
            });
        }
    }
    
    async createItem(type) {
        try {
            this.showLoading('Creando...');
            
            let data = {};
            let table = '';
            
            if (type === 'truck') {
                data = {
                    id: document.getElementById('new-truck-id').value,
                    name: document.getElementById('new-truck-name').value,
                    description: document.getElementById('new-truck-description').value,
                    base_weight: parseInt(document.getElementById('new-truck-weight').value),
                    dimensions: {
                        length: parseFloat(document.getElementById('new-truck-length').value),
                        width: parseFloat(document.getElementById('new-truck-width').value),
                        height: parseFloat(document.getElementById('new-truck-height').value),
                        cornerRadius: parseFloat(document.getElementById('new-truck-radius').value)
                    },
                    axles: {
                        count: parseInt(document.getElementById('new-truck-axles').value),
                        positions: []
                    },
                    final_price: 0,
                    price_per_m2: 1500
                };
                table = 'truck_models';
                
            } else if (type === 'equipment-type') {
                data = {
                    id: document.getElementById('new-type-id').value,
                    name: document.getElementById('new-type-name').value,
                    emoji: document.getElementById('new-type-emoji').value,
                    color: document.getElementById('new-type-color').value,
                    final_price: parseFloat(document.getElementById('new-type-price').value),
                    profit_margin: 25,
                    supplier: document.getElementById('new-type-supplier').value || '',
                    installation_notes: ''
                };
                table = 'equipment_types';
                
            } else if (type === 'variant') {
                data = {
                    id: document.getElementById('new-variant-id').value,
                    name: document.getElementById('new-variant-name').value,
                    equipment_type_id: document.getElementById('new-variant-type').value,
                    width: parseFloat(document.getElementById('new-variant-width').value),
                    height: parseFloat(document.getElementById('new-variant-height').value),
                    weight: parseInt(document.getElementById('new-variant-weight').value)
                };
                table = 'equipment_variants';
            }
            
            const response = await fetch(`${this.supabaseUrl}/rest/v1/${table}`, {
                method: 'POST',
                headers: this.headers,
                body: JSON.stringify(data)
            });
            
            this.hideLoading();
            
            if (response.status_code < 200 || response.status_code >= 300) {
                const errorText = await response.text();
                throw new Error(`HTTP ${response.status_code}: ${errorText}`);
            }
            
            this.showMessage(`${data.name} creado exitosamente`, 'success');
            this.hideCreateForm();
            await this.loadCurrentSection();
            
        } catch (error) {
            this.hideLoading();
            console.error('Error creando item:', error);
            this.showMessage(`Error al crear: ${error.message}`, 'error');
        }
    }
    
    hideCreateForm() {
        const formContainer = document.getElementById('create-form-container');
        if (formContainer) {
            formContainer.style.display = 'none';
        }
    }
    
    // ========== UTILITY FUNCTIONS ==========
    
    showMessage(message, type = 'info') {
        const messageDiv = document.createElement('div');
        messageDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 10001;
            max-width: 350px;
            animation: slideIn 0.3s ease;
        `;
        
        const colors = {
            success: '#27ae60',
            error: '#e74c3c',
            warning: '#f39c12',
            info: '#3498db'
        };
        
        messageDiv.style.backgroundColor = colors[type] || colors.info;
        messageDiv.textContent = message;
        
        document.body.appendChild(messageDiv);
        
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.parentNode.removeChild(messageDiv);
            }
        }, 4000);
    }
    
    showLoading(message = 'Cargando...') {
        let loadingDiv = document.getElementById('admin-loading');
        
        if (!loadingDiv) {
            loadingDiv = document.createElement('div');
            loadingDiv.id = 'admin-loading';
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
                z-index: 10002;
                color: white;
                font-size: 1.2rem;
            `;
            document.body.appendChild(loadingDiv);
        }
        
        loadingDiv.innerHTML = `
            <div class="spinner"></div>
            <p style="margin-top: 1rem;">${message}</p>
        `;
        
        loadingDiv.style.display = 'flex';
    }
    
    hideLoading() {
        const loadingDiv = document.getElementById('admin-loading');
        if (loadingDiv) {
            loadingDiv.style.display = 'none';
        }
    }
}

// Inicializar panel simplificado
let adminSimple;
document.addEventListener('DOMContentLoaded', () => {
    adminSimple = new SimpleAdminPanel();
});
