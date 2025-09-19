/**
 * Panel de Administración - JavaScript
 * Gestiona todas las operaciones CRUD de la aplicación
 */

class AdminPanel {
    constructor() {
        this.currentSection = 'trucks';
        this.currentEditItem = null;
        this.currentEditType = null;
        
        this.init();
    }
    
    async init() {
        try {
            this.showLoading('Cargando panel de administración...');
            
            // Configurar navegación
            this.setupNavigation();
            
            // Cargar datos iniciales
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
        
        // Modal events
        const closeModal = document.getElementById('close-modal');
        const cancelEdit = document.getElementById('cancel-edit');
        const saveChanges = document.getElementById('save-changes');
        
        if (closeModal) {
            closeModal.addEventListener('click', this.closeModal.bind(this));
        }
        
        if (cancelEdit) {
            cancelEdit.addEventListener('click', this.closeModal.bind(this));
        }
        
        if (saveChanges) {
            saveChanges.addEventListener('click', this.saveChanges.bind(this));
        }
        
        // Botones de agregar
        const addTruckBtn = document.getElementById('add-truck-btn');
        if (addTruckBtn) {
            addTruckBtn.addEventListener('click', this.addTruckModel.bind(this));
        }
        
        const addEquipmentTypeBtn = document.getElementById('add-equipment-type-btn');
        if (addEquipmentTypeBtn) {
            addEquipmentTypeBtn.addEventListener('click', this.addEquipmentType.bind(this));
        }
        
        const addVariantBtn = document.getElementById('add-variant-btn');
        if (addVariantBtn) {
            addVariantBtn.addEventListener('click', this.addEquipmentVariant.bind(this));
        }
        
        const addProjectBtn = document.getElementById('add-project-btn');
        if (addProjectBtn) {
            addProjectBtn.addEventListener('click', this.addProject.bind(this));
        }
        
        const addMaterialBtn = document.getElementById('add-material-btn');
        if (addMaterialBtn) {
            addMaterialBtn.addEventListener('click', this.addMaterial.bind(this));
        }
    }
    
    switchSection(section) {
        // Actualizar navegación
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-section="${section}"]`).classList.add('active');
        
        // Actualizar secciones
        document.querySelectorAll('.admin-section').forEach(sec => {
            sec.classList.remove('active');
        });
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
            case 'materials':
                await this.loadMaterials();
                break;
            case 'settings':
                await this.loadPricingSettings();
                break;
        }
    }
    
    // ========== TRUCK MODELS ==========
    
    async loadTruckModels() {
        try {
            const response = await fetch('/api/trucks/');
            const data = await response.json();
            
            if (data.success) {
                this.renderTruckModelsTable(data.data);
            } else {
                throw new Error(data.message);
            }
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
            const pricing = truck.pricing || {};
            const axles = truck.axles || {};
            
            row.innerHTML = `
                <td><code>${truck.id}</code></td>
                <td><strong>${truck.name}</strong></td>
                <td>${dimensions.length || 0}m × ${dimensions.width || 0}m × ${dimensions.height || 0}m</td>
                <td>${truck.base_weight || 0} kg</td>
                <td>${axles.count || 0} ejes</td>
                <td>${dimensions.cornerRadius || 0}m</td>
                <td>€${(pricing.final_price || 0).toLocaleString()}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="admin.editTruckModel('${truck.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="admin.deleteTruckModel('${truck.id}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📊 ${trucks.length} modelos de camiones cargados`);
    }
    
    // ========== EQUIPMENT TYPES ==========
    
    async loadEquipmentTypes() {
        try {
            const response = await fetch('/api/equipment/types');
            const data = await response.json();
            
            if (data.success) {
                this.renderEquipmentTypesTable(data.data);
            } else {
                throw new Error(data.message);
            }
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
            
            const pricing = type.pricing || {};
            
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
                <td>€${(pricing.final_price || 0).toLocaleString()}</td>
                <td>${pricing.profit_margin || 0}%</td>
                <td>${type.supplier || 'Sin proveedor'}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="admin.editEquipmentType('${type.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="admin.deleteEquipmentType('${type.id}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📂 ${types.length} tipos de equipamiento cargados`);
    }
    
    // ========== EQUIPMENT VARIANTS ==========
    
    async loadEquipmentVariants() {
        try {
            const response = await fetch('/api/equipment/variants');
            const data = await response.json();
            
            if (data.success) {
                this.renderEquipmentVariantsTable(data.data);
            } else {
                throw new Error(data.message);
            }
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
            
            const dimensions = variant.dimensions || {};
            const equipmentType = variant.equipment_type || {};
            
            row.innerHTML = `
                <td><code>${variant.id}</code></td>
                <td><strong>${variant.name}</strong></td>
                <td>
                    <span style="margin-right: 0.5rem;">${equipmentType.emoji || '⚙️'}</span>
                    ${equipmentType.name || 'Sin tipo'}
                </td>
                <td>${dimensions.width || 0}m × ${dimensions.height || 0}m</td>
                <td>${dimensions.weight || 0} kg</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="admin.editEquipmentVariant('${variant.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="admin.deleteEquipmentVariant('${variant.id}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`🔧 ${variants.length} variantes de equipamiento cargadas`);
    }
    
    // ========== PROJECTS ==========
    
    async loadProjects() {
        try {
            const response = await fetch('/api/projects/');
            const data = await response.json();
            
            if (data.success) {
                this.renderProjectsTable(data.data);
            } else {
                throw new Error(data.message);
            }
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
                        <button class="btn-icon btn-view" onclick="admin.viewProject('${project.id}')" title="Ver">
                            👁️
                        </button>
                        <button class="btn-icon btn-edit" onclick="admin.editProject('${project.id}')" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="admin.deleteProject('${project.id}')" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`📋 ${projects.length} proyectos cargados`);
    }
    
    // ========== MATERIALS ==========
    
    async loadMaterials() {
        try {
            const response = await fetch('/api/materials/');
            const data = await response.json();
            
            if (data.success) {
                this.renderMaterialsTable(data.data);
            } else {
                throw new Error(data.message);
            }
        } catch (error) {
            console.error('Error cargando materiales:', error);
            this.showMessage('Error al cargar materiales', 'error');
        }
    }
    
    renderMaterialsTable(materials) {
        const tbody = document.querySelector('#materials-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        materials.forEach(material => {
            const row = document.createElement('tr');
            
            const isActive = material.is_active;
            const statusBadge = isActive ? 
                '<span class="badge badge-success">Activo</span>' : 
                '<span class="badge badge-danger">Inactivo</span>';
            
            row.innerHTML = `
                <td>${material.id}</td>
                <td><strong>${material.name}</strong></td>
                <td>${material.category}</td>
                <td>€${(material.final_price_per_unit || 0).toLocaleString()}</td>
                <td>${material.unit}</td>
                <td>${material.supplier || 'Sin proveedor'}</td>
                <td>${statusBadge}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="admin.editMaterial(${material.id})" title="Editar">
                            ✏️
                        </button>
                        <button class="btn-icon btn-delete" onclick="admin.deleteMaterial(${material.id})" title="Eliminar">
                            🗑️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`🧱 ${materials.length} materiales cargados`);
    }
    
    // ========== PRICING SETTINGS ==========
    
    async loadPricingSettings() {
        try {
            // Como no tenemos endpoint específico, simular datos
            const settings = [
                { setting_name: 'vat_rate', setting_value: 21, description: 'Tasa de IVA (%)', updated_at: new Date() },
                { setting_name: 'labor_rate', setting_value: 50, description: 'Tarifa por hora de mano de obra (€)', updated_at: new Date() },
                { setting_name: 'default_profit_margin', setting_value: 25, description: 'Margen de beneficio por defecto (%)', updated_at: new Date() }
            ];
            
            this.renderPricingSettingsTable(settings);
        } catch (error) {
            console.error('Error cargando configuración:', error);
            this.showMessage('Error al cargar configuración de precios', 'error');
        }
    }
    
    renderPricingSettingsTable(settings) {
        const tbody = document.querySelector('#settings-table tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        settings.forEach(setting => {
            const row = document.createElement('tr');
            
            const updatedDate = new Date(setting.updated_at).toLocaleDateString();
            
            row.innerHTML = `
                <td><strong>${setting.setting_name}</strong></td>
                <td>${setting.setting_value}</td>
                <td>${setting.description}</td>
                <td>${updatedDate}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon btn-edit" onclick="admin.editPricingSetting('${setting.setting_name}')" title="Editar">
                            ✏️
                        </button>
                    </div>
                </td>
            `;
            
            tbody.appendChild(row);
        });
        
        console.log(`⚙️ ${settings.length} configuraciones cargadas`);
    }
    
    // ========== EDIT FUNCTIONS ==========
    
    async editTruckModel(truckId) {
        try {
            const response = await fetch(`/api/trucks/${truckId}`);
            const data = await response.json();
            
            if (data.success) {
                const truck = data.data;
                this.openEditModal('Editar Modelo de Camión', 'truck', truck);
            } else {
                this.showMessage('Error al cargar modelo de camión', 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showMessage('Error al cargar modelo de camión', 'error');
        }
    }
    
    async editEquipmentType(typeId) {
        try {
            // Necesitaríamos un endpoint específico para obtener un tipo por ID
            this.showMessage('Función de edición en desarrollo', 'info');
        } catch (error) {
            console.error('Error:', error);
        }
    }
    
    async editEquipmentVariant(variantId) {
        try {
            const response = await fetch(`/api/equipment/variants/${variantId}`);
            const data = await response.json();
            
            if (data.success) {
                const variant = data.data;
                this.openEditModal('Editar Variante de Equipamiento', 'variant', variant);
            } else {
                this.showMessage('Error al cargar variante', 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showMessage('Error al cargar variante', 'error');
        }
    }
    
    openEditModal(title, type, item, isNew = false) {
        const modal = document.getElementById('edit-modal');
        const modalTitle = document.getElementById('modal-title');
        const modalBody = document.querySelector('.modal-body');
        
        if (!modal || !modalTitle || !modalBody) return;
        
        modalTitle.textContent = title;
        this.currentEditType = type;
        this.currentEditItem = item;
        this.isNewItem = isNew;
        
        // Generar formulario según el tipo
        let formHTML = '';
        
        if (type === 'truck') {
            const dimensions = item.dimensions || {};
            const pricing = item.pricing || {};
            
            formHTML = `
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-truck-name">Nombre:</label>
                        <input type="text" id="edit-truck-name" class="modal-form-control" value="${item.name || ''}" required>
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-truck-weight">Peso Base (kg):</label>
                        <input type="number" id="edit-truck-weight" class="modal-form-control" value="${item.base_weight || 0}" min="500" max="5000">
                    </div>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-truck-length">Longitud (m):</label>
                        <input type="number" id="edit-truck-length" class="modal-form-control" value="${dimensions.length || 0}" min="3" max="12" step="0.1">
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-truck-width">Ancho (m):</label>
                        <input type="number" id="edit-truck-width" class="modal-form-control" value="${dimensions.width || 0}" min="1.8" max="3.5" step="0.1">
                    </div>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-truck-height">Alto (m):</label>
                        <input type="number" id="edit-truck-height" class="modal-form-control" value="${dimensions.height || 0}" min="2" max="4" step="0.1">
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-truck-radius">Radio Esquinas (m):</label>
                        <input type="number" id="edit-truck-radius" class="modal-form-control" value="${dimensions.cornerRadius || 0}" min="0" max="1.5" step="0.05">
                    </div>
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-truck-description">Descripción:</label>
                    <textarea id="edit-truck-description" class="modal-form-control" rows="3">${item.description || ''}</textarea>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-truck-price">Precio Final (€):</label>
                        <input type="number" id="edit-truck-price" class="modal-form-control" value="${pricing.final_price || 0}" min="0" step="100">
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-truck-price-m2">Precio por m² (€):</label>
                        <input type="number" id="edit-truck-price-m2" class="modal-form-control" value="${pricing.price_per_m2 || 1500}" min="0" step="50">
                    </div>
                </div>
            `;
        } else if (type === 'variant') {
            const dimensions = item.dimensions || {};
            const equipmentType = item.equipment_type || {};
            
            formHTML = `
                <div class="modal-form-group">
                    <label for="edit-variant-name">Nombre:</label>
                    <input type="text" id="edit-variant-name" class="modal-form-control" value="${item.name || ''}" required>
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-variant-type">Tipo de Equipamiento:</label>
                    <input type="text" id="edit-variant-type" class="modal-form-control" value="${equipmentType.name || ''}" readonly>
                    <small style="color: #6c757d;">ID: ${item.equipment_type_id}</small>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-variant-width">Ancho (m):</label>
                        <input type="number" id="edit-variant-width" class="modal-form-control" value="${dimensions.width || 0}" min="0.1" max="5" step="0.1">
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-variant-height">Alto (m):</label>
                        <input type="number" id="edit-variant-height" class="modal-form-control" value="${dimensions.height || 0}" min="0.1" max="3" step="0.1">
                    </div>
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-variant-weight">Peso (kg):</label>
                    <input type="number" id="edit-variant-weight" class="modal-form-control" value="${dimensions.weight || 0}" min="1" max="1000" step="1">
                </div>
            `;
        } else if (type === 'equipment-type') {
            const pricing = item.pricing || {};
            
            formHTML = `
                <div class="modal-form-group">
                    <label for="edit-type-id">ID:</label>
                    <input type="text" id="edit-type-id" class="modal-form-control" value="${item.id || ''}" ${isNew ? '' : 'readonly'} required>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-type-name">Nombre:</label>
                        <input type="text" id="edit-type-name" class="modal-form-control" value="${item.name || ''}" required>
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-type-emoji">Emoji:</label>
                        <input type="text" id="edit-type-emoji" class="modal-form-control" value="${item.emoji || '⚙️'}" maxlength="2">
                    </div>
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-type-color">Color:</label>
                    <div class="color-picker-group">
                        <input type="color" id="edit-type-color" value="${item.color || '#3498db'}">
                        <input type="text" id="edit-type-color-text" class="modal-form-control" value="${item.color || '#3498db'}" pattern="^#[0-9A-Fa-f]{6}$">
                    </div>
                </div>
                
                <div class="modal-form-row">
                    <div class="modal-form-group">
                        <label for="edit-type-price">Precio Final (€):</label>
                        <input type="number" id="edit-type-price" class="modal-form-control" value="${pricing.final_price || 0}" min="0" step="10">
                    </div>
                    <div class="modal-form-group">
                        <label for="edit-type-margin">Margen de Beneficio (%):</label>
                        <input type="number" id="edit-type-margin" class="modal-form-control" value="${pricing.profit_margin || 25}" min="0" max="100" step="5">
                    </div>
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-type-supplier">Proveedor:</label>
                    <input type="text" id="edit-type-supplier" class="modal-form-control" value="${item.supplier || ''}">
                </div>
                
                <div class="modal-form-group">
                    <label for="edit-type-notes">Notas de Instalación:</label>
                    <textarea id="edit-type-notes" class="modal-form-control" rows="3">${item.installation_notes || ''}</textarea>
                </div>
            `;
        }
        
        modalBody.innerHTML = `<form id="edit-form">${formHTML}</form>`;
        modal.style.display = 'flex';
    }
    
    closeModal() {
        const modal = document.getElementById('edit-modal');
        if (modal) {
            modal.style.display = 'none';
        }
        
        this.currentEditItem = null;
        this.currentEditType = null;
    }
    
    async saveChanges() {
        if (!this.currentEditItem || !this.currentEditType) return;
        
        try {
            this.showLoading('Guardando cambios...');
            
            let success = false;
            let endpoint = '';
            let data = {};
            
            if (this.currentEditType === 'truck') {
                // Recopilar datos del formulario de truck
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
                    final_price: parseFloat(document.getElementById('edit-truck-price').value),
                    price_per_m2: parseFloat(document.getElementById('edit-truck-price-m2').value)
                };
                
                if (this.isNewItem) {
                    data.id = document.getElementById('edit-truck-name').value.toLowerCase().replace(/\s+/g, '_');
                    endpoint = '/api/trucks/';
                } else {
                    endpoint = `/api/trucks/${this.currentEditItem.id}`;
                }
                
            } else if (this.currentEditType === 'variant') {
                // Recopilar datos del formulario de variante
                data = {
                    name: document.getElementById('edit-variant-name').value,
                    width: parseFloat(document.getElementById('edit-variant-width').value),
                    height: parseFloat(document.getElementById('edit-variant-height').value),
                    weight: parseInt(document.getElementById('edit-variant-weight').value)
                };
                
                if (this.isNewItem) {
                    data.id = `${data.name.toLowerCase().replace(/\s+/g, '_')}_${Date.now()}`;
                    data.equipment_type_id = this.currentEditItem.equipment_type_id;
                    endpoint = '/api/equipment/variants/';
                } else {
                    endpoint = `/api/equipment/variants/${this.currentEditItem.id}`;
                }
                
            } else if (this.currentEditType === 'equipment-type') {
                // Recopilar datos del formulario de tipo de equipamiento
                data = {
                    id: document.getElementById('edit-type-id').value,
                    name: document.getElementById('edit-type-name').value,
                    emoji: document.getElementById('edit-type-emoji').value,
                    color: document.getElementById('edit-type-color').value,
                    final_price: parseFloat(document.getElementById('edit-type-price').value),
                    profit_margin: parseFloat(document.getElementById('edit-type-margin').value),
                    supplier: document.getElementById('edit-type-supplier').value,
                    installation_notes: document.getElementById('edit-type-notes').value
                };
                
                if (this.isNewItem) {
                    endpoint = '/api/equipment/types/';
                } else {
                    endpoint = `/api/equipment/types/${this.currentEditItem.id}`;
                }
                
            } else if (this.currentEditType === 'material') {
                // Recopilar datos del formulario de material
                data = {
                    name: document.getElementById('edit-material-name').value,
                    category: document.getElementById('edit-material-category').value,
                    cost_per_unit: parseFloat(document.getElementById('edit-material-cost').value),
                    unit: document.getElementById('edit-material-unit').value,
                    profit_margin: parseFloat(document.getElementById('edit-material-margin').value),
                    final_price_per_unit: parseFloat(document.getElementById('edit-material-final-price').value),
                    supplier: document.getElementById('edit-material-supplier').value,
                    description: document.getElementById('edit-material-description').value,
                    is_active: document.getElementById('edit-material-active').checked
                };
                
                if (this.isNewItem) {
                    endpoint = '/api/materials/';
                } else {
                    endpoint = `/api/materials/${this.currentEditItem.id}`;
                }
            }
            
            // Hacer la petición POST (crear) o PUT (actualizar)
            const method = this.isNewItem ? 'POST' : 'PUT';
            const response = await fetch(endpoint, {
                method: method,
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            const result = await response.json();
            
            this.hideLoading();
            
            if (result.success) {
                this.showMessage(result.message || 'Cambios guardados exitosamente', 'success');
                this.closeModal();
                
                // Recargar la sección actual
                await this.loadCurrentSection();
            } else {
                this.showMessage(result.message || 'Error al guardar cambios', 'error');
            }
            
        } catch (error) {
            this.hideLoading();
            console.error('Error guardando cambios:', error);
            this.showMessage('Error al guardar cambios', 'error');
        }
    }
    
    // ========== DELETE FUNCTIONS ==========
    
    async deleteTruckModel(truckId) {
        if (confirm(`¿Estás seguro de que quieres eliminar el modelo "${truckId}"?\n\n⚠️ Esta acción no se puede deshacer.`)) {
            try {
                this.showLoading('Eliminando modelo de camión...');
                
                const response = await fetch(`/api/trucks/${truckId}`, {
                    method: 'DELETE'
                });
                
                const data = await response.json();
                
                this.hideLoading();
                
                if (data.success) {
                    this.showMessage('Modelo de camión eliminado exitosamente', 'success');
                    // Recargar la tabla
                    await this.loadTruckModels();
                } else {
                    this.showMessage(data.message || 'Error al eliminar modelo', 'error');
                }
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando modelo:', error);
                this.showMessage('Error al eliminar modelo de camión', 'error');
            }
        }
    }
    
    async deleteEquipmentType(typeId) {
        if (confirm(`¿Estás seguro de que quieres eliminar el tipo "${typeId}"?\n\n⚠️ Esto también eliminará todas sus variantes.`)) {
            try {
                this.showLoading('Eliminando tipo de equipamiento...');
                
                const response = await fetch(`/api/equipment/types/${typeId}`, {
                    method: 'DELETE'
                });
                
                const data = await response.json();
                
                this.hideLoading();
                
                if (data.success) {
                    this.showMessage('Tipo de equipamiento eliminado exitosamente', 'success');
                    // Recargar la tabla
                    await this.loadEquipmentTypes();
                } else {
                    this.showMessage(data.message || 'Error al eliminar tipo', 'error');
                }
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando tipo:', error);
                this.showMessage('Error al eliminar tipo de equipamiento', 'error');
            }
        }
    }
    
    async deleteEquipmentVariant(variantId) {
        if (confirm(`¿Estás seguro de que quieres eliminar la variante "${variantId}"?\n\n⚠️ Esta acción no se puede deshacer.`)) {
            try {
                this.showLoading('Eliminando variante de equipamiento...');
                
                const response = await fetch(`/api/equipment/variants/${variantId}`, {
                    method: 'DELETE'
                });
                
                const data = await response.json();
                
                this.hideLoading();
                
                if (data.success) {
                    this.showMessage('Variante de equipamiento eliminada exitosamente', 'success');
                    // Recargar la tabla
                    await this.loadEquipmentVariants();
                } else {
                    this.showMessage(data.message || 'Error al eliminar variante', 'error');
                }
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando variante:', error);
                this.showMessage('Error al eliminar variante de equipamiento', 'error');
            }
        }
    }
    
    async deleteProject(projectId) {
        if (confirm(`¿Estás seguro de que quieres eliminar el proyecto "${projectId}"?\n\n⚠️ Se perderán todos los equipamientos configurados.`)) {
            try {
                this.showLoading('Eliminando proyecto...');
                
                const response = await fetch(`/api/projects/${projectId}`, {
                    method: 'DELETE'
                });
                
                const data = await response.json();
                
                this.hideLoading();
                
                if (data.success) {
                    this.showMessage('Proyecto eliminado exitosamente', 'success');
                    // Recargar la tabla
                    await this.loadProjects();
                } else {
                    this.showMessage(data.message || 'Error al eliminar proyecto', 'error');
                }
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando proyecto:', error);
                this.showMessage('Error al eliminar proyecto', 'error');
            }
        }
    }
    
    async deleteMaterial(materialId) {
        if (confirm(`¿Estás seguro de que quieres eliminar el material ID "${materialId}"?\n\n⚠️ Esta acción no se puede deshacer.`)) {
            try {
                this.showLoading('Eliminando material...');
                
                const response = await fetch(`/api/materials/${materialId}`, {
                    method: 'DELETE'
                });
                
                const data = await response.json();
                
                this.hideLoading();
                
                if (data.success) {
                    this.showMessage('Material eliminado exitosamente', 'success');
                    // Recargar la tabla
                    await this.loadMaterials();
                } else {
                    this.showMessage(data.message || 'Error al eliminar material', 'error');
                }
            } catch (error) {
                this.hideLoading();
                console.error('Error eliminando material:', error);
                this.showMessage('Error al eliminar material', 'error');
            }
        }
    }
    
    // ========== ADD FUNCTIONS ==========
    
    addTruckModel() {
        const newTruck = {
            id: `nuevo_modelo_${Date.now()}`,
            name: 'Nuevo Modelo',
            description: '',
            dimensions: {
                length: 5.0,
                width: 2.4,
                height: 2.8,
                cornerRadius: 0.15
            },
            base_weight: 1200,
            pricing: {
                base_cost: 0,
                final_price: 25000,
                price_per_m2: 1500
            },
            axles: {
                count: 2,
                positions: []
            }
        };
        
        this.openEditModal('Agregar Nuevo Modelo de Camión', 'truck', newTruck, true);
    }
    
    addEquipmentType() {
        const newType = {
            id: `nuevo_tipo_${Date.now()}`,
            name: 'Nuevo Tipo',
            emoji: '⚙️',
            color: '#3498db',
            pricing: {
                cost_price: 0,
                profit_margin: 25,
                final_price: 1000
            },
            supplier: '',
            installation_notes: ''
        };
        
        this.openEditModal('Agregar Nuevo Tipo de Equipamiento', 'equipment-type', newType, true);
    }
    
    async addEquipmentVariant() {
        // Primero necesitamos cargar los tipos disponibles
        try {
            const response = await fetch('/api/equipment/types');
            const data = await response.json();
            
            if (data.success && data.data.length > 0) {
                const newVariant = {
                    id: `nueva_variante_${Date.now()}`,
                    name: 'Nueva Variante',
                    equipment_type_id: data.data[0].id, // Usar el primer tipo disponible
                    equipment_type: data.data[0],
                    dimensions: {
                        width: 1.0,
                        height: 0.8,
                        weight: 50
                    }
                };
                
                this.openEditModal('Agregar Nueva Variante de Equipamiento', 'variant', newVariant, true);
            } else {
                this.showMessage('Primero debes crear al menos un tipo de equipamiento', 'warning');
            }
        } catch (error) {
            console.error('Error cargando tipos:', error);
            this.showMessage('Error al cargar tipos de equipamiento', 'error');
        }
    }
    
    addProject() {
        this.showMessage('Para crear proyectos, usa el configurador principal', 'info');
    }
    
    addMaterial() {
        const newMaterial = {
            name: 'Nuevo Material',
            category: 'General',
            cost_per_unit: 10,
            unit: 'unidad',
            profit_margin: 40,
            final_price_per_unit: 14,
            supplier: '',
            description: '',
            is_active: true
        };
        
        this.openEditModal('Agregar Nuevo Material', 'material', newMaterial, true);
    }
    
    // ========== UTILITY FUNCTIONS ==========
    
    showMessage(message, type = 'info') {
        // Reutilizar la función de mensajes del configurador principal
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
            messageDiv.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                if (messageDiv.parentNode) {
                    messageDiv.parentNode.removeChild(messageDiv);
                }
            }, 300);
        }, 3000);
    }
    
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
            <div class="spinner"></div>
            <p style="margin-top: 1rem;">${message}</p>
        `;
        
        document.body.appendChild(loadingDiv);
    }
    
    hideLoading() {
        const loadingDiv = document.getElementById('loading-overlay');
        if (loadingDiv) {
            loadingDiv.remove();
        }
    }
}

// Inicializar panel de administración
let admin;
document.addEventListener('DOMContentLoaded', () => {
    admin = new AdminPanel();
});
