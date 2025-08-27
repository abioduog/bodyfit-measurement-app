# Product Requirements Document: On-Screen Avatar Alignment

**Version**: 2.0  
**Author**: BodyFit Product Team  
**Status**: In Development  
**Date**: August 27, 2025  
**Branch**: `feature/avatar-alignment-v2`  

---

## 1. Executive Summary

This document outlines a pivotal change to the BodyFit client workflow. We are replacing the current requirement for clients to print and use a physical calibration sheet with a new, fully digital process. Clients will now align themselves with on-screen avatar guides for each of the four required photos. This change is designed to dramatically reduce user friction, increase the session completion rate, and make the platform accessible to a wider audience, directly aligning with our go-to-market strategy of providing a seamless, professional measurement experience.

## 2. Reason for Change (The "Why")

Our current workflow, while accurate, contains a significant point of friction: the need for the client to print a physical PDF. This single step limits our addressable market to clients who have immediate access to a printer and can correctly scale the printout.

As a product conceptualized for the Nigerian market, we must prioritize mobile-first, low-friction experiences. By removing the printer dependency, we:

- **Increase Conversion Rate**: Drastically lower the barrier to entry, which should significantly increase the number of users who successfully complete the photo capture process.

- **Improve User Experience**: Create a faster, simpler, and entirely self-contained digital workflow.

- **Expand Market Access**: Make BodyFit usable for any client with a smartphone, regardless of their access to a printer.

This change pivots our calibration strategy from relying on a physical object to leveraging the user's self-reported height as the primary reference, using the on-screen avatars to ensure pose consistency.

## 3. The Client Workflow: Before & After

To make the change explicit, here is a comparison of the client's journey.

| Step | Current Process (v1.0) | Proposed New Process (v2.0) |
|------|------------------------|----------------------------|
| **1. Info** | Client enters name, phone, height, etc. | No change. |
| **2. Consent** | Client reads instructions and gives consent. | No change. |
| **3. Calibration** | Client must download, print, and place a physical calibration sheet on a wall. | **This step is removed entirely.** |
| **4. Photo Capture** | Client takes 4 photos (Front, Side, Back, Arm-relaxed), ensuring the calibration sheet is visible. | Client takes the same 4 photos, but now aligns their body with a unique on-screen avatar overlay for each pose. |
| **5. Tape Entry** | Client can optionally enter 3 key tape measurements. | No change. This remains a crucial step for accuracy refinement. |
| **6. Submission** | Client submits photos for processing. | No change. |

## 4. User Stories

### Current User Story (v1.0)
*"As a client, I have to find a printer and correctly print a calibration sheet, tape it to a wall, and then take four photos making sure the sheet is visible, so that the system can calculate my measurements."*

### New User Story (v2.0)
*"As a client, I want to open the camera and see an outline of a person on my screen, so that I can easily match my pose to the outline for each of the four photos without needing to print anything."*

## 5. Functional Requirements (For the Developer)

This section details the specific technical changes required to implement the new workflow.

### 5.1 Frontend (index.html, app.js)

The primary changes will occur on the client-facing pages.

#### Remove Calibration Page:
- The entire `calibrationPage` div and its associated content should be removed from `index.html`.
- All JavaScript logic and event listeners (`downloadCalibration`, `backToConsent`, etc.) related to this page must be removed from `app.js`.

#### Update Photo Capture Page (photoCaptorePage):

**Implement Avatar Overlays:**
- A new container element (e.g., `<div id="avatarOverlay"></div>`) should be added inside the `camera-container`.
- This overlay will sit on top of the camera preview. It must be semi-transparent (e.g., `opacity: 0.6;`) to allow the user to see themselves.
- We need four distinct avatar images (or SVGs), one for each pose: `front-avatar.svg`, `side-avatar.svg`, `back-avatar.svg`, `arm-relaxed-avatar.svg`.
- The `updatePhotoCaptureUI()` function in `app.js` must be modified. When the `currentPhotoIndex` changes, it should now also update the `background-image` of the `#avatarOverlay` to show the correct avatar for the current pose.

**Update Instructions:**
- All text content related to the calibration sheet must be removed from the `consentPage` and `photoCaptorePage`.
- The `photoInstructionContent` on the capture page must be updated for each pose to instruct the user to "Align your body with the on-screen guide."

### 5.2 Backend (measurement_processor.py, main.py)

The backend logic for calibration needs to be fundamentally changed.

#### Deprecate Sheet Detection:
- The logic for detecting a calibration sheet in an image is no longer needed. Any functions related to finding squares, rulers, or QR codes in the images can be removed from `measurement_processor.py`.

#### Implement Height-Based Scaling:
- The new primary method for converting pixels to centimeters will be the client's self-reported height.
- The new process:
  1. In the front view photo, use MediaPipe landmarks to identify the top of the head and the bottom of the feet.
  2. Calculate the client's total height in pixels (`body_height_pixels`).
  3. Retrieve the client's height in centimeters (`client_height_cm`) from the session data.
  4. Establish a session-wide scale: `cm_per_pixel = client_height_cm / body_height_pixels`.
  5. This `cm_per_pixel` ratio will be used to convert all other pixel-based distance measurements (e.g., shoulder width in pixels) into centimeters.

#### API Payloads:
- No major changes are expected for the API contracts in `main.py`. The backend will simply process the images differently. The `validation_result` may no longer include a `calibration_found` field, or it could be repurposed to mean "pose alignment successful".

## 6. Non-Functional Requirements

- **Accuracy**: The target accuracy of ±2-4cm remains the same. The new height-based scaling method, combined with consistent posing enforced by the avatars, is expected to meet this target.

- **Usability**: The new workflow must be intuitive. The avatar overlays should be clear and easy for a first-time user to understand and align with.

- **Performance**: The removal of the calibration sheet detection step may slightly speed up backend processing time.

- **Nigerian Market Optimization**: Must work seamlessly on mobile networks (MTN, Airtel, Glo, 9mobile) with optimized data usage.

## 7. Out of Scope

- This change does not reduce the number of photos required. The 4-photo process is essential for our measurement algorithms.
- We are not creating a 3D avatar of the user. The on-screen avatars are static guides only.
- The Tailor Dashboard workflow is unaffected by this change.
- No changes to pricing tiers (FREE, ₦8 Standard, ₦25 Premium).

## 8. Success Metrics

We will measure the success of this feature by tracking:

### Primary Metric
- **Session Completion Rate**: Percentage increase of users who start a session and successfully submit all four photos.

### Secondary Metrics
- **Time to Complete**: Reduction in time taken from starting a session to submitting photos.
- **User Support Reduction**: Decrease in support requests related to calibration issues.
- **Mobile Conversion**: Improved completion rates specifically on mobile devices.
- **Network Performance**: Completion rates across different Nigerian networks.

### Qualitative Metrics
- User satisfaction scores
- Ease of use ratings
- Accuracy perception from users

## 9. Acceptance Criteria

The feature is considered "done" when:

- [ ] A user can complete the entire client workflow without any mention of a physical calibration sheet.
- [ ] An on-screen avatar guide is displayed for each of the four photo capture steps.
- [ ] The avatar guide correctly changes for each respective pose (Front, Side, Back, Arm-relaxed).
- [ ] The backend successfully processes the four images and generates measurements using the new height-based scaling logic.
- [ ] All old UI elements and text related to the calibration sheet are removed.
- [ ] Accuracy remains within ±2-4cm target range.
- [ ] Mobile performance is optimized for Nigerian networks.
- [ ] Session completion rate increases by at least 25%.

## 10. Implementation Timeline

### Phase 1: Design & Assets (Week 1)
- [ ] Create avatar SVG assets for all 4 poses
- [ ] Design mobile-responsive overlay system
- [ ] Finalize UI/UX specifications

### Phase 2: Frontend Development (Week 2)
- [ ] Remove calibration page components
- [ ] Implement avatar overlay system
- [ ] Update photo capture UI and instructions
- [ ] Mobile optimization testing

### Phase 3: Backend Development (Week 3)
- [ ] Implement height-based scaling algorithm
- [ ] Remove calibration sheet detection logic
- [ ] Update MediaPipe processing pipeline
- [ ] API endpoint modifications

### Phase 4: Testing & Validation (Week 4)
- [ ] Accuracy testing vs v1.0 baseline
- [ ] Cross-platform testing (iOS, Android, Desktop)
- [ ] Network performance testing (Nigerian carriers)
- [ ] User acceptance testing

### Phase 5: Documentation & Deployment (Week 5)
- [ ] Complete technical documentation
- [ ] Migration guide creation
- [ ] Staging deployment
- [ ] Production rollout plan

## 11. Risk Assessment

### High Risks
- **Accuracy Degradation**: Height-based scaling may be less accurate than calibration sheet
  - *Mitigation*: Extensive testing and tape measurement override system
- **User Confusion**: New avatar system may confuse existing users
  - *Mitigation*: Clear onboarding and progressive rollout

### Medium Risks
- **Device Compatibility**: Avatar overlays may not work on all devices
  - *Mitigation*: Progressive enhancement with fallbacks
- **Network Performance**: Larger avatar assets may impact load times
  - *Mitigation*: Optimized SVG assets and caching

### Low Risks
- **Backend Performance**: Processing changes may affect response times
  - *Mitigation*: Performance benchmarking and optimization

## 12. Rollback Plan

If avatar alignment underperforms:
1. **Immediate**: Feature flag to revert to calibration sheet
2. **Short-term**: Gradual rollback for affected user segments
3. **Long-term**: Hybrid approach with user choice between methods

## 13. A/B Testing Strategy

- **Control Group**: 30% continue with calibration sheet (v1.0)
- **Test Group**: 70% use avatar alignment (v2.0)
- **Duration**: 4 weeks
- **Success Criteria**: 15% improvement in completion rate

## 14. Technical Dependencies

- MediaPipe Pose Landmarker for height detection
- SVG/Canvas support for avatar overlays
- Camera API for real-time preview
- Mobile browser compatibility (iOS Safari, Chrome)

## 15. Compliance & Legal

- **NDPR**: No additional data collection required
- **Privacy**: Avatar templates are client-side only
- **Accessibility**: High contrast options for avatars
- **Nigerian Regulations**: Maintains CBN fintech compliance

---

**Document Status**: ✅ Complete  
**Next Review**: September 3, 2025  
**Stakeholder Approval**: Pending  
**Implementation**: Ready to begin