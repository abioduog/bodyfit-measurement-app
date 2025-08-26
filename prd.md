Here’s a complete, build-ready PRD for your **photo-based body-measurement app**. It’s structured for Claude Code (and your team) to implement without guesswork.

# 1) Executive Summary (Why it matters)

Remote clients need accurate measurements without tape or in-person visits. We’ll ship a web/mobile app that guides clients to take **Front/Side/Back** photos **with a printed calibration sheet**, then converts pixels → centimeters, extracts landmark-based lengths and silhouette-based circumferences, and exports results into your exact Excel schema for tailoring.

# 2) Goals & Non-Goals

**Goals**

* Accurate (±2–4 cm for most lines; tighter with 3–5 tape confirmations) photo-based measurements.
* Frictionless client capture via link/QR/WhatsApp handoff.
* Tailor dashboard to review photos, confidence flags, and export CSV/Excel/Google Sheets in your column order.
* Compliant data handling (consent, retention, deletion).

**Non-Goals (MVP)**

* 3D mesh/parametric body models (e.g., SMPL) and virtual try-on.
* Native apps (web-first; RN later).
* Enterprise SSO/integrations beyond Google Sheets export.

# 3) Personas & Key Use Cases

**Tailor (Admin)**

* Creates a capture link for a client; monitors completion.
* Reviews photos/measurements; fixes flagged fields; exports to Excel/Sheets.

**Client**

* Opens link; prints calibration sheet; follows guided camera flow.
* Takes Front/Side/Back (plus Arm-Relaxed) photos; submits height (cm).
* Optionally adds tape photo proofs for bust/waist/full hip (improves accuracy).

**Use Cases**

1. Self-serve capture from WhatsApp link → upload → instant measurements → tailor export.
2. Live video call support: client uploads during/after the call and tailor reviews flags.

# 4) Success Metrics (MVP)

* ≥80% of sessions produce a complete measurement set on first attempt.
* Median absolute error vs. tape (pilot set):

  * Bust/Waist/Hip ≤ 2.5 cm;
  * Sleeve/Inseam ≤ 2.5 cm;
  * Others ≤ 3.5 cm.
* Client capture time ≤ 5 minutes (after printing sheet).
* <10% sessions require retake due to calibration/tilt/clothing issues.

# 5) User Flows

**Client Capture Flow**

1. Open link → consent → instructions → confirm **Units=cm** & **Height**.
2. Show “Print Calibration Sheet” step (with on-screen PDF download).
3. Camera checks: lighting, full body, calibration sheet visible, camera at waist height, distance OK.
4. Capture **Front → Side → Back → Arm-Relaxed** (each validated live).
5. Optional tape photos: **Bust / Waist / Full Hip**.
6. Submit → success screen; notify tailor.

**Tailor Dashboard Flow**

1. Login → Sessions list (status: pending, processing, complete, needs review).
2. Open session → photo viewer + overlay, measurements table, confidence indicators, flags.
3. Edit/approve → Export (CSV/XLSX/Google Sheets) → Archive or Keep Active.

# 6) Functional Requirements

## 6.1 Capture

* Enforce presence of **calibration sheet** in frame (template includes 10 cm & 20 cm squares and a 25 cm ruler).
* Auto-checks: face/body centered, full body visible, sheet fully visible, camera level (within ±2° roll, ±3° pitch).
* Accept **Front/Side/Back/Arm-Relaxed**; allow retakes; show “Good/OK/Retake” status.

## 6.2 Measurement Extraction

* **Inputs**: images + height(cm) + units(cm).

* **Pipeline** (per image):

  1. **Calibration**: detect 10 cm square (or ruler ticks), compute pixel-to-cm; rectify perspective via homography; store confidence.
  2. **Pose landmarks**: MediaPipe Pose Landmarker or MoveNet (Apache-2.0).
  3. **Segmentation**: MediaPipe Selfie/Image Segmenter → person mask.
  4. **Linear lengths**: shoulder width, sleeve, front/back waist lengths, shoulder→knee, shoulder→floor, inseam/outseam.
  5. **Circumferences**:

     * Sample silhouette cross-sections at anatomical bands (bust, underbust, waist, high & full hip, bicep, thigh, knee, calf, ankle, wrist).
     * Convert 2D widths to circumferences using an **ellipse model** with coefficients tuned from pilot set.
  6. **Aggregation**: combine Front/Side/Back estimates; outlier rejection; compute final value + confidence.
  7. **Sanity rules**: bust > underbust; hip ≥ waist; usual ranges for sleeve/inseam etc.; flag violations.

* **Optional Tape Overrides**: If client submitted tape photos with readings, prefer those values and mark as **verified**.

## 6.3 Dashboard

* Session viewer: thumbnails + full-screen with overlay (landmarks, cross-sections, calibration detection box).
* Measurement table with **confidence bars**, **flags**, and **verified** badges.
* Export buttons: **CSV**, **XLSX** (Excel schema below), **Google Sheets** (service key).
* Notes field (fit preference, posture, garment details).

## 6.4 WhatsApp Handoff

* Generate short link (e.g., /s/{sessionId}).
* Pre-filled WhatsApp message template with steps + link.

## 6.5 Admin

* Multi-tenant ready (later); MVP single-tenant (your shop).
* Users: Owner, Staff (limited delete), Viewer (read-only).
* Retention policy configurable (e.g., auto-delete images after 90 days).

# 7) Non-Functional Requirements

* **Accuracy**: targets in §4; store per-metric confidence \[0–1] and calibration quality score.
* **Performance**: client upload < 15 s on 4G; server inference < 10 s per image on CPU; total session processing < 45 s.
* **Security/Privacy**: HTTPS; JWT auth; object storage with signed URLs; PII encrypted at rest; explicit consent; GDPR-style delete/export.
* **Cost**: run on 1–2 DO Droplets (app+API; optional 2nd for DB). Use CPU-friendly models.
* **Reliability**: 99.5% uptime; retries on upload; background job queue with idempotency.

# 8) Data Model (DB)

**Tables**

* `clients`: id, name, phone, email, location, created\_at.
* `sessions`: id, client\_id, garment\_type, units, height\_cm, notes, status, created\_at.
* `images`: id, session\_id, view(enum: front/side/back/arm), url, calibration\_score, pose\_score, segmentation\_score, tilt, created\_at.
* `measurements`: id, session\_id, key, value\_cm, confidence, source(enum: ai|tape), verified(bool).
* `exports`: id, session\_id, format, url, created\_at.
* `users`: id, role, email, hashed\_password, created\_at.
* `audit_logs`: id, actor\_id, action, entity, entity\_id, payload, created\_at.

# 9) Measurement Schema (Excel mapping)

All units in **cm**. Columns exactly in this order:

1. Date (dd-mm-yyyy)
2. Client Name
3. Phone / WhatsApp
4. Email
5. Country/City
6. Garment Type (e.g., dress, shirt, suit)
7. Units (cm/in) → **cm**
8. Height
9. Weight (optional)
10. Neck
11. Shoulder Width (tip-to-tip)
12. Bust/Chest
13. Underbust
14. Waist (natural)
15. High Hip (7–10cm below waist)
16. Full Hip (widest)
17. Rise (front waist to back waist through crotch)
18. Thigh (widest)
19. Knee
20. Calf
21. Ankle
22. Inseam (crotch to ankle)
23. Outseam (waist to ankle)
24. Bicep (widest upper arm)
25. Elbow
26. Wrist
27. Sleeve Length (shoulder to wrist)
28. Front Waist Length (shoulder at neck to waist)
29. Back Waist Length (nape to waist)
30. Back Width (across shoulder blades)
31. Shoulder to Bust Point (women)
32. Bust Point to Bust Point (women)
33. Shoulder to Knee (dresses)
34. Shoulder to Floor (dresses)
35. Notes (fit preference, posture, etc.)

**System extras (not in Excel but stored)**: confidence map, flags, verification badges.

# 10) API Specification (FastAPI)

Base URL: `/api/v1`

**Auth**

* `POST /auth/login` → {token}
* `POST /auth/refresh` → {token}

**Sessions**

* `POST /sessions` → {sessionId, link} (body: client info, garment\_type, units="cm")
* `GET /sessions?status=` → list
* `GET /sessions/{id}` → session + images + measurements
* `PATCH /sessions/{id}` → update notes/status

**Uploads**

* `POST /sessions/{id}/upload` (multipart: image + view) → {imageId, validation:{sheet,tilt,coverage}}
* `POST /sessions/{id}/upload-tape` (multipart: image + type=bust|waist|hip + optional value) → overrides

**Processing**

* `POST /sessions/{id}/process` → kicks job; returns {jobId}
* `GET /jobs/{jobId}` → status/result

**Measurements**

* `GET /sessions/{id}/measurements`
* `PATCH /sessions/{id}/measurements/{key}` (manual edit; track audit)

**Export**

* `POST /sessions/{id}/export?format=xlsx|csv|gsheet` → {url}
* `GET /exports/{id}` → metadata

**Admin**

* `GET /stats` → capture success, avg errors (where tape truth exists), processing time

**Error Codes**

* 400: CALIBRATION\_NOT\_FOUND, BODY\_NOT\_FULLY\_VISIBLE, CAMERA\_TILT\_EXCESSIVE
* 422: MISSING\_HEIGHT, INVALID\_IMAGE
* 500: PROCESSING\_FAILED

# 11) Tech Stack & Project Structure

**Frontend**: Next.js + TypeScript, React Hook Form, Tailwind, camera overlays (Web APIs).
**Backend**: FastAPI (Python), Celery/RQ for jobs, Uvicorn/Gunicorn.
**ML/Computer Vision**: MediaPipe Pose Landmarker / MoveNet; MediaPipe Selfie/Image Segmenter; OpenCV for sheet detection & homography.
**Storage**: Supabase/Postgres; DO Spaces/Cloudinary for images.
**Infra**: Docker; DO Droplet(s); Nginx; Let’s Encrypt; Sentry/Logfire.

**Repo layout**

```
/app
  /frontend  (Next.js)
  /backend   (FastAPI)
  /models    (inference, cv, calibration, solver)
  /infra     (Docker, Nginx, compose, deploy)
  /scripts   (db migrations, seed, pilot eval)
  /docs      (PRD, API, calibration.pdf, SOPs)
```

**ENV (examples)**

* `APP_URL, API_URL, JWT_SECRET, DATABASE_URL`
* `STORAGE_BUCKET, STORAGE_KEY, STORAGE_SECRET`
* `GSHEETS_SERVICE_KEY` (optional)
* `MAX_TILT_DEG=3, MIN_SHEET_IOU=0.85`

# 12) Computer-Vision Details (Deterministic & Tweakable)

**Calibration Sheet Detection**

* Detect 10×10 cm (or 20×20 cm) square via contour + aspect + internal tick pattern.
* Compute homography → rectify to orthonormal plane; pixel-per-cm scale.
* Score = IoU with expected template + sharpness + perspective error.

**Pose & Segmentation**

* Landmarks: shoulders, elbows, wrists, hips, knees, ankles; neck/nape proxy.
* Segmentation mask smoothed with morphological ops.

**Linear Length Computation**

* Shoulder width: distance between left/right acromion landmarks in rectified space.
* Sleeve: shoulder→wrist along limb polyline (use projection from side/arm-relaxed frame).
* Inseam: crotch (estimated from hip & thigh landmarks + mask saddle) → ankle.

**Circumference Estimation**

* For each band (e.g., waist at string line):

  * Intersect mask with a horizontal plane; measure width in rectified cm.
  * From width **w**, estimate circumference **C ≈ π·w·k(θ)** with **k(θ)** ellipse correction factor learned from pilot data and pose yaw angle **θ**.
  * Aggregate across Front/Side; reject outliers; apply bias correction from pilot regressors.

**Confidence**

* Blend of calibration score, landmark certainty, mask continuity, cross-view agreement, and historical variance per metric.

# 13) QA & Acceptance Criteria

**Capture Validation**

* Blocks submission if: sheet not found, body cropped, or tilt > thresholds.

**Measurement Accuracy (pilot)**

* On 30–50 pilot subjects with tape truth:

  * Bust/Waist/Hip MAE ≤ 2.5 cm;
  * Sleeve/Inseam MAE ≤ 2.5 cm;
  * Others MAE ≤ 3.5 cm.
* If not met, document correction factors and re-evaluate.

**Excel Export**

* Column order matches §9 exactly; units cm; numbers to one decimal; date dd-mm-yyyy.

**Security**

* All image URLs signed, expire ≤ 24 h; delete function works and removes objects & rows.

**Performance**

* Full session (4 photos) processed ≤ 45 s on CPU-only droplet (spec TBA).

# 14) Edge Cases & Mitigations

* **Loose clothing** → block with “clothing too loose” and show guidance.
* **No calibration sheet** → block & prompt print/retake.
* **Strong tilt/perspective** → guide to re-align camera; auto-leveling hints.
* **Occlusions (hair, arms across torso)** → prompt to reposition; per-view retries.
* **Very dark/bright lighting** → exposure warning with tips.

# 15) Privacy, Consent, Retention

* Explicit consent screen (purpose, storage duration, who can access).
* Configurable retention (e.g., delete images after 90 days; keep numbers).
* Right to delete/export upon request.
* Regional data residency note for EU/UK clients (if needed).

# 16) Legal/Licensing

* Use **Apache-2.0** libs: MediaPipe, MoveNet, OpenCV.
* Avoid SMPL/OpenPose (commercially encumbered) for MVP.
* Store OSS attributions in `/docs/OSS_NOTICES.md`.

# 17) Rollout Plan & Milestones

**M1 — Capture & Validation (2 weeks)**

* Frontend capture with sheet detection and tilt checks; upload API; session lifecycle.

**M2 — Inference v1 (3 weeks)**

* Pose + segmentation + calibration + basic solver for linear & key circumferences (bust/waist/hip/bicep/thigh); confidence & flags.

**M3 — Dashboard & Export (2 weeks)**

* Session viewer, manual edits, Excel/CSV/Sheets export, audit log.

**M4 — Pilot & Tuning (2 weeks)**

* 30–50 subject pilot; fit ellipse factors; finalize accuracy report; UX polish.

**M5 — Production Hardening (1 week)**

* Security review, rate limits, backups, monitoring, docs.

# 18) Test Plan (examples)

* **Unit**: calibration homography; ellipse circumference; sanity rules.
* **Integration**: 4-photo session end-to-end; export file validation; manual edit audit trail.
* **Visual**: screenshot tests for overlays and warnings.
* **Load**: 100 concurrent sessions photo upload; 20 concurrent inferences.

# 19) Future Roadmap (post-MVP)

* Native mobile wrapper (React Native) with offline capture queue.
* Multi-tenant + billing.
* Pattern-specific ease presets and auto-cut suggestions.
* Client portal to view/approve measurements.
* Optional 3D avatar preview (requires separate licensing).

---

## Appendices

### A) Configurable Sanity Ranges (defaults)

* Sleeve: 45–75 cm; Inseam: 60–95 cm; Hip ≥ Waist; Bust > Underbust.
* Shoulder→Floor > Shoulder→Knee; Bicep 22–42 cm (adult), etc.

### B) WhatsApp Client Script (starter)

* Stepwise prompts for printing sheet, positioning camera, and taking each view; includes “retake if” bullets.

### C) Definition of Done (per milestone)

* M2 DoD example:

  * Given valid 4-photo session with sheet in view, API returns complete JSON with ≥90% metrics populated, calibration score ≥0.7, and confidences per metric.

---

If you want, I can immediately generate:

1. **API contract files** (OpenAPI/Swagger) matching §10,
2. A **Next.js capture page** skeleton with live overlay and validation gates,
3. The **solver module stubs** (Python) with clear TODOs for each measurement and unit tests.
