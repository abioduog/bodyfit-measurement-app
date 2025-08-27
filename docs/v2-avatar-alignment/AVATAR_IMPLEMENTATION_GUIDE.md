# Avatar Alignment Implementation Guide

**Version**: 2.0  
**Target Branch**: `feature/avatar-alignment-v2`  
**Status**: Implementation Ready  
**Date**: August 27, 2025  

---

## Overview

This guide provides step-by-step instructions for implementing the avatar alignment system that replaces the physical calibration sheet workflow. This implementation removes the printing requirement and creates a fully digital measurement experience.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Frontend Changes](#frontend-changes)
3. [Backend Changes](#backend-changes)
4. [Asset Integration](#asset-integration)
5. [Testing Requirements](#testing-requirements)
6. [Performance Considerations](#performance-considerations)

---

## Prerequisites

### Required Files to Modify
- `index.html` - Remove calibration page, add avatar overlay
- `app.js` - Remove calibration logic, implement avatar system
- `style.css` - Add avatar overlay styles
- `backend/measurement_processor.py` - Height-based scaling implementation
- `backend/main.py` - API endpoint updates (minimal)

### Required Assets
- 4 Avatar SVG files (see [AVATAR_ASSETS_SPEC.md](AVATAR_ASSETS_SPEC.md))
- Updated CSS for overlay positioning
- Mobile-responsive overlay system

---

## Frontend Changes

### 1. Remove Calibration Page (index.html)

#### Step 1.1: Remove Calibration Page HTML
Find and **completely remove** this entire section:

```html
<!-- REMOVE THIS ENTIRE BLOCK -->
<div id="calibrationPage" class="page">
    <div class="container">
        <div class="progress-bar">
            <div class="progress" style="width: 33.3%"></div>
        </div>
        
        <div class="step-content">
            <!-- ... entire calibration page content ... -->
        </div>
    </div>
</div>
<!-- END REMOVAL -->
```

#### Step 1.2: Update Progress Bar References
Update progress bar percentages to account for removed step:

```html
<!-- OLD: 6 steps (16.6%, 33.3%, 50%, 66.6%, 83.3%, 100%) -->
<!-- NEW: 5 steps (20%, 40%, 60%, 80%, 100%) -->

<!-- Client Info Page -->
<div class="progress" style="width: 20%"></div>

<!-- Consent Page -->  
<div class="progress" style="width: 40%"></div>

<!-- Photo Capture Page -->
<div class="progress" style="width: 60%"></div>

<!-- Tape Measurement Page -->
<div class="progress" style="width: 80%"></div>

<!-- Results Page -->
<div class="progress" style="width: 100%"></div>
```

### 2. Add Avatar Overlay System (index.html)

#### Step 2.1: Modify Photo Capture Container
Find the `photoCaptorePage` and update the camera container:

```html
<!-- FIND this section in photoCaptorePage -->
<div class="camera-container">
    <video id="cameraPreview" autoplay muted playsinline></video>
    <canvas id="photoCanvas" style="display: none;"></canvas>
    
    <!-- ADD this avatar overlay -->
    <div id="avatarOverlay" class="avatar-overlay">
        <!-- Avatar will be loaded dynamically via CSS background-image -->
    </div>
    
    <!-- Keep existing capture button -->
    <button id="captureBtn" class="btn btn--primary capture-btn">
        <span class="btn-text">Take Photo</span>
    </button>
</div>
```

#### Step 2.2: Update Photo Instructions Container
Find and update the instruction display:

```html
<!-- FIND photoInstructionContent section -->
<div class="instruction-content">
    <h3 id="photoInstructionTitle">Front View</h3>
    <div id="photoInstructionContent">
        <!-- Instructions will be updated via JavaScript -->
    </div>
    <div class="pose-guidance">
        <p class="guidance-text">💡 <strong>Align your body with the on-screen avatar guide</strong></p>
        <p class="guidance-text">📱 Ensure your full body is visible in the camera view</p>
    </div>
</div>
```

### 3. Update JavaScript Logic (app.js)

#### Step 3.1: Remove Calibration-Related Code

**Remove these methods entirely:**

```javascript
// REMOVE these methods from BodyMeasurementApp class
showCalibrationPage() { ... }
handleCalibrationDownload() { ... }
generateCalibrationPDF() { ... }
backToConsent() { ... }
proceedToPhotoCapture() { ... }
```

**Remove calibration event listeners from init():**

```javascript
// REMOVE these lines from the init() method
this.bindEvent('downloadCalibration', this.handleCalibrationDownload);
this.bindEvent('backToConsent', () => this.showPage('consentPage'));
this.bindEvent('proceedToPhotoCapture', () => this.showPage('photoCaptorePage'));
```

#### Step 3.2: Update Photo Instructions Object

**Replace the existing photoInstructions object:**

```javascript
// UPDATE this object in the constructor
this.photoInstructions = {
    'front': {
        title: 'Front View - Align with Avatar',
        content: [
            'Stand straight facing the camera',
            'Align your body with the blue avatar outline',
            'Arms slightly away from your body',
            'Ensure your full body is visible from head to toes',
            'Camera should be at chest height'
        ]
    },
    'side': {
        title: 'Side View - Match the Profile', 
        content: [
            'Turn 90 degrees to show your side profile',
            'Match the avatar\'s side pose exactly',
            'Stand straight with arms at your sides',
            'Full profile should be visible',
            'Keep your posture natural and relaxed'
        ]
    },
    'back': {
        title: 'Back View - Align from Behind',
        content: [
            'Turn to face away from the camera',
            'Align your back with the avatar outline',
            'Stand straight with arms slightly away from body',
            'Ensure your full back is captured',
            'Camera should be at the same height'
        ]
    },
    'arm-relaxed': {
        title: 'Arms Relaxed - Final Pose',
        content: [
            'Face the camera again',
            'Match the relaxed arm position in the avatar',
            'Let your arms hang naturally at your sides',
            'This helps measure sleeve length accurately',
            'Maintain good posture throughout'
        ]
    }
};
```

#### Step 3.3: Add Avatar Management Methods

**Add these new methods to the BodyMeasurementApp class:**

```javascript
/**
 * Initialize avatar overlay system
 */
initializeAvatarSystem() {
    const avatarOverlay = document.getElementById('avatarOverlay');
    if (avatarOverlay) {
        // Set initial avatar (will be updated in updatePhotoCaptureUI)
        this.updateAvatarOverlay(this.currentPhotoIndex);
    }
}

/**
 * Update avatar overlay based on current photo type
 * @param {number} photoIndex - Current photo index (0-3)
 */
updateAvatarOverlay(photoIndex) {
    const avatarOverlay = document.getElementById('avatarOverlay');
    const photoType = this.photoTypes[photoIndex];
    
    if (avatarOverlay && photoType) {
        // Update avatar image based on current pose
        avatarOverlay.className = `avatar-overlay avatar-${photoType}`;
        
        // Add fade transition for smooth avatar changes
        avatarOverlay.style.opacity = '0';
        
        setTimeout(() => {
            avatarOverlay.style.backgroundImage = `url('assets/avatars/${photoType}-avatar.svg')`;
            avatarOverlay.style.opacity = '0.6';
        }, 200);
    }
}

/**
 * Updated photo capture UI method (modify existing)
 */
updatePhotoCaptureUI() {
    const photoType = this.photoTypes[this.currentPhotoIndex];
    const instruction = this.photoInstructions[photoType];
    
    // Update instruction content
    document.getElementById('photoInstructionTitle').textContent = instruction.title;
    const contentDiv = document.getElementById('photoInstructionContent');
    contentDiv.innerHTML = instruction.content
        .map(item => `<li class="instruction-item">${item}</li>`)
        .join('');
    
    // Update photo counter
    document.getElementById('photoCounter').textContent = 
        `Photo ${this.currentPhotoIndex + 1} of ${this.photoTypes.length}`;
    
    // Update avatar overlay - NEW ADDITION
    this.updateAvatarOverlay(this.currentPhotoIndex);
    
    // Update capture button text
    const captureBtn = document.getElementById('captureBtn');
    const btnText = captureBtn.querySelector('.btn-text');
    btnText.textContent = this.currentPhotoIndex === this.photoTypes.length - 1 ? 
        'Take Final Photo' : 'Take Photo';
}
```

#### Step 3.4: Update Navigation Flow

**Update the consent page navigation:**

```javascript
// FIND the proceedToCalibration method and REPLACE with:
proceedToPhotoCapture() {
    // Skip calibration page entirely, go straight to photo capture
    this.showPage('photoCaptorePage');
    this.initializeCamera();
    this.initializeAvatarSystem(); // NEW: Initialize avatar system
}

// UPDATE event listener in init():
// FIND: this.bindEvent('proceedToCalibration', () => this.showPage('calibrationPage'));
// REPLACE WITH:
this.bindEvent('proceedToCalibration', () => this.proceedToPhotoCapture());
```

### 4. Add CSS Styles (style.css)

#### Step 4.1: Add Avatar Overlay Styles

**Add these styles to style.css:**

```css
/* Avatar Overlay System */
.avatar-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-repeat: no-repeat;
    background-position: center center;
    background-size: contain;
    opacity: 0.6;
    pointer-events: none; /* Allow camera interaction through overlay */
    z-index: 10;
    transition: opacity 0.3s ease, background-image 0.3s ease;
}

/* Avatar-specific styles */
.avatar-front {
    background-image: url('assets/avatars/front-avatar.svg');
}

.avatar-side {
    background-image: url('assets/avatars/side-avatar.svg');
}

.avatar-back {
    background-image: url('assets/avatars/back-avatar.svg');
}

.avatar-arm-relaxed {
    background-image: url('assets/avatars/arm-relaxed-avatar.svg');
}

/* Mobile responsiveness */
@media (max-width: 768px) {
    .avatar-overlay {
        background-size: contain;
        opacity: 0.5; /* Slightly more transparent on mobile */
    }
}

/* High contrast mode for accessibility */
@media (prefers-contrast: high) {
    .avatar-overlay {
        opacity: 0.8;
        filter: contrast(1.5);
    }
}

/* Camera container updates */
.camera-container {
    position: relative;
    overflow: hidden;
}

/* Pose guidance styling */
.pose-guidance {
    margin-top: 1rem;
    padding: 1rem;
    background: linear-gradient(135deg, #e3f2fd, #f0f8ff);
    border-radius: 8px;
    border-left: 4px solid #2196f3;
}

.guidance-text {
    margin: 0.5rem 0;
    color: #1565c0;
    font-size: 0.9rem;
    font-weight: 500;
}
```

---

## Backend Changes

### 1. Update ValidationResult (measurement_processor.py)

#### Step 1.1: Modify ValidationResult Class

```python
@dataclass
class ValidationResult:
    """Validation result from pose detection and quality checks"""
    pose_detected: bool = False
    pose_alignment_successful: bool = False  # RENAMED from calibration_found
    image_quality_good: bool = False
    lighting_adequate: bool = False
    pose_alignment_score: float = 0.0
    overall_confidence: float = 0.0
    height_detection_confidence: float = 0.0  # NEW: Height detection confidence
    body_height_pixels: Optional[float] = None  # NEW: Detected height in pixels
    warnings: List[str] = field(default_factory=list)
```

### 2. Implement Height-Based Scaling

#### Step 2.1: Add Height Detection Method

```python
def detect_body_height_pixels(self, image_array: np.ndarray, pose_landmarks) -> Tuple[float, float]:
    """
    Detect body height in pixels using MediaPipe landmarks
    Returns: (height_pixels, confidence_score)
    """
    if not pose_landmarks or not pose_landmarks.landmark:
        return 0.0, 0.0
    
    try:
        # Get image dimensions
        h, w = image_array.shape[:2]
        
        # Key landmarks for height calculation
        # Nose (landmark 0) as head reference
        head_landmark = pose_landmarks.landmark[0]
        
        # Ankle landmarks (27, 28) as feet reference
        left_ankle = pose_landmarks.landmark[27]
        right_ankle = pose_landmarks.landmark[28]
        
        # Use the lower ankle for more accurate height
        foot_y = max(left_ankle.y, right_ankle.y)
        head_y = head_landmark.y
        
        # Convert normalized coordinates to pixels
        head_y_px = head_y * h
        foot_y_px = foot_y * h
        
        # Calculate height in pixels
        height_pixels = abs(foot_y_px - head_y_px)
        
        # Calculate confidence based on landmark visibility
        head_confidence = head_landmark.visibility
        ankle_confidence = min(left_ankle.visibility, right_ankle.visibility)
        overall_confidence = (head_confidence + ankle_confidence) / 2
        
        return height_pixels, overall_confidence
        
    except Exception as e:
        logger.error(f"Height detection failed: {e}")
        return 0.0, 0.0

def calculate_scaling_factor(self, session_data: Dict, height_pixels: float) -> float:
    """
    Calculate cm per pixel ratio using detected height and user input
    """
    try:
        # Get user's self-reported height from session data
        reported_height_cm = session_data.get('height_cm', 0)
        
        if not reported_height_cm or height_pixels <= 0:
            logger.warning("Invalid height data for scaling calculation")
            return 0.0
        
        # Calculate scaling factor
        cm_per_pixel = reported_height_cm / height_pixels
        
        # Sanity check: typical values should be between 0.1 and 2.0
        if not (0.1 <= cm_per_pixel <= 2.0):
            logger.warning(f"Unusual scaling factor: {cm_per_pixel}")
        
        return cm_per_pixel
        
    except Exception as e:
        logger.error(f"Scaling calculation failed: {e}")
        return 0.0
```

#### Step 2.2: Update Main Processing Method

```python
async def process_images(self, session_data: Dict, processing_mode: ProcessingMode) -> MeasurementResult:
    """
    Updated main processing method with height-based scaling
    """
    try:
        photos = session_data.get('photos', [])
        if len(photos) < 4:
            raise ValueError("Insufficient photos for processing")
        
        # Find front-view photo for height detection
        front_photo = None
        for photo in photos:
            if photo.get('view_type') == 'front':
                front_photo = photo
                break
        
        if not front_photo:
            raise ValueError("Front view photo required for height detection")
        
        # Process front photo for height detection
        front_image = await self.load_image(front_photo['image_data'])
        front_landmarks = await self.detect_pose(front_image)
        
        # Calculate height and scaling factor
        height_pixels, height_confidence = self.detect_body_height_pixels(front_image, front_landmarks)
        scaling_factor = self.calculate_scaling_factor(session_data, height_pixels)
        
        if scaling_factor <= 0:
            raise ValueError("Could not establish measurement scale")
        
        # Process all photos with established scaling
        measurements = await self.extract_measurements_with_scaling(
            photos, scaling_factor, processing_mode
        )
        
        # Create result with new validation structure
        validation_result = ValidationResult(
            pose_detected=True,
            pose_alignment_successful=height_confidence > 0.7,
            image_quality_good=True,
            lighting_adequate=True,
            pose_alignment_score=height_confidence,
            overall_confidence=height_confidence,
            height_detection_confidence=height_confidence,
            body_height_pixels=height_pixels
        )
        
        return MeasurementResult(
            measurements=measurements,
            validation_result=validation_result,
            processing_mode=processing_mode,
            confidence_score=height_confidence
        )
        
    except Exception as e:
        logger.error(f"Image processing failed: {e}")
        raise
```

### 3. Remove Calibration Detection Code

#### Step 3.1: Remove/Comment Out Old Methods

```python
# REMOVE or comment out these methods:
# def detect_calibration_sheet(self, image_array: np.ndarray) -> CalibrationResult:
# def find_reference_squares(self, image_array: np.ndarray) -> List[Dict]:
# def calculate_pixel_to_cm_ratio(self, squares: List[Dict]) -> float:
```

---

## Asset Integration

### 1. Avatar SVG Creation

Create 4 SVG files in `assets/avatars/`:

- `front-avatar.svg` - Front-facing human silhouette
- `side-avatar.svg` - Side profile silhouette  
- `back-avatar.svg` - Back-facing silhouette
- `arm-relaxed-avatar.svg` - Front-facing with arms relaxed

**SVG Requirements** (see [AVATAR_ASSETS_SPEC.md](AVATAR_ASSETS_SPEC.md) for details):
- Dimensions: 300x600px viewBox
- Stroke width: 3px
- Fill: transparent
- Stroke: #2196F3 (blue)
- Mobile-optimized vector graphics

---

## Testing Requirements

### 1. Frontend Testing Checklist

- [ ] Calibration page is completely removed
- [ ] Avatar overlays display correctly for all 4 poses
- [ ] Smooth transitions between avatar changes
- [ ] Mobile responsiveness on iOS Safari and Chrome
- [ ] Touch interactions work through avatar overlay
- [ ] Progress bar reflects new 5-step workflow

### 2. Backend Testing Checklist

- [ ] Height detection accuracy within ±5% on test images
- [ ] Scaling factor calculation produces reasonable values (0.1-2.0)
- [ ] Processing works without calibration sheet detection
- [ ] API responses match expected format
- [ ] Error handling for missing/invalid height data

### 3. Integration Testing

- [ ] Complete user flow from info to results
- [ ] Measurements accuracy comparable to v1.0
- [ ] Session data properly includes height-based scaling
- [ ] Export functionality works with new measurement data

---

## Performance Considerations

### 1. Frontend Optimization

- **SVG Optimization**: Minimize avatar file sizes (<5KB each)
- **Caching Strategy**: Browser cache for avatar assets
- **Lazy Loading**: Load avatars only when needed
- **Transition Performance**: CSS transforms over JavaScript animations

### 2. Backend Optimization

- **MediaPipe Efficiency**: Process front photo first for scaling
- **Memory Usage**: Release image data after height detection
- **Error Recovery**: Fallback to estimated scaling if height detection fails

### 3. Mobile Performance

- **Network Usage**: Optimized avatar assets for mobile networks
- **Battery Life**: Minimize camera processing overhead  
- **Memory**: Efficient image handling on mobile devices

---

## Rollout Strategy

### 1. Development Testing
- Local testing with avatar overlays
- Cross-browser compatibility verification
- Mobile device testing

### 2. Staging Deployment
- Feature flag implementation
- Limited user testing
- Performance monitoring

### 3. Production Rollout
- Gradual rollout (20% → 50% → 100%)
- A/B testing against calibration sheet version
- Real-time monitoring of completion rates

---

**Next Steps**: Proceed with [AVATAR_ASSETS_SPEC.md](AVATAR_ASSETS_SPEC.md) for detailed asset creation guidelines.