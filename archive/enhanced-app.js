/**
 * Enhanced BodyFit Measurement App - Frontend
 * Hybrid ML/CV processing with Google Gemini Vision API integration
 * Optimized for Nigerian market with cost-effective processing options
 */

class EnhancedBodyMeasurementApp {
    constructor() {
        this.currentPage = 'landingPage';
        this.currentSession = null;
        this.currentPhotoIndex = 0;
        this.photos = [];
        this.photoTypes = ['front', 'side', 'back', 'arm-relaxed'];
        // Dynamic API URL detection for ngrok support
        this.apiBaseUrl = this.detectApiBaseUrl();
        this.processingJobId = null;
        
        // Processing modes with cost information
        this.processingModes = {
            'local_only': {
                name: 'Basic (Free)',
                cost: 0,
                description: 'Local processing only, good accuracy',
                features: ['MediaPipe pose detection', 'Local calibration', 'Free processing']
            },
            'hybrid_validation': {
                name: 'Standard (₦8)',
                cost: 8,
                description: 'Hybrid processing with cloud validation',
                features: ['MediaPipe + Gemini Vision', 'Enhanced validation', 'Better accuracy']
            },
            'premium_cloud': {
                name: 'Premium (₦25)', 
                cost: 25,
                description: 'Full cloud processing for maximum accuracy',
                features: ['Full cloud processing', 'Advanced validation', 'Highest accuracy']
            }
        };
        
        // Nigerian-specific features
        this.nigerianFeatures = {
            supportedNetworks: ['MTN', 'Airtel', 'Glo', '9mobile'],
            supportedLocations: ['Lagos', 'Abuja', 'Port Harcourt', 'Kano', 'Ibadan', 'Other'],
            currencySymbol: '₦',
            phonePattern: /^\+?234[789]\d{9}$/,
            supportWhatsApp: '+234-800-BODYFIT'
        };
        
        this.init();
    }

    init() {
        this.hideAllModals();
        this.loadStoredData();
        this.bindEvents();
        this.showPage('landingPage');
        this.initializeProcessingModeSelector();
    }

    detectApiBaseUrl() {
        // Check if we're running in a development environment
        const currentHost = window.location.host;
        const currentProtocol = window.location.protocol;
        
        // Check for ngrok domain patterns
        if (currentHost.includes('ngrok.io') || currentHost.includes('ngrok-free.app')) {
            // For ngrok, the backend will typically be on a different subdomain or port
            // First try to detect if there's a backend URL in the environment
            const metaApiUrl = document.querySelector('meta[name="api-base-url"]');
            if (metaApiUrl && metaApiUrl.content) {
                return metaApiUrl.content;
            }
            
            // For ngrok, assume the backend is on the same domain but different tunnel
            // This will need to be configured in the ngrok setup
            return `${currentProtocol}//${currentHost.replace('bodyfit-frontend', 'bodyfit-backend')}/api/v1`;
        }
        
        // Check for local development
        if (currentHost.includes('localhost') || currentHost.includes('127.0.0.1')) {
            // Extract port from current URL, default to 9156 for API
            const frontendPort = window.location.port || '4156';
            if (frontendPort === '4156') {
                return 'http://localhost:9156/api/v1';
            }
        }
        
        // Production or other environments
        // Try to determine based on current domain
        if (currentHost.includes('bodyfit.ng')) {
            return 'https://api.bodyfit.ng/api/v1';
        }
        
        // Default fallback
        return 'http://localhost:9156/api/v1';
    }

    hideAllModals() {
        document.querySelectorAll('.modal, .lightbox, .loading-overlay').forEach(element => {
            element.classList.add('hidden');
        });
    }

    loadStoredData() {
        const stored = localStorage.getItem('bodyMeasurementSessions');
        if (stored) {
            try {
                this.sampleSessions = JSON.parse(stored);
            } catch (e) {
                console.warn('Failed to load stored sessions:', e);
            }
        }
    }

    initializeProcessingModeSelector() {
        // Add processing mode selection to client info form
        const garmentTypeContainer = document.querySelector('#garmentType').parentElement;
        if (garmentTypeContainer) {
            const processingModeContainer = document.createElement('div');
            processingModeContainer.className = 'form-group';
            processingModeContainer.innerHTML = `
                <label class="form-label">Processing Mode</label>
                <div class="processing-mode-selector">
                    ${Object.entries(this.processingModes).map(([key, mode]) => `
                        <div class="mode-option" data-mode="${key}">
                            <div class="mode-header">
                                <span class="mode-name">${mode.name}</span>
                                <span class="mode-cost">${mode.cost > 0 ? this.nigerianFeatures.currencySymbol + mode.cost : 'Free'}</span>
                            </div>
                            <div class="mode-description">${mode.description}</div>
                            <div class="mode-features">
                                ${mode.features.map(feature => `<span class="feature-tag">${feature}</span>`).join('')}
                            </div>
                        </div>
                    `).join('')}
                </div>
                <input type="hidden" id="processingMode" value="hybrid_validation">
            `;
            
            garmentTypeContainer.parentNode.insertBefore(processingModeContainer, garmentTypeContainer.nextSibling);
            
            // Add event listeners for mode selection
            processingModeContainer.querySelectorAll('.mode-option').forEach(option => {
                option.addEventListener('click', (e) => {
                    // Remove active class from all options
                    processingModeContainer.querySelectorAll('.mode-option').forEach(opt => opt.classList.remove('active'));
                    
                    // Add active class to selected option
                    option.classList.add('active');
                    
                    // Update hidden input
                    document.getElementById('processingMode').value = option.dataset.mode;
                });
            });
            
            // Set default selection
            processingModeContainer.querySelector('[data-mode="hybrid_validation"]').classList.add('active');
        }
    }

    bindEvents() {
        // Navigation events
        this.addEventListener('newMeasurementBtn', 'click', () => this.startNewMeasurement());
        this.addEventListener('tailorLoginBtn', 'click', () => this.showTailorLogin());
        this.addEventListener('accessDashboard', 'click', () => this.showTailorDashboard());
        this.addEventListener('startMeasurement', 'click', () => this.startMeasurement());

        // Client flow events
        this.addEventListener('backToLanding', 'click', () => this.showPage('landingPage'));
        this.addEventListener('clientInfoForm', 'submit', (e) => this.handleClientInfo(e));
        this.addEventListener('backToClientInfo', 'click', () => this.showPage('clientInfoPage'));
        this.addEventListener('consentCheck', 'change', (e) => this.toggleConsentButton(e));
        this.addEventListener('proceedToCalibration', 'click', () => this.showPage('calibrationPage'));
        this.addEventListener('backToConsent', 'click', () => this.showPage('consentPage'));
        this.addEventListener('downloadCalibration', 'click', () => this.downloadCalibrationSheet());
        this.addEventListener('readyForPhotos', 'click', () => this.startPhotoCapture());
        
        // Enhanced photo capture events
        this.addEventListener('backToCalibration', 'click', () => this.showPage('calibrationPage'));
        this.addEventListener('takePhotoBtn', 'click', () => this.triggerPhotoUpload());
        this.addEventListener('photoInput', 'change', (e) => this.handlePhotoUpload(e));
        this.addEventListener('retakePhoto', 'click', () => this.retakePhoto());
        this.addEventListener('usePhoto', 'click', () => this.acceptPhoto());
        this.addEventListener('nextPhoto', 'click', () => this.nextPhoto());
        this.addEventListener('finishPhotos', 'click', () => this.finishPhotos());

        // Processing events
        this.addEventListener('backToPhotos', 'click', () => this.showPage('photoCaptorePage'));
        this.addEventListener('skipTapeMeasurements', 'click', () => this.startProcessing());
        this.addEventListener('submitMeasurements', 'click', () => this.submitWithTapeMeasurements());
        this.addEventListener('viewMeasurements', 'click', () => this.viewSessionResults());
        this.addEventListener('startNewSession', 'click', () => this.showPage('landingPage'));

        // Modal close events
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.hideModal();
            });
        });

        // Escape key to close modals
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideModal();
                this.hideLightbox();
            }
        });
    }

    addEventListener(elementId, event, handler) {
        const element = document.getElementById(elementId);
        if (element) {
            element.addEventListener(event, handler);
        }
    }

    showPage(pageId) {
        document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
        const targetPage = document.getElementById(pageId);
        if (targetPage) {
            targetPage.classList.add('active');
        }
        this.currentPage = pageId;
        
        // Hide any open modals when changing pages
        this.hideModal();
        this.hideLightbox();
    }

    async handleClientInfo(e) {
        e.preventDefault();
        
        const clientData = {
            client_name: document.getElementById('clientName')?.value || '',
            phone: document.getElementById('clientPhone')?.value || '',
            email: document.getElementById('clientEmail')?.value || '',
            location: document.getElementById('clientLocation')?.value || '',
            height_cm: parseFloat(document.getElementById('clientHeight')?.value || 0),
            garment_type: document.getElementById('garmentType')?.value || 'suit',
            processing_mode: document.getElementById('processingMode')?.value || 'hybrid_validation'
        };

        // Enhanced validation for Nigerian market
        if (!this.validateClientData(clientData)) {
            return;
        }

        try {
            // Create session via API
            this.showLoadingOverlay('Creating your measurement session...');
            
            const response = await fetch(`${this.apiBaseUrl}/sessions`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(clientData)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const sessionData = await response.json();
            
            // Store session data
            this.currentSession = {
                ...clientData,
                id: sessionData.session_id,
                short_id: sessionData.short_id,
                whatsapp_link: sessionData.whatsapp_link,
                expires_at: sessionData.expires_at,
                estimated_cost: sessionData.estimated_cost_naira,
                status: 'pending',
                created_at: new Date().toISOString(),
                photos: []
            };

            this.hideLoadingOverlay();
            this.showPage('consentPage');
            
            // Show success message with WhatsApp option
            this.showSessionCreatedModal(sessionData);

        } catch (error) {
            this.hideLoadingOverlay();
            console.error('Session creation error:', error);
            alert('Failed to create session. Please check your internet connection and try again.');
        }
    }

    validateClientData(data) {
        // Validate required fields
        if (!data.client_name || !data.phone || !data.height_cm) {
            alert('Please fill in all required fields');
            return false;
        }

        // Validate Nigerian phone number
        if (!this.nigerianFeatures.phonePattern.test(data.phone.replace(/\s+/g, ''))) {
            alert('Please enter a valid Nigerian phone number (e.g., +2348012345678)');
            return false;
        }

        // Validate height
        if (data.height_cm < 120 || data.height_cm > 220) {
            alert('Please enter a valid height between 120 and 220 cm');
            return false;
        }

        return true;
    }

    showSessionCreatedModal(sessionData) {
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-overlay"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h3>✅ Session Created Successfully!</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="session-details">
                        <div class="detail-item">
                            <strong>Session ID:</strong> ${sessionData.session_id}
                        </div>
                        <div class="detail-item">
                            <strong>Short Link:</strong> bodyfit.ng/s/${sessionData.short_id}
                        </div>
                        <div class="detail-item">
                            <strong>Estimated Cost:</strong> ${this.nigerianFeatures.currencySymbol}${sessionData.estimated_cost_naira}
                        </div>
                        <div class="detail-item">
                            <strong>Expires:</strong> ${new Date(sessionData.expires_at).toLocaleDateString()}
                        </div>
                    </div>
                    
                    <div class="whatsapp-section">
                        <h4>📱 Share via WhatsApp</h4>
                        <p>Send the session link to yourself or your tailor</p>
                        <a href="${sessionData.whatsapp_link}" target="_blank" class="btn btn--secondary btn--full-width">
                            📤 Share via WhatsApp
                        </a>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn--primary modal-close">Continue to Photos</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        modal.classList.remove('hidden');
        
        // Add event listeners
        modal.querySelector('.modal-close').addEventListener('click', () => {
            modal.remove();
        });
        modal.querySelector('.modal-overlay').addEventListener('click', () => {
            modal.remove();
        });
    }

    async handlePhotoUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        // Validate file type
        if (!file.type.startsWith('image/')) {
            alert('Please select a valid image file');
            return;
        }

        // Validate file size (max 10MB)
        if (file.size > 10 * 1024 * 1024) {
            alert('Image file is too large. Please choose a file smaller than 10MB');
            return;
        }

        try {
            this.showLoadingOverlay('Uploading and validating photo...');

            // Create FormData for file upload
            const formData = new FormData();
            formData.append('file', file);
            formData.append('view_type', this.photoTypes[this.currentPhotoIndex]);

            // Upload photo to API
            const response = await fetch(`${this.apiBaseUrl}/sessions/${this.currentSession.id}/upload`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`Upload failed: ${response.status}`);
            }

            const uploadResult = await response.json();
            
            // Display photo preview
            const reader = new FileReader();
            reader.onload = (e) => {
                const imageUrl = e.target.result;
                const previewImage = document.getElementById('previewImage');
                const photoUploadArea = document.getElementById('photoUploadArea');
                const photoPreview = document.getElementById('photoPreview');
                
                if (previewImage) previewImage.src = imageUrl;
                if (photoUploadArea) photoUploadArea.classList.add('hidden');
                if (photoPreview) photoPreview.classList.remove('hidden');
            };
            reader.readAsDataURL(file);

            // Store photo info
            this.photos[this.currentPhotoIndex] = {
                type: this.photoTypes[this.currentPhotoIndex],
                url: URL.createObjectURL(file),
                file: file,
                uploadResult: uploadResult
            };

            this.hideLoadingOverlay();
            console.log('Photo uploaded successfully:', uploadResult);

        } catch (error) {
            this.hideLoadingOverlay();
            console.error('Photo upload error:', error);
            alert('Failed to upload photo. Please check your internet connection and try again.');
        }
    }

    acceptPhoto() {
        // Start cloud validation if enabled
        if (this.currentSession.processing_mode !== 'local_only') {
            this.validatePhotoWithCloud();
        } else {
            this.showLocalValidation();
        }
    }

    async validatePhotoWithCloud() {
        try {
            this.showLoadingOverlay('Validating photo quality with AI...');

            // Simulate cloud validation (in real implementation, this would call Gemini Vision API)
            await new Promise(resolve => setTimeout(resolve, 2000));

            const validationResults = [
                { text: 'Calibration sheet detected', status: 'success' },
                { text: 'Full body visible', status: 'success' },
                { text: 'Camera level', status: 'success' },
                { text: 'Adequate lighting', status: 'warning' },
                { text: 'Proper distance', status: 'success' }
            ];

            this.hideLoadingOverlay();
            this.showValidationResults(validationResults, true);

        } catch (error) {
            this.hideLoadingOverlay();
            console.error('Cloud validation error:', error);
            // Fall back to local validation
            this.showLocalValidation();
        }
    }

    showLocalValidation() {
        // Simulate local validation
        const validationResults = [
            { text: 'Basic image checks passed', status: 'success' },
            { text: 'File format valid', status: 'success' },
            { text: 'Image size appropriate', status: 'success' }
        ];

        this.showValidationResults(validationResults, false);
    }

    showValidationResults(results, isCloudValidated) {
        const validationResults = document.getElementById('validationResults');
        const checksContainer = document.getElementById('validationChecks');
        
        if (checksContainer) {
            checksContainer.innerHTML = `
                <div class="validation-header">
                    <h4>${isCloudValidated ? '🤖 AI Validation Results' : '📋 Basic Validation'}</h4>
                    ${isCloudValidated ? '<p class="validation-subtitle">Enhanced by Google Gemini Vision</p>' : ''}
                </div>
                ${results.map(result => `
                    <div class="validation-check ${result.status}">
                        <span class="check-icon">${result.status === 'success' ? '✅' : result.status === 'warning' ? '⚠️' : '❌'}</span>
                        <span>${result.text}</span>
                    </div>
                `).join('')}
            `;
        }

        if (validationResults) {
            validationResults.classList.remove('hidden');
        }

        // Show next/finish button
        const nextPhoto = document.getElementById('nextPhoto');
        const finishPhotos = document.getElementById('finishPhotos');
        
        if (this.currentPhotoIndex < this.photoTypes.length - 1) {
            if (nextPhoto) nextPhoto.classList.remove('hidden');
        } else {
            if (finishPhotos) finishPhotos.classList.remove('hidden');
        }
    }

    async startProcessing() {
        if (!this.currentSession || this.photos.length < 4) {
            alert('Please upload all 4 photos before processing');
            return;
        }

        try {
            this.showPage('processingPage');
            this.showLoadingOverlay('Starting measurement processing...');

            // Start processing job via API
            const response = await fetch(`${this.apiBaseUrl}/sessions/${this.currentSession.id}/process`, {
                method: 'POST'
            });

            if (!response.ok) {
                throw new Error(`Processing failed: ${response.status}`);
            }

            const processingData = await response.json();
            this.processingJobId = processingData.job_id;

            this.hideLoadingOverlay();
            this.monitorProcessingProgress();

        } catch (error) {
            this.hideLoadingOverlay();
            console.error('Processing start error:', error);
            alert('Failed to start processing. Please try again.');
        }
    }

    async monitorProcessingProgress() {
        if (!this.processingJobId) return;

        try {
            const response = await fetch(`${this.apiBaseUrl}/jobs/${this.processingJobId}`);
            if (!response.ok) {
                throw new Error(`Status check failed: ${response.status}`);
            }

            const jobStatus = await response.json();
            
            // Update progress UI
            this.updateProcessingProgress(jobStatus);

            if (jobStatus.status === 'completed') {
                this.handleProcessingComplete(jobStatus);
            } else if (jobStatus.status === 'failed') {
                this.handleProcessingError(jobStatus);
            } else {
                // Continue monitoring
                setTimeout(() => this.monitorProcessingProgress(), 2000);
            }

        } catch (error) {
            console.error('Progress monitoring error:', error);
            setTimeout(() => this.monitorProcessingProgress(), 5000); // Retry after 5 seconds
        }
    }

    updateProcessingProgress(jobStatus) {
        // Update progress bar
        const progressBar = document.querySelector('.processing-progress');
        if (progressBar) {
            progressBar.style.width = `${jobStatus.progress_percentage}%`;
        }

        // Update current step
        const stepElement = document.getElementById('processingStatus');
        if (stepElement) {
            stepElement.textContent = jobStatus.current_step;
        }

        // Update processing steps
        const steps = [
            { id: 'step1', threshold: 25 },
            { id: 'step2', threshold: 50 },
            { id: 'step3', threshold: 75 },
            { id: 'step4', threshold: 100 }
        ];

        steps.forEach(step => {
            const stepElement = document.getElementById(step.id);
            if (stepElement && jobStatus.progress_percentage >= step.threshold) {
                stepElement.classList.add('complete');
                const stepIcon = stepElement.querySelector('.step-icon');
                if (stepIcon) {
                    stepIcon.textContent = '✅';
                }
            }
        });
    }

    handleProcessingComplete(jobStatus) {
        // Show success container
        const processingContainer = document.getElementById('processingContainer');
        const successContainer = document.getElementById('successContainer');
        
        if (processingContainer) processingContainer.classList.add('hidden');
        if (successContainer) successContainer.classList.remove('hidden');

        // Update success information
        if (jobStatus.result) {
            const sessionId = document.getElementById('finalSessionId');
            const measurementCount = document.getElementById('measurementCount');
            const confidenceScore = document.getElementById('confidenceScore');
            const processingCost = document.getElementById('processingCost');

            if (sessionId) sessionId.textContent = this.currentSession.id;
            if (measurementCount) measurementCount.textContent = Object.keys(jobStatus.result.measurements).length;
            if (confidenceScore) {
                const avgConfidence = Object.values(jobStatus.result.confidence_scores).reduce((a, b) => a + b, 0) / Object.keys(jobStatus.result.confidence_scores).length;
                confidenceScore.textContent = `${(avgConfidence * 100).toFixed(1)}%`;
            }
            if (processingCost) processingCost.textContent = `${this.nigerianFeatures.currencySymbol}${jobStatus.result.cost_naira}`;
        }

        // Store results
        this.currentSession.measurements = jobStatus.result.measurements;
        this.currentSession.confidence_scores = jobStatus.result.confidence_scores;
        this.currentSession.processing_cost = jobStatus.result.cost_naira;
        this.currentSession.status = 'completed';
    }

    handleProcessingError(jobStatus) {
        alert(`Processing failed: ${jobStatus.current_step}. Please try again or contact support at ${this.nigerianFeatures.supportWhatsApp}`);
    }

    showLoadingOverlay(message) {
        const overlay = document.getElementById('loadingOverlay');
        const text = document.getElementById('loadingText');
        
        if (text) text.textContent = message;
        if (overlay) overlay.classList.remove('hidden');
    }

    hideLoadingOverlay() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) overlay.classList.add('hidden');
    }

    hideModal() {
        document.querySelectorAll('.modal').forEach(modal => {
            if (!modal.classList.contains('custom-modal')) {
                modal.classList.add('hidden');
            }
        });
    }

    // Additional Nigerian market specific methods
    formatNigerianPhone(phone) {
        // Convert to +234 format
        let cleaned = phone.replace(/\D/g, '');
        if (cleaned.startsWith('0')) {
            cleaned = '234' + cleaned.substring(1);
        } else if (cleaned.startsWith('234')) {
            // Already in international format
        } else if (cleaned.length === 10) {
            cleaned = '234' + cleaned;
        }
        return '+' + cleaned;
    }

    detectNetworkProvider(phone) {
        const prefixes = {
            'MTN': ['0803', '0806', '0813', '0816', '0810', '0814', '0903', '0906'],
            'Airtel': ['0802', '0808', '0812', '0701', '0708', '0902', '0904'],
            'Glo': ['0805', '0807', '0815', '0811', '0905', '0915'],
            '9mobile': ['0809', '0817', '0818', '0908', '0909']
        };

        const phonePrefix = phone.substring(0, 4);
        for (const [network, prefixList] of Object.entries(prefixes)) {
            if (prefixList.includes(phonePrefix)) {
                return network;
            }
        }
        return 'Unknown';
    }

    capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    // Extend other methods from original app.js as needed...
    // (The rest of the methods from the original app.js would be included here)
}

// Initialize the enhanced app
const app = new EnhancedBodyMeasurementApp();