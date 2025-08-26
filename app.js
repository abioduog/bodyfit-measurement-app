// Body Measurement App JavaScript

class BodyMeasurementApp {
    constructor() {
        this.currentPage = 'landingPage';
        this.currentSession = null;
        this.currentPhotoIndex = 0;
        this.photos = [];
        this.photoTypes = ['front', 'side', 'back', 'arm-relaxed'];
        this.photoInstructions = {
            'front': {
                title: 'Front View Instructions',
                content: [
                    'Stand straight facing the camera',
                    'Arms slightly away from your body',
                    'Ensure calibration sheet is visible on the wall behind you',
                    'Full body should be in frame from head to toes',
                    'Camera should be at waist height'
                ]
            },
            'side': {
                title: 'Side View Instructions', 
                content: [
                    'Turn 90 degrees to show your side profile',
                    'Stand straight with arms at your sides',
                    'Camera should capture your full profile',
                    'Calibration sheet should still be visible',
                    'Keep your posture natural and relaxed'
                ]
            },
            'back': {
                title: 'Back View Instructions',
                content: [
                    'Turn to face away from the camera',
                    'Stand straight with arms slightly away from body',
                    'Full back view should be captured',
                    'Ensure good lighting on your back',
                    'Camera at waist height'
                ]
            },
            'arm-relaxed': {
                title: 'Arm Relaxed Instructions',
                content: [
                    'Face the camera again',
                    'Let your arms hang naturally at your sides',
                    'This helps measure sleeve length accurately',
                    'Maintain good posture',
                    'Ensure full body is in frame'
                ]
            }
        };
        
        this.measurementSchema = {
            "Date": "",
            "Client Name": "",
            "Phone / WhatsApp": "",
            "Email": "",
            "Country/City": "",
            "Garment Type": "",
            "Units": "cm",
            "Height": 0,
            "Weight": null,
            "Neck": 0,
            "Shoulder Width": 0,
            "Bust/Chest": 0,
            "Underbust": 0,
            "Waist": 0,
            "High Hip": 0,
            "Full Hip": 0,
            "Rise": 0,
            "Thigh": 0,
            "Knee": 0,
            "Calf": 0,
            "Ankle": 0,
            "Inseam": 0,
            "Outseam": 0,
            "Bicep": 0,
            "Elbow": 0,
            "Wrist": 0,
            "Sleeve Length": 0,
            "Front Waist Length": 0,
            "Back Waist Length": 0,
            "Back Width": 0,
            "Shoulder to Bust Point": null,
            "Bust Point to Bust Point": null,
            "Shoulder to Knee": 0,
            "Shoulder to Floor": 0,
            "Notes": ""
        };

        this.sampleSessions = [
            {
                id: "sess_001",
                client_name: "John Doe",
                phone: "+234 801 234 5678",
                email: "john.doe@email.com",
                location: "Lagos, Nigeria",
                garment_type: "suit",
                status: "complete",
                created_at: "2025-08-23T17:30:00",
                confidence_score: 0.92,
                height: 175.5
            },
            {
                id: "sess_002",
                client_name: "Jane Smith", 
                phone: "+234 802 345 6789",
                email: "jane.smith@email.com",
                location: "Abuja, Nigeria",
                garment_type: "dress",
                status: "processing",
                created_at: "2025-08-23T16:45:00",
                confidence_score: 0.88,
                height: 165.2
            },
            {
                id: "sess_003",
                client_name: "Michael Johnson",
                phone: "+234 803 456 7890", 
                email: "michael.j@email.com",
                location: "Kano, Nigeria",
                garment_type: "shirt",
                status: "pending",
                created_at: "2025-08-23T15:20:00",
                confidence_score: null,
                height: 182.1
            }
        ];

        this.init();
    }

    init() {
        // Ensure all modals are hidden on load
        this.hideAllModals();
        this.loadStoredData();
        this.bindEvents();
        this.showPage('landingPage');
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

    saveToStorage() {
        localStorage.setItem('bodyMeasurementSessions', JSON.stringify(this.sampleSessions));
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
        
        // Photo capture events
        this.addEventListener('backToCalibration', 'click', () => this.showPage('calibrationPage'));
        this.addEventListener('takePhotoBtn', 'click', () => this.triggerPhotoUpload());
        this.addEventListener('uploadPhotoBtn', 'click', () => this.triggerFileUpload());
        this.addEventListener('captureBtn', 'click', () => this.capturePhoto());
        this.addEventListener('cancelCameraBtn', 'click', () => this.hideCameraControls());
        this.addEventListener('photoInput', 'change', (e) => this.handlePhotoUpload(e));
        this.addEventListener('retakePhoto', 'click', () => this.retakePhoto());
        this.addEventListener('usePhoto', 'click', () => this.acceptPhoto());
        this.addEventListener('nextPhoto', 'click', () => this.nextPhoto());
        this.addEventListener('finishPhotos', 'click', () => this.finishPhotos());

        // Tape measurements events
        this.addEventListener('backToPhotos', 'click', () => this.showPage('photoCaptorePage'));
        this.addEventListener('skipTapeMeasurements', 'click', () => this.startProcessing());
        this.addEventListener('submitMeasurements', 'click', () => this.submitWithTapeMeasurements());

        // Processing events
        this.addEventListener('viewMeasurements', 'click', () => this.viewSessionResults());
        this.addEventListener('startNewSession', 'click', () => this.showPage('landingPage'));

        // Dashboard events
        this.addEventListener('createSessionLink', 'click', () => this.createSessionLink());
        this.addEventListener('logoutBtn', 'click', () => this.showPage('landingPage'));
        this.addEventListener('refreshSessions', 'click', () => this.loadDashboard());
        this.addEventListener('backToDashboard', 'click', () => this.showTailorDashboard());

        // Session detail events
        this.addEventListener('exportSession', 'click', () => this.showExportModal());
        this.addEventListener('editMeasurements', 'click', () => this.enableMeasurementEdit());
        this.addEventListener('saveMeasurements', 'click', () => this.saveMeasurementEdits());
        this.addEventListener('cancelEdit', 'click', () => this.cancelMeasurementEdit());

        // Export events
        this.addEventListener('exportCSV', 'click', () => this.exportData('csv'));
        this.addEventListener('exportExcel', 'click', () => this.exportData('excel'));
        this.addEventListener('exportWhatsApp', 'click', () => this.shareWhatsApp());

        // Modal close events - Fixed to properly handle modal closing
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.hideModal();
            });
        });

        document.querySelectorAll('.modal-overlay').forEach(overlay => {
            overlay.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.hideModal();
            });
        });

        // Lightbox events - Fixed
        this.addEventListener('lightboxImage', 'click', (e) => e.stopPropagation());
        document.querySelector('.lightbox-overlay')?.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.hideLightbox();
        });
        document.querySelector('.lightbox-close')?.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.hideLightbox();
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
        
        // Clean up camera when leaving photo capture page
        if (this.currentPage === 'photoCaptorePage' && pageId !== 'photoCaptorePage') {
            this.hideCameraControls();
        }
        
        this.currentPage = pageId;
        
        // Hide any open modals when changing pages
        this.hideModal();
        this.hideLightbox();
    }

    startNewMeasurement() {
        this.currentSession = null;
        this.photos = [];
        this.currentPhotoIndex = 0;
        this.showPage('clientInfoPage');
    }

    startMeasurement() {
        const sessionInput = document.getElementById('sessionInput');
        const sessionId = sessionInput ? sessionInput.value.trim() : '';
        
        if (sessionId) {
            // Load existing session
            const session = this.sampleSessions.find(s => s.id === sessionId);
            if (session) {
                this.currentSession = session;
                this.viewSessionResults();
                return;
            } else {
                alert('Session not found. Please check the session ID.');
                return;
            }
        }
        this.startNewMeasurement();
    }

    showTailorLogin() {
        // Simulate login for demo
        this.showTailorDashboard();
    }

    showTailorDashboard() {
        this.showPage('tailorDashboard');
        this.loadDashboard();
    }

    handleClientInfo(e) {
        e.preventDefault();
        
        const clientData = {
            name: document.getElementById('clientName')?.value || '',
            phone: document.getElementById('clientPhone')?.value || '',
            email: document.getElementById('clientEmail')?.value || '',
            location: document.getElementById('clientLocation')?.value || '',
            height: parseFloat(document.getElementById('clientHeight')?.value || 0),
            garment_type: document.getElementById('garmentType')?.value || 'suit'
        };

        // Validate required fields
        if (!clientData.name || !clientData.phone || !clientData.height) {
            alert('Please fill in all required fields');
            return;
        }

        if (clientData.height < 120 || clientData.height > 220) {
            alert('Please enter a valid height between 120 and 220 cm');
            return;
        }

        // Create new session
        this.currentSession = {
            id: 'sess_' + Date.now(),
            ...clientData,
            client_name: clientData.name,
            status: 'pending',
            created_at: new Date().toISOString(),
            confidence_score: null,
            photos: [],
            tapeMeasurements: {}
        };

        this.showPage('consentPage');
    }

    toggleConsentButton(e) {
        const button = document.getElementById('proceedToCalibration');
        if (button) {
            button.disabled = !e.target.checked;
        }
    }

    downloadCalibrationSheet() {
        // Simulate PDF download
        alert('Calibration sheet download started! Please print at 100% scale (no scaling).');
        
        // Create a simple calibration sheet content for demo
        const content = `
BodyFit Calibration Sheet
========================

Print this page at 100% scale (no fit to page)

[  10cm x 10cm  ]    [  20cm x 20cm  ]

Ruler: |----|----|----|----|----| (25cm)
       0    5    10   15   20   25

Instructions:
1. Print this page without scaling
2. Tape to wall at waist height
3. Ensure good lighting
4. Stand 1.5-2 meters from camera
        `;
        
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'bodyfit-calibration-sheet.txt';
        link.click();
        URL.revokeObjectURL(url);
    }

    startPhotoCapture() {
        this.currentPhotoIndex = 0;
        this.photos = [];
        this.updatePhotoInterface();
        this.showPage('photoCaptorePage');
    }

    updatePhotoInterface() {
        const photoType = this.photoTypes[this.currentPhotoIndex];
        const instructions = this.photoInstructions[photoType];
        
        const currentPhotoNum = document.getElementById('currentPhotoNum');
        const currentPhotoType = document.getElementById('currentPhotoType');
        const photoInstructionTitle = document.getElementById('photoInstructionTitle');
        const photoInstructionContent = document.getElementById('photoInstructionContent');
        
        if (currentPhotoNum) currentPhotoNum.textContent = this.currentPhotoIndex + 1;
        if (currentPhotoType) currentPhotoType.textContent = this.capitalizeFirst(photoType.replace('-', ' '));
        if (photoInstructionTitle) photoInstructionTitle.textContent = instructions.title;
        
        if (photoInstructionContent) {
            const instructionsList = instructions.content.map(item => `<li>${item}</li>`).join('');
            photoInstructionContent.innerHTML = `<ul>${instructionsList}</ul>`;
        }
        
        // Reset photo interface
        const photoUploadArea = document.getElementById('photoUploadArea');
        const photoPreview = document.getElementById('photoPreview');
        const validationResults = document.getElementById('validationResults');
        const nextPhoto = document.getElementById('nextPhoto');
        const finishPhotos = document.getElementById('finishPhotos');
        
        if (photoUploadArea) photoUploadArea.classList.remove('hidden');
        if (photoPreview) photoPreview.classList.add('hidden');
        if (validationResults) validationResults.classList.add('hidden');
        if (nextPhoto) nextPhoto.classList.add('hidden');
        if (finishPhotos) finishPhotos.classList.add('hidden');
    }

    async triggerPhotoUpload() {
        // Try to access camera first, fallback to file upload
        try {
            await this.startCamera();
        } catch (error) {
            console.log('Camera access failed, falling back to file upload:', error);
            this.triggerFileUpload();
        }
    }

    triggerFileUpload() {
        const photoInput = document.getElementById('photoInput');
        if (photoInput) {
            photoInput.click();
        } else {
            console.error('Photo input element not found');
        }
    }

    async startCamera() {
        const videoElement = document.getElementById('cameraPreview');
        if (!videoElement) {
            this.showErrorMessage('Camera preview not available');
            throw new Error('Camera preview element not found');
        }

        // Check if getUserMedia is supported
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            this.showErrorMessage('Camera access not supported in this browser. Please use the "Upload File" option instead.');
            throw new Error('getUserMedia not supported');
        }

        this.showLoadingMessage('Accessing camera...');

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    facingMode: 'environment' // Use back camera on mobile
                } 
            });
            
            videoElement.srcObject = stream;
            videoElement.style.display = 'block';
            
            // Wait for video to be ready
            videoElement.onloadedmetadata = () => {
                this.hideLoadingMessage();
                this.showCameraControls();
            };
            
            // Store stream for cleanup
            this.currentStream = stream;
            
        } catch (error) {
            this.hideLoadingMessage();
            let errorMessage = 'Could not access camera. ';
            
            if (error.name === 'NotAllowedError') {
                errorMessage += 'Camera access was denied. Please allow camera access and try again, or use "Upload File" option.';
            } else if (error.name === 'NotFoundError') {
                errorMessage += 'No camera found on this device. Please use "Upload File" option.';
            } else if (error.name === 'NotReadableError') {
                errorMessage += 'Camera is being used by another application.';
            } else {
                errorMessage += 'Please try using "Upload File" option instead.';
            }
            
            this.showErrorMessage(errorMessage);
            console.error('Error accessing camera:', error);
            throw error;
        }
    }

    showCameraControls() {
        const uploadArea = document.getElementById('photoUploadArea');
        const cameraArea = document.getElementById('cameraArea');
        
        if (uploadArea) uploadArea.style.display = 'none';
        if (cameraArea) cameraArea.style.display = 'block';
    }

    hideCameraControls() {
        const uploadArea = document.getElementById('photoUploadArea');
        const cameraArea = document.getElementById('cameraArea');
        
        if (uploadArea) uploadArea.style.display = 'block';
        if (cameraArea) cameraArea.style.display = 'none';
        
        // Stop camera stream
        if (this.currentStream) {
            this.currentStream.getTracks().forEach(track => track.stop());
            this.currentStream = null;
        }
    }

    capturePhoto() {
        const video = document.getElementById('cameraPreview');
        const canvas = document.getElementById('photoCanvas');
        
        if (!video || !canvas) {
            this.showErrorMessage('Camera preview or canvas not found');
            console.error('Camera preview or canvas not found');
            return;
        }

        // Check if video is actually playing
        if (video.videoWidth === 0 || video.videoHeight === 0) {
            this.showErrorMessage('Camera is not ready. Please wait a moment and try again.');
            return;
        }
        
        try {
            const context = canvas.getContext('2d');
            
            // Set canvas dimensions to match video
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            
            // Draw the video frame to canvas
            context.drawImage(video, 0, 0, canvas.width, canvas.height);
            
            this.showLoadingMessage('Capturing photo...');
            
            // Convert to blob and process
            canvas.toBlob((blob) => {
                this.hideLoadingMessage();
                if (blob) {
                    this.processPhotoBlob(blob);
                } else {
                    this.showErrorMessage('Failed to capture photo. Please try again.');
                }
            }, 'image/jpeg', 0.8);
            
        } catch (error) {
            this.hideLoadingMessage();
            this.showErrorMessage('Error capturing photo. Please try again.');
            console.error('Error capturing photo:', error);
        }
    }

    processPhotoBlob(blob) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const imageUrl = e.target.result;
            this.displayPhotoPreview(imageUrl);
            this.hideCameraControls();
        };
        reader.readAsDataURL(blob);
    }

    displayPhotoPreview(imageUrl) {
        const previewImage = document.getElementById('previewImage');
        const photoUploadArea = document.getElementById('photoUploadArea');
        const photoPreview = document.getElementById('photoPreview');

        if (previewImage && photoPreview && photoUploadArea) {
            previewImage.src = imageUrl;
            photoUploadArea.classList.add('hidden');
            photoPreview.classList.remove('hidden');
        }
    }

    handlePhotoUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            const imageUrl = e.target.result;
            this.displayPhotoPreview(imageUrl);
        };
        reader.readAsDataURL(file);
    }

    retakePhoto() {
        const photoUploadArea = document.getElementById('photoUploadArea');
        const photoPreview = document.getElementById('photoPreview');
        const validationResults = document.getElementById('validationResults');
        const photoInput = document.getElementById('photoInput');
        
        // Clean up camera if it was used
        this.hideCameraControls();
        
        if (photoUploadArea) photoUploadArea.classList.remove('hidden');
        if (photoPreview) photoPreview.classList.add('hidden');
        if (validationResults) validationResults.classList.add('hidden');
        if (photoInput) photoInput.value = '';
    }

    acceptPhoto() {
        // Simulate photo validation
        this.validatePhoto();
    }

    validatePhoto() {
        const photoType = this.photoTypes[this.currentPhotoIndex];
        const validationChecks = [
            'Calibration sheet detected',
            'Full body visible',
            'Camera level',
            'Adequate lighting',
            'Proper distance'
        ];

        // Simulate validation results
        const results = validationChecks.map(check => ({
            text: check,
            status: Math.random() > 0.2 ? 'success' : 'warning' // 80% success rate
        }));

        // Display validation results
        const checksContainer = document.getElementById('validationChecks');
        if (checksContainer) {
            checksContainer.innerHTML = results.map(result => `
                <div class="validation-check ${result.status}">
                    <span class="check-icon">${result.status === 'success' ? '✓' : '⚠'}</span>
                    <span>${result.text}</span>
                </div>
            `).join('');
        }

        const validationResults = document.getElementById('validationResults');
        if (validationResults) {
            validationResults.classList.remove('hidden');
        }

        // Store photo
        const previewImage = document.getElementById('previewImage');
        const imageUrl = previewImage ? previewImage.src : '';
        this.photos.push({
            type: photoType,
            url: imageUrl,
            validation: results
        });

        // Show next button
        const nextPhoto = document.getElementById('nextPhoto');
        const finishPhotos = document.getElementById('finishPhotos');
        
        if (this.currentPhotoIndex < this.photoTypes.length - 1) {
            if (nextPhoto) nextPhoto.classList.remove('hidden');
        } else {
            if (finishPhotos) finishPhotos.classList.remove('hidden');
        }
    }

    nextPhoto() {
        this.currentPhotoIndex++;
        this.updatePhotoInterface();
    }

    finishPhotos() {
        this.showPage('tapeMeasurementsPage');
    }

    submitWithTapeMeasurements() {
        // Collect tape measurements
        const tapeBust = document.getElementById('tapeBust');
        const tapeWaist = document.getElementById('tapeWaist');
        const tapeHip = document.getElementById('tapeHip');
        
        const tapeMeasurements = {
            bust: tapeBust ? tapeBust.value : '',
            waist: tapeWaist ? tapeWaist.value : '',
            hip: tapeHip ? tapeHip.value : ''
        };

        this.currentSession.tapeMeasurements = tapeMeasurements;
        this.currentSession.photos = this.photos;
        this.startProcessing();
    }

    startProcessing() {
        this.currentSession.photos = this.photos;
        this.showPage('processingPage');
        this.simulateProcessing();
    }

    simulateProcessing() {
        const steps = [
            { id: 'step1', text: 'Detecting calibration sheet', duration: 2000 },
            { id: 'step2', text: 'Analyzing pose landmarks', duration: 3000 },
            { id: 'step3', text: 'Computing measurements', duration: 4000 },
            { id: 'step4', text: 'Validating results', duration: 2000 }
        ];

        let currentStep = 0;

        const processStep = () => {
            if (currentStep < steps.length) {
                const step = steps[currentStep];
                const stepElement = document.getElementById(step.id);
                if (stepElement) {
                    stepElement.classList.add('complete');
                    const stepIcon = stepElement.querySelector('.step-icon');
                    if (stepIcon) {
                        stepIcon.textContent = '✓';
                    }
                }
                
                currentStep++;
                setTimeout(processStep, step.duration);
            } else {
                // Processing complete
                this.completeProcessing();
            }
        };

        // Start processing
        setTimeout(processStep, 1000);
    }

    completeProcessing() {
        // Generate measurements based on height
        const measurements = this.generateMeasurements();
        this.currentSession.measurements = measurements;
        this.currentSession.status = 'complete';
        this.currentSession.confidence_score = 0.85 + Math.random() * 0.1; // 0.85-0.95

        // Add session to storage
        const existingIndex = this.sampleSessions.findIndex(s => s.id === this.currentSession.id);
        if (existingIndex >= 0) {
            this.sampleSessions[existingIndex] = this.currentSession;
        } else {
            this.sampleSessions.push(this.currentSession);
        }
        this.saveToStorage();

        // Show success
        const processingContainer = document.getElementById('processingContainer');
        const successContainer = document.getElementById('successContainer');
        
        if (processingContainer) processingContainer.classList.add('hidden');
        if (successContainer) successContainer.classList.remove('hidden');
        
        const finalSessionId = document.getElementById('finalSessionId');
        const measurementCount = document.getElementById('measurementCount');
        const confidenceScore = document.getElementById('confidenceScore');
        
        if (finalSessionId) finalSessionId.textContent = this.currentSession.id;
        if (measurementCount) measurementCount.textContent = Object.keys(measurements).length;
        if (confidenceScore) confidenceScore.textContent = (this.currentSession.confidence_score * 100).toFixed(1) + '%';
    }

    generateMeasurements() {
        const height = this.currentSession.height;
        const garmentType = this.currentSession.garment_type;
        
        // Generate realistic measurements based on height
        const measurements = {
            "Date": new Date().toLocaleDateString('en-GB'),
            "Client Name": this.currentSession.client_name,
            "Phone / WhatsApp": this.currentSession.phone,
            "Email": this.currentSession.email || "",
            "Country/City": this.currentSession.location || "",
            "Garment Type": garmentType,
            "Units": "cm",
            "Height": height,
            "Weight": null,
            "Neck": this.calculateMeasurement(height, 0.22, 2),
            "Shoulder Width": this.calculateMeasurement(height, 0.26, 3),
            "Bust/Chest": this.calculateMeasurement(height, 0.56, 5),
            "Underbust": this.calculateMeasurement(height, 0.52, 4),
            "Waist": this.calculateMeasurement(height, 0.48, 6),
            "High Hip": this.calculateMeasurement(height, 0.52, 4),
            "Full Hip": this.calculateMeasurement(height, 0.56, 5),
            "Rise": this.calculateMeasurement(height, 0.20, 3),
            "Thigh": this.calculateMeasurement(height, 0.33, 4),
            "Knee": this.calculateMeasurement(height, 0.22, 3),
            "Calf": this.calculateMeasurement(height, 0.21, 3),
            "Ankle": this.calculateMeasurement(height, 0.14, 2),
            "Inseam": this.calculateMeasurement(height, 0.46, 4),
            "Outseam": this.calculateMeasurement(height, 0.61, 5),
            "Bicep": this.calculateMeasurement(height, 0.18, 3),
            "Elbow": this.calculateMeasurement(height, 0.16, 2),
            "Wrist": this.calculateMeasurement(height, 0.095, 1),
            "Sleeve Length": this.calculateMeasurement(height, 0.35, 4),
            "Front Waist Length": this.calculateMeasurement(height, 0.25, 3),
            "Back Waist Length": this.calculateMeasurement(height, 0.24, 3),
            "Back Width": this.calculateMeasurement(height, 0.21, 3),
            "Shoulder to Bust Point": garmentType === 'dress' ? this.calculateMeasurement(height, 0.15, 2) : null,
            "Bust Point to Bust Point": garmentType === 'dress' ? this.calculateMeasurement(height, 0.11, 1) : null,
            "Shoulder to Knee": this.calculateMeasurement(height, 0.33, 4),
            "Shoulder to Floor": this.calculateMeasurement(height, 0.83, 6),
            "Notes": "Regular fit preference, good posture"
        };

        // Apply tape measurement overrides if available
        if (this.currentSession.tapeMeasurements) {
            if (this.currentSession.tapeMeasurements.bust) {
                measurements["Bust/Chest"] = parseFloat(this.currentSession.tapeMeasurements.bust);
            }
            if (this.currentSession.tapeMeasurements.waist) {
                measurements["Waist"] = parseFloat(this.currentSession.tapeMeasurements.waist);
            }
            if (this.currentSession.tapeMeasurements.hip) {
                measurements["Full Hip"] = parseFloat(this.currentSession.tapeMeasurements.hip);
            }
        }

        return measurements;
    }

    calculateMeasurement(height, ratio, variance) {
        const base = height * ratio;
        const variation = (Math.random() - 0.5) * variance;
        return Math.round((base + variation) * 10) / 10;
    }

    viewSessionResults() {
        if (!this.currentSession) return;
        
        this.showSessionDetail(this.currentSession.id);
    }

    loadDashboard() {
        const tbody = document.getElementById('sessionsTableBody');
        if (!tbody) return;
        
        tbody.innerHTML = this.sampleSessions.map(session => `
            <tr onclick="app.showSessionDetail('${session.id}')" style="cursor: pointer;">
                <td>${session.id}</td>
                <td>${session.client_name}</td>
                <td>${session.phone}</td>
                <td>${this.capitalizeFirst(session.garment_type)}</td>
                <td><span class="status-badge ${session.status}">${this.capitalizeFirst(session.status.replace('_', ' '))}</span></td>
                <td>${session.confidence_score ? this.renderConfidenceScore(session.confidence_score) : '-'}</td>
                <td>${new Date(session.created_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn btn--outline btn--sm" onclick="event.stopPropagation(); app.showSessionDetail('${session.id}')">View</button>
                </td>
            </tr>
        `).join('');
    }

    renderConfidenceScore(score) {
        const percentage = Math.round(score * 100);
        const level = score >= 0.9 ? 'high' : score >= 0.7 ? 'medium' : 'low';
        return `
            <div class="confidence-score">
                <div class="confidence-bar">
                    <div class="confidence-fill ${level}" style="width: ${percentage}%"></div>
                </div>
                <span>${percentage}%</span>
            </div>
        `;
    }

    showSessionDetail(sessionId) {
        const session = this.sampleSessions.find(s => s.id === sessionId);
        if (!session) {
            alert('Session not found');
            return;
        }

        this.currentSession = session;
        
        const sessionTitle = document.getElementById('sessionTitle');
        const sessionSubtitle = document.getElementById('sessionSubtitle');
        
        if (sessionTitle) {
            sessionTitle.textContent = `${session.client_name} - ${session.id}`;
        }
        if (sessionSubtitle) {
            sessionSubtitle.textContent = `${this.capitalizeFirst(session.garment_type)} • ${session.status} • ${new Date(session.created_at).toLocaleDateString()}`;
        }

        // Load photos
        this.loadSessionPhotos(session);
        
        // Load measurements
        this.loadSessionMeasurements(session);
        
        // Load notes
        const sessionNotes = document.getElementById('sessionNotes');
        if (sessionNotes) {
            sessionNotes.value = session.measurements?.Notes || '';
        }

        this.showPage('sessionDetailPage');
    }

    loadSessionPhotos(session) {
        const gallery = document.getElementById('photoGallery');
        if (!gallery) return;
        
        if (session.photos && session.photos.length > 0) {
            gallery.innerHTML = session.photos.map((photo, index) => `
                <div class="photo-item" onclick="app.showPhotoLightbox('${photo.url}', '${this.capitalizeFirst(photo.type.replace('-', ' '))}', ${index})">
                    <img src="${photo.url}" alt="${photo.type} view">
                    <div class="photo-label">${this.capitalizeFirst(photo.type.replace('-', ' '))}</div>
                </div>
            `).join('');
        } else {
            // Generate placeholder photos for demo
            gallery.innerHTML = this.photoTypes.map(type => `
                <div class="photo-item">
                    <div style="width: 100%; height: 150px; background: var(--color-bg-2); display: flex; align-items: center; justify-content: center; color: var(--color-text-secondary);">
                        📷 ${this.capitalizeFirst(type.replace('-', ' '))}
                    </div>
                    <div class="photo-label">${this.capitalizeFirst(type.replace('-', ' '))}</div>
                </div>
            `).join('');
        }
    }

    loadSessionMeasurements(session) {
        const grid = document.getElementById('measurementsGrid');
        if (!grid) return;
        
        const measurements = session.measurements || this.generateDemoMeasurements(session);
        
        // Group measurements by category
        const categories = {
            'Personal Info': ['Client Name', 'Phone / WhatsApp', 'Email', 'Country/City', 'Height', 'Garment Type'],
            'Upper Body': ['Neck', 'Shoulder Width', 'Bust/Chest', 'Underbust', 'Back Width'],
            'Core': ['Waist', 'High Hip', 'Full Hip', 'Rise'],
            'Lower Body': ['Thigh', 'Knee', 'Calf', 'Ankle', 'Inseam', 'Outseam'],
            'Arms': ['Bicep', 'Elbow', 'Wrist', 'Sleeve Length'],
            'Lengths': ['Front Waist Length', 'Back Waist Length', 'Shoulder to Knee', 'Shoulder to Floor']
        };

        let html = '';
        
        Object.entries(categories).forEach(([category, fields]) => {
            fields.forEach(field => {
                if (measurements[field] !== null && measurements[field] !== undefined && measurements[field] !== '') {
                    const confidence = this.generateConfidence();
                    const flags = this.generateFlags(field, confidence);
                    
                    html += `
                        <div class="measurement-item">
                            <div class="measurement-header">
                                <span class="measurement-label">${field}</span>
                                <span class="measurement-confidence">${(confidence * 100).toFixed(0)}%</span>
                            </div>
                            <div class="measurement-value">
                                <input type="number" class="measurement-input" data-field="${field}" 
                                       value="${measurements[field]}" step="0.1" disabled>
                                <span class="measurement-unit">cm</span>
                            </div>
                            <div class="measurement-flags">
                                ${flags.map(flag => `<span class="measurement-flag ${flag.type}">${flag.text}</span>`).join('')}
                            </div>
                        </div>
                    `;
                }
            });
        });
        
        grid.innerHTML = html;
    }

    generateDemoMeasurements(session) {
        const height = session.height || 175;
        return {
            "Date": new Date(session.created_at).toLocaleDateString('en-GB'),
            "Client Name": session.client_name,
            "Phone / WhatsApp": session.phone,
            "Email": session.email || "",
            "Country/City": session.location || "",
            "Garment Type": session.garment_type,
            "Units": "cm",
            "Height": height,
            "Weight": null,
            "Neck": this.calculateMeasurement(height, 0.22, 2),
            "Shoulder Width": this.calculateMeasurement(height, 0.26, 3),
            "Bust/Chest": this.calculateMeasurement(height, 0.56, 5),
            "Underbust": this.calculateMeasurement(height, 0.52, 4),
            "Waist": this.calculateMeasurement(height, 0.48, 6),
            "High Hip": this.calculateMeasurement(height, 0.52, 4),
            "Full Hip": this.calculateMeasurement(height, 0.56, 5),
            "Rise": this.calculateMeasurement(height, 0.20, 3),
            "Thigh": this.calculateMeasurement(height, 0.33, 4),
            "Knee": this.calculateMeasurement(height, 0.22, 3),
            "Calf": this.calculateMeasurement(height, 0.21, 3),
            "Ankle": this.calculateMeasurement(height, 0.14, 2),
            "Inseam": this.calculateMeasurement(height, 0.46, 4),
            "Outseam": this.calculateMeasurement(height, 0.61, 5),
            "Bicep": this.calculateMeasurement(height, 0.18, 3),
            "Elbow": this.calculateMeasurement(height, 0.16, 2),
            "Wrist": this.calculateMeasurement(height, 0.095, 1),
            "Sleeve Length": this.calculateMeasurement(height, 0.35, 4),
            "Front Waist Length": this.calculateMeasurement(height, 0.25, 3),
            "Back Waist Length": this.calculateMeasurement(height, 0.24, 3),
            "Back Width": this.calculateMeasurement(height, 0.21, 3),
            "Shoulder to Knee": this.calculateMeasurement(height, 0.33, 4),
            "Shoulder to Floor": this.calculateMeasurement(height, 0.83, 6),
            "Notes": "Regular fit preference, good posture"
        };
    }

    generateConfidence() {
        return 0.7 + Math.random() * 0.3; // 0.7 to 1.0
    }

    generateFlags(field, confidence) {
        const flags = [];
        
        if (this.currentSession.tapeMeasurements) {
            const tapeFields = { 'Bust/Chest': 'bust', 'Waist': 'waist', 'Full Hip': 'hip' };
            if (tapeFields[field] && this.currentSession.tapeMeasurements[tapeFields[field]]) {
                flags.push({ type: 'verified', text: '✓ Tape Verified' });
            }
        }
        
        if (confidence < 0.8) {
            flags.push({ type: 'low-confidence', text: '⚠ Low Confidence' });
        }
        
        if (confidence < 0.7) {
            flags.push({ type: 'needs-review', text: '⚠ Needs Review' });
        }
        
        return flags;
    }

    showPhotoLightbox(url, title, index) {
        const lightboxImage = document.getElementById('lightboxImage');
        const lightboxTitle = document.getElementById('lightboxTitle');
        const lightbox = document.getElementById('photoLightbox');
        
        if (lightboxImage) lightboxImage.src = url;
        if (lightboxTitle) lightboxTitle.textContent = title;
        
        // Show validation info if available
        const lightboxValidation = document.getElementById('lightboxValidation');
        if (lightboxValidation && this.currentSession.photos && this.currentSession.photos[index]) {
            const validation = this.currentSession.photos[index].validation;
            if (validation) {
                const validationHtml = validation.map(check => `
                    <div class="validation-check ${check.status}">
                        <span class="check-icon">${check.status === 'success' ? '✓' : '⚠'}</span>
                        <span>${check.text}</span>
                    </div>
                `).join('');
                lightboxValidation.innerHTML = validationHtml;
            }
        }
        
        if (lightbox) lightbox.classList.remove('hidden');
    }

    hideLightbox() {
        const lightbox = document.getElementById('photoLightbox');
        if (lightbox) {
            lightbox.classList.add('hidden');
        }
    }

    enableMeasurementEdit() {
        document.querySelectorAll('.measurement-input').forEach(input => {
            input.disabled = false;
            input.style.background = 'var(--color-surface)';
            input.style.border = '1px solid var(--color-border)';
        });
        
        const editBtn = document.getElementById('editMeasurements');
        const saveBtn = document.getElementById('saveMeasurements');
        const cancelBtn = document.getElementById('cancelEdit');
        
        if (editBtn) editBtn.classList.add('hidden');
        if (saveBtn) saveBtn.classList.remove('hidden');
        if (cancelBtn) cancelBtn.classList.remove('hidden');
    }

    saveMeasurementEdits() {
        const updates = {};
        document.querySelectorAll('.measurement-input').forEach(input => {
            const field = input.dataset.field;
            const value = parseFloat(input.value) || input.value;
            updates[field] = value;
        });
        
        // Update session measurements
        if (!this.currentSession.measurements) {
            this.currentSession.measurements = {};
        }
        Object.assign(this.currentSession.measurements, updates);
        
        // Update notes
        const sessionNotes = document.getElementById('sessionNotes');
        if (sessionNotes) {
            this.currentSession.measurements.Notes = sessionNotes.value;
        }
        
        // Save to storage
        const sessionIndex = this.sampleSessions.findIndex(s => s.id === this.currentSession.id);
        if (sessionIndex >= 0) {
            this.sampleSessions[sessionIndex] = this.currentSession;
            this.saveToStorage();
        }
        
        this.cancelMeasurementEdit();
        alert('Measurements saved successfully!');
    }

    cancelMeasurementEdit() {
        document.querySelectorAll('.measurement-input').forEach(input => {
            input.disabled = true;
            input.style.background = 'transparent';
            input.style.border = 'none';
        });
        
        const editBtn = document.getElementById('editMeasurements');
        const saveBtn = document.getElementById('saveMeasurements');
        const cancelBtn = document.getElementById('cancelEdit');
        
        if (editBtn) editBtn.classList.remove('hidden');
        if (saveBtn) saveBtn.classList.add('hidden');
        if (cancelBtn) cancelBtn.classList.add('hidden');
    }

    showExportModal() {
        const modal = document.getElementById('exportModal');
        if (modal) {
            modal.classList.remove('hidden');
        }
    }

    hideModal() {
        document.querySelectorAll('.modal').forEach(modal => {
            modal.classList.add('hidden');
        });
    }

    exportData(format) {
        if (!this.currentSession || !this.currentSession.measurements) {
            alert('No measurement data to export');
            return;
        }

        const measurements = this.currentSession.measurements;
        
        try {
            if (format === 'csv') {
                this.exportCSV(measurements);
            } else if (format === 'excel') {
                this.exportExcel(measurements);
            }
        } catch (error) {
            console.error('Export error:', error);
            alert('Export failed. Please try again.');
        }
        
        this.hideModal();
    }

    exportCSV(measurements) {
        const headers = Object.keys(measurements).filter(key => 
            measurements[key] !== null && measurements[key] !== undefined && measurements[key] !== ''
        );
        const values = headers.map(key => measurements[key]);
        
        const csvContent = [
            headers.join(','),
            values.map(value => 
                typeof value === 'string' && value.includes(',') ? `"${value}"` : value
            ).join(',')
        ].join('\n');
        
        this.downloadFile(csvContent, `${this.currentSession.client_name}_measurements.csv`, 'text/csv');
    }

    exportExcel(measurements) {
        // Simulate Excel export by creating a structured text file
        let content = 'BodyFit Measurements Export\n';
        content += '='.repeat(40) + '\n\n';
        content += `Client: ${measurements['Client Name']}\n`;
        content += `Session ID: ${this.currentSession.id}\n`;
        content += `Date: ${measurements['Date']}\n`;
        content += `Garment Type: ${measurements['Garment Type']}\n\n`;
        
        content += 'Measurements:\n';
        content += '-'.repeat(20) + '\n';
        
        Object.entries(measurements).forEach(([key, value]) => {
            if (value !== null && value !== undefined && value !== '' && 
                !['Client Name', 'Date', 'Garment Type'].includes(key)) {
                content += `${key}:\t${value}\n`;
            }
        });
        
        content += '\n\nExported on: ' + new Date().toLocaleString();
        
        this.downloadFile(content, `${this.currentSession.client_name}_measurements.txt`, 'text/plain');
    }

    downloadFile(content, filename, contentType) {
        try {
            const blob = new Blob([content], { type: contentType });
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = filename;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
            
            alert(`File "${filename}" downloaded successfully!`);
        } catch (error) {
            console.error('Download error:', error);
            alert('Download failed. Please try again.');
        }
    }

    shareWhatsApp() {
        const phone = this.currentSession.phone.replace(/[^\d]/g, '');
        const sessionLink = `${window.location.origin}/?session=${this.currentSession.id}`;
        const message = `Hi ${this.currentSession.client_name}! Your body measurements are ready for review. Session ID: ${this.currentSession.id}. View at: ${sessionLink}`;
        const whatsappUrl = `https://wa.me/${phone}?text=${encodeURIComponent(message)}`;
        
        window.open(whatsappUrl, '_blank');
        this.hideModal();
    }

    createSessionLink() {
        const sessionId = 'sess_' + Date.now();
        const link = `${window.location.origin}/?session=${sessionId}`;
        
        if (navigator.clipboard) {
            navigator.clipboard.writeText(link).then(() => {
                alert(`Session link created and copied to clipboard:\n${link}`);
            }).catch(() => {
                this.showSessionLinkAlert(link);
            });
        } else {
            this.showSessionLinkAlert(link);
        }
    }

    showSessionLinkAlert(link) {
        alert(`Session link created:\n${link}\n\nPlease copy this link manually.`);
    }

    capitalizeFirst(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    showLoadingMessage(message) {
        const loadingOverlay = document.getElementById('loadingOverlay');
        const loadingText = document.getElementById('loadingText');
        
        if (loadingText) loadingText.textContent = message;
        if (loadingOverlay) loadingOverlay.classList.remove('hidden');
    }

    hideLoadingMessage() {
        const loadingOverlay = document.getElementById('loadingOverlay');
        if (loadingOverlay) loadingOverlay.classList.add('hidden');
    }

    showErrorMessage(message) {
        // Create error message element if it doesn't exist
        let errorDiv = document.getElementById('cameraError');
        if (!errorDiv) {
            errorDiv = document.createElement('div');
            errorDiv.id = 'cameraError';
            errorDiv.className = 'error-message';
            errorDiv.style.cssText = `
                background: #fee;
                border: 1px solid #fcc;
                color: #c33;
                padding: 12px;
                border-radius: 4px;
                margin: 8px 0;
                text-align: left;
                font-size: 14px;
                line-height: 1.4;
            `;
        }
        
        errorDiv.innerHTML = `
            <strong>Camera Error:</strong> ${message}
            <button onclick="this.parentElement.style.display='none'" style="float: right; background: none; border: none; color: #c33; cursor: pointer; font-size: 16px;">&times;</button>
        `;
        
        // Insert error message in the photo upload area
        const uploadArea = document.getElementById('photoUploadArea');
        if (uploadArea) {
            uploadArea.appendChild(errorDiv);
        }
    }
}

// Initialize the app
const app = new BodyMeasurementApp();