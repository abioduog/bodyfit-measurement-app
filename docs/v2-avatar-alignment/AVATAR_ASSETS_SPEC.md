# Avatar Assets Specification

**Version**: 2.0  
**Feature**: Avatar Alignment System  
**Branch**: `feature/avatar-alignment-v2`  
**Date**: August 27, 2025  

---

## Overview

This document provides comprehensive specifications for the 4 avatar SVG assets required for the on-screen alignment system. These avatars replace the physical calibration sheet and guide users through proper pose positioning for each photo capture stage.

## Design Philosophy

### Principles
- **Clarity**: High contrast silhouettes that are easily visible against any background
- **Universal**: Gender-neutral designs that work for all body types
- **Consistency**: Standardized proportions and styling across all 4 avatars
- **Mobile-First**: Optimized for mobile devices with clear visibility at small sizes
- **Accessibility**: High contrast ratios meeting WCAG 2.1 AA standards

### Visual Style
- **Format**: SVG (Scalable Vector Graphics)
- **Color Scheme**: Semi-transparent overlay with high contrast outline
- **Proportions**: Average human proportions (7.5-8 head lengths)
- **File Size**: <5KB per SVG for optimal mobile performance
- **Responsive**: Scalable without quality loss on any screen size

## Avatar Specifications

### 1. Front Avatar (`front-avatar.svg`)

**Pose Requirements:**
- Standing straight, feet shoulder-width apart
- Arms at sides with slight space between arms and torso
- Hands relaxed, fingers slightly separated
- Head facing forward, chin parallel to ground
- Weight evenly distributed on both feet

**Key Landmarks:**
- Top of head clearly defined
- Shoulder width clearly marked
- Natural waistline visible
- Hip width apparent
- Full leg length from hip to ankle
- Foot placement guides

**Critical Measurements Enabled:**
- Full height (head to toe)
- Shoulder width
- Chest/bust circumference reference points
- Waist circumference reference
- Hip circumference reference
- Overall body proportions

### 2. Side Avatar (`side-avatar.svg`)

**Pose Requirements:**
- Perfect profile view (90-degree angle to camera)
- Standing straight with natural posture
- Arms hanging naturally at sides
- One foot slightly forward for balance
- Head in natural position (not turned)

**Key Landmarks:**
- Clear head profile outline
- Neck to shoulder line
- Natural spine curvature
- Chest projection (front to back depth)
- Natural waist curve
- Hip projection
- Leg alignment
- Foot positioning guide

**Critical Measurements Enabled:**
- Body depth measurements
- Posture alignment verification
- Natural waist position
- Back curve measurements
- Overall side silhouette

### 3. Back Avatar (`back-avatar.svg`)

**Pose Requirements:**
- Back facing camera directly
- Feet shoulder-width apart
- Arms at sides with clear separation from torso
- Head straight (back of head visible)
- Natural standing posture

**Key Landmarks:**
- Back of head outline
- Shoulder blade area definition
- Natural waist curve from behind
- Hip width from back view
- Arm positioning guides
- Leg separation guides

**Critical Measurements Enabled:**
- Back width measurements
- Shoulder blade positioning
- Back waist definition
- Hip measurements from rear
- Overall back silhouette verification

### 4. Arm-Relaxed Avatar (`arm-relaxed-avatar.svg`)

**Pose Requirements:**
- Standing straight, facing camera
- Arms extended horizontally at shoulder height
- Palms facing forward or down
- Fingers relaxed and slightly separated
- Shoulders level and relaxed (not raised)

**Key Landmarks:**
- Full arm span clearly marked
- Shoulder to fingertip measurement guides
- Upper arm definition
- Forearm length guides
- Hand positioning markers
- Shoulder level indicators

**Critical Measurements Enabled:**
- Full arm span (fingertip to fingertip)
- Shoulder width verification
- Upper arm circumference reference
- Forearm length measurements
- Shoulder positioning check

## Technical Specifications

### SVG Structure
```xml
<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="400" viewBox="0 0 200 400" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      .avatar-outline { 
        fill: none; 
        stroke: #00ff88; 
        stroke-width: 3; 
        opacity: 0.8; 
      }
      .avatar-fill { 
        fill: #00ff88; 
        opacity: 0.2; 
      }
    </style>
  </defs>
  <!-- Avatar paths here -->
</svg>
```

### Color Specifications
- **Primary Outline**: `#00ff88` (bright green) - high visibility
- **Fill Color**: `#00ff88` with 20% opacity
- **Stroke Width**: 3px for mobile visibility
- **Overall Opacity**: 80% to allow camera view through

### Dimensions & Responsive Design
- **Base Canvas**: 200×400px (1:2 aspect ratio)
- **ViewBox**: Maintains aspect ratio across all screen sizes
- **Mobile Optimization**: Minimum 150px height for phone screens
- **Desktop Scaling**: Up to 600px height for larger screens

### Performance Requirements
- **File Size**: Maximum 5KB per SVG
- **Load Time**: <100ms on 3G networks
- **Browser Support**: All modern browsers (Chrome, Safari, Firefox, Edge)
- **Rendering**: Smooth scaling without pixelation

## Implementation Guidelines

### CSS Integration
```css
.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-size: contain;
  background-repeat: no-repeat;
  background-position: center;
  opacity: 0.6;
  pointer-events: none;
  z-index: 10;
}

.avatar-overlay.front {
  background-image: url('./assets/avatars/front-avatar.svg');
}

.avatar-overlay.side {
  background-image: url('./assets/avatars/side-avatar.svg');
}

.avatar-overlay.back {
  background-image: url('./assets/avatars/back-avatar.svg');
}

.avatar-overlay.arm-relaxed {
  background-image: url('./assets/avatars/arm-relaxed-avatar.svg');
}
```

### JavaScript Control
```javascript
function updateAvatarOverlay(poseType) {
  const overlay = document.getElementById('avatarOverlay');
  overlay.className = `avatar-overlay ${poseType}`;
}
```

### File Organization
```
assets/
├── avatars/
│   ├── front-avatar.svg
│   ├── side-avatar.svg
│   ├── back-avatar.svg
│   └── arm-relaxed-avatar.svg
└── avatar-styles.css
```

## Design Considerations

### Cultural Sensitivity
- Gender-neutral silhouettes appropriate for all users
- Conservative design suitable for Nigerian cultural context
- No detailed anatomical features - simple, clean outlines
- Respectful representation of human form

### Accessibility Features
- High contrast for users with visual impairments
- Clear landmark definition for users with cognitive differences
- Simple, uncluttered design to reduce confusion
- Alternative text support for screen readers

### Mobile-First Optimization
- Clear visibility on small screens (320px width minimum)
- Touch-friendly spacing around interactive elements
- Optimized for portrait orientation (primary use case)
- Fast loading on slower networks (2G/3G)

## Testing Requirements

### Visual Testing
- [ ] Visibility test across 10+ device types
- [ ] Contrast ratio verification (WCAG 2.1 AA)
- [ ] Overlay alignment with camera preview
- [ ] Animation smoothness during pose transitions

### Performance Testing
- [ ] Load time measurement on 2G/3G networks
- [ ] Memory usage impact on older devices
- [ ] Battery consumption during extended use
- [ ] File size optimization verification

### Usability Testing
- [ ] Pose alignment accuracy with Nigerian users
- [ ] Comprehension testing across age groups (18-65)
- [ ] Cultural appropriateness validation
- [ ] Instructions clarity assessment

## Quality Assurance

### Acceptance Criteria
- [ ] All 4 avatars clearly visible on smallest supported screen (320px)
- [ ] Smooth transitions between pose changes
- [ ] No performance degradation on target devices
- [ ] Perfect alignment with camera preview area
- [ ] Cultural sensitivity review completed
- [ ] Accessibility compliance verified (WCAG 2.1 AA)

### Review Process
1. **Design Review**: Visual design team approval
2. **Technical Review**: Frontend development team validation  
3. **Cultural Review**: Nigerian market team assessment
4. **Accessibility Review**: Compliance team verification
5. **Performance Review**: Technical performance validation

## Maintenance & Updates

### Version Control
- All SVG files stored in git with proper branching
- Design changes require pull request approval
- Version numbering for asset updates (v2.0.1, v2.0.2, etc.)

### Update Process
1. Design modification in vector graphics software
2. SVG optimization and compression
3. Cross-browser compatibility testing
4. Performance impact assessment
5. Staged deployment with rollback capability

---

**Document Status**: ✅ Complete  
**Design Team**: Ready for asset creation  
**Development Team**: Ready for implementation  
**Next Step**: Begin SVG asset creation based on these specifications