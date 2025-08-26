"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";

/**
 * Remote Body Measurement – Capture Page Skeleton (Next.js App Router)
 * ---------------------------------------------------------------
 * Features
 * - Guided step flow: Intro → Calibration → Front → Side → Back → Arm-Relaxed → Review
 * - Live camera preview with overlay (safe-area box, level indicator, instructions)
 * - Validation gates (camera access, height provided, levelness, subject in frame, calibration visible [stub])
 * - Capture to PNG Blobs, preview, and prepare upload payload
 * - Pure Tailwind CSS (no external UI deps). Production-ready structure, lightweight.
 *
 * How to use
 * - Save as /app/capture/[sessionId]/page.tsx (or anywhere under /app)
 * - Ensure Tailwind is configured in your Next.js project
 * - Replace `uploadPayload` stub with your API endpoint (see PRD §10)
 * - Replace `detectCalibrationSheet` with real CV (OpenCV.js/MediaPipe) when ready
 */

// ---- Types & Constants -----------------------------------------------------

type ViewKey = "front" | "side" | "back" | "arm";

type StepKey =
  | "intro"
  | "calibration"
  | ViewKey
  | "review";

const REQUIRED_VIEWS: ViewKey[] = ["front", "side", "back", "arm"];

const SAFE_ROLL_DEG = 3; // acceptable camera roll
const SAFE_PITCH_DEG = 3; // acceptable camera pitch

// ---- Helper: format --------------------------------------------------------

function clsx(...parts: (string | false | undefined)[]) {
  return parts.filter(Boolean).join(" ");
}

// Convert dataURL to Blob
async function dataURLToBlob(dataUrl: string): Promise<Blob> {
  const res = await fetch(dataUrl);
  return await res.blob();
}

// ---- Main Page -------------------------------------------------------------

export default function CapturePage() {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null); // overlay
  const grabRef = useRef<HTMLCanvasElement | null>(null); // offscreen for capture

  const [streamReady, setStreamReady] = useState(false);
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [step, setStep] = useState<StepKey>("intro");
  const [heightCm, setHeightCm] = useState<string>("");
  const [units] = useState("cm");

  const [roll, setRoll] = useState<number | null>(null);
  const [pitch, setPitch] = useState<number | null>(null);
  const [levelOK, setLevelOK] = useState(false);

  const [brightnessOK, setBrightnessOK] = useState(false); // crude "subject in frame" gate
  const [calibrationOK, setCalibrationOK] = useState<boolean | null>(null); // stubbed

  const [busy, setBusy] = useState(false);

  const [captures, setCaptures] = useState<Partial<Record<ViewKey, Blob>>>({});

  // ---- Camera init ---------------------------------------------------------
  useEffect(() => {
    let stopped = false;
    async function init() {
      try {
        const media = await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: "user", // consider "environment" for back camera on phones
            width: { ideal: 1280 },
            height: { ideal: 720 },
          },
          audio: false,
        });
        if (stopped) return;
        const v = videoRef.current;
        if (v) {
          v.srcObject = media;
          await v.play();
          setStreamReady(true);
        }
      } catch (err: any) {
        setCameraError(
          err?.message || "Unable to access camera. Please allow permission and retry."
        );
      }
    }
    init();
    return () => {
      stopped = true;
      const v = videoRef.current;
      const src = v?.srcObject as MediaStream | null;
      src?.getTracks().forEach((t) => t.stop());
    };
  }, []);

  // ---- Device orientation (roll/pitch) -----------------------------------
  useEffect(() => {
    // Best-effort; not all browsers expose this (desktop often doesn't)
    function onOrient(e: DeviceOrientationEvent) {
      const r = e.gamma; // roll approx
      const p = e.beta; // pitch approx
      if (typeof r === "number") setRoll(r);
      if (typeof p === "number") setPitch(p);
    }
    window.addEventListener("deviceorientation", onOrient);
    return () => window.removeEventListener("deviceorientation", onOrient);
  }, []);

  useEffect(() => {
    // Consider unknown as pass (user may be on desktop). Feel free to change policy.
    const rollPass = roll === null ? true : Math.abs(roll) <= SAFE_ROLL_DEG;
    const pitchPass = pitch === null ? true : Math.abs(pitch) <= SAFE_PITCH_DEG;
    setLevelOK(rollPass && pitchPass);
  }, [roll, pitch]);

  // ---- Overlay drawing loop ----------------------------------------------
  useEffect(() => {
    let raf = 0;
    const draw = () => {
      const v = videoRef.current;
      const c = canvasRef.current;
      if (!v || !c) {
        raf = requestAnimationFrame(draw);
        return;
      }
      const cw = (c.width = v.videoWidth || 1280);
      const ch = (c.height = v.videoHeight || 720);
      const ctx = c.getContext("2d");
      if (!ctx) return;

      // Clear
      ctx.clearRect(0, 0, cw, ch);

      // Safe area (center rectangle)
      const marginX = cw * 0.18;
      const marginY = ch * 0.1;
      const boxW = cw - marginX * 2;
      const boxH = ch - marginY * 2;

      // Dim outside
      ctx.fillStyle = "rgba(0,0,0,0.25)";
      ctx.fillRect(0, 0, cw, marginY);
      ctx.fillRect(0, ch - marginY, cw, marginY);
      ctx.fillRect(0, marginY, marginX, boxH);
      ctx.fillRect(cw - marginX, marginY, marginX, boxH);

      // Box border
      ctx.strokeStyle = "white";
      ctx.lineWidth = 3;
      ctx.setLineDash([10, 8]);
      ctx.strokeRect(marginX, marginY, boxW, boxH);
      ctx.setLineDash([]);

      // Horizon / level indicator (bottom-left)
      const barX = marginX;
      const barY = ch - marginY + 10;
      const barW = 240;
      const barH = 10;
      ctx.fillStyle = "rgba(255,255,255,0.7)";
      ctx.fillRect(barX, barY, barW, barH);
      const rollVal = Math.max(-SAFE_ROLL_DEG, Math.min(SAFE_ROLL_DEG, roll ?? 0));
      const pct = (rollVal + SAFE_ROLL_DEG) / (SAFE_ROLL_DEG * 2);
      ctx.fillStyle = levelOK ? "#22c55e" : "#ef4444"; // green or red
      ctx.fillRect(barX, barY, barW * pct, barH);
      ctx.fillStyle = "white";
      ctx.font = "12px sans-serif";
      ctx.fillText(
        `Level: ${roll === null ? "n/a" : roll.toFixed(1)}°, ${
          pitch === null ? "n/a" : pitch.toFixed(1)
        }°`,
        barX,
        barY - 6
      );

      // Title hints
      ctx.font = "18px ui-sans-serif, system-ui, -apple-system";
      ctx.fillStyle = "white";
      const title = step === "calibration"
        ? "Include the printed calibration sheet fully in view"
        : step === "front"
        ? "FRONT – Feet apart, arms relaxed"
        : step === "side"
        ? "SIDE – Turn 90°, arms relaxed"
        : step === "back"
        ? "BACK – Arms relaxed"
        : step === "arm"
        ? "ARM RELAXED – Shoulder to wrist visible"
        : "";
      if (title) {
        ctx.fillText(title, marginX + 10, marginY - 12);
      }

      // Crude brightness check inside safe box to avoid black frames
      try {
        const tmp = grabRef.current || document.createElement("canvas");
        tmp.width = Math.max(1, Math.floor(boxW / 8));
        tmp.height = Math.max(1, Math.floor(boxH / 8));
        const tctx = tmp.getContext("2d");
        if (tctx) {
          tctx.drawImage(
            v,
            marginX,
            marginY,
            boxW,
            boxH,
            0,
            0,
            tmp.width,
            tmp.height
          );
          const id = tctx.getImageData(0, 0, tmp.width, tmp.height);
          const data = id.data;
          let sum = 0;
          for (let i = 0; i < data.length; i += 4) {
            // luminance
            sum += 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
          }
          const avg = sum / (data.length / 4);
          setBrightnessOK(avg > 30); // threshold; tweak as needed
        }
      } catch {}

      // Calibration badge (stubbed status visual)
      const cali = calibrationOK === null ? "–" : calibrationOK ? "OK" : "NO";
      const caliColor = calibrationOK ? "#22c55e" : calibrationOK === null ? "#f59e0b" : "#ef4444";
      ctx.fillStyle = caliColor;
      ctx.fillRect(cw - marginX - 120, marginY - 26, 110, 20);
      ctx.fillStyle = "#0b0f14";
      ctx.font = "12px sans-serif";
      ctx.fillText(`Calibration: ${cali}`, cw - marginX - 112, marginY - 11);

      raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(raf);
  }, [levelOK, roll, pitch, step, calibrationOK]);

  // ---- Calibration detection (stub) ---------------------------------------
  const detectCalibrationSheet = useCallback(async () => {
    // TODO: Replace with OpenCV.js/MediaPipe-based square detection + homography
    // For now, ask user to confirm visually via checkbox gate OR return a heuristic true
    // Here we return null first, then allow manual confirmation in UI.
    setCalibrationOK(null);
  }, []);

  // ---- Capture logic -------------------------------------------------------
  const canCapture = useMemo(() => {
    return streamReady && levelOK && brightnessOK && (step === "calibration" ? calibrationOK === true : true);
  }, [streamReady, levelOK, brightnessOK, calibrationOK, step]);

  const handleCapture = useCallback(async () => {
    const v = videoRef.current;
    if (!v) return;
    const canvas = grabRef.current || document.createElement("canvas");
    canvas.width = v.videoWidth;
    canvas.height = v.videoHeight;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.drawImage(v, 0, 0, canvas.width, canvas.height);
    const dataUrl = canvas.toDataURL("image/png", 0.92);
    const blob = await dataURLToBlob(dataUrl);

    if (step === "front" || step === "side" || step === "back" || step === "arm") {
      setCaptures((prev) => ({ ...prev, [step]: blob }));
      // advance to next capture step
      const idx = REQUIRED_VIEWS.indexOf(step as ViewKey);
      const next = REQUIRED_VIEWS[idx + 1];
      setStep(next ? next : "review");
    }
  }, [step]);

  // ---- Upload stub ---------------------------------------------------------
  const uploadPayload = useCallback(async () => {
    // Replace with real API integration (see PRD §10)
    setBusy(true);
    try {
      // Example form payload
      const fd = new FormData();
      fd.append("units", units);
      fd.append("height", heightCm);
      REQUIRED_VIEWS.forEach((k) => {
        const b = captures[k];
        if (b) fd.append(k, b, `${k}.png`);
      });

      // await fetch("/api/v1/sessions/{id}/upload", { method: "POST", body: fd });
      await new Promise((r) => setTimeout(r, 900));
      alert("Payload prepared (stub). Wire this to your FastAPI endpoint.");
    } catch (e: any) {
      alert(e?.message || "Upload failed");
    } finally {
      setBusy(false);
    }
  }, [captures, heightCm, units]);

  // ---- UI helpers ----------------------------------------------------------
  const missingViews = useMemo(() => {
    return REQUIRED_VIEWS.filter((k) => !captures[k]);
  }, [captures]);

  const stepIndex = useMemo(() => {
    const order: StepKey[] = ["intro", "calibration", ...REQUIRED_VIEWS, "review"];
    return order.indexOf(step);
  }, [step]);

  // ---- Effects -------------------------------------------------------------
  useEffect(() => {
    if (step === "calibration") detectCalibrationSheet();
  }, [step, detectCalibrationSheet]);

  // ---- Render --------------------------------------------------------------
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-20 border-b border-slate-800 bg-slate-950/80 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <div className="text-lg font-semibold tracking-tight">Remote Measurements – Capture</div>
          <div className="text-xs text-slate-400">Step {stepIndex + 1} / 7</div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6">
        {/* Progress */}
        <div className="mb-6 h-2 w-full overflow-hidden rounded-full bg-slate-800">
          <div
            className="h-full bg-emerald-500 transition-all"
            style={{ width: `${((stepIndex + 1) / 7) * 100}%` }}
          />
        </div>

        {/* Controls row */}
        <div className="mb-4 grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-800 p-4">
            <div className="mb-2 text-sm font-medium text-slate-200">Capture Checklist</div>
            <ul className="space-y-2 text-sm text-slate-300">
              <li>• Print and place the <span className="font-semibold">calibration sheet</span> on the wall.</li>
              <li>• Camera at <span className="font-semibold">waist height</span>, lens level.</li>
              <li>• Good lighting; tight clothing; arms relaxed.</li>
            </ul>
            <div className="mt-4 grid grid-cols-2 gap-2 text-xs">
              <Gate badge label="Camera" ok={streamReady} warn={!streamReady && !cameraError} err={!!cameraError} />
              <Gate badge label="Level" ok={levelOK} />
              <Gate badge label="Subject Visible" ok={brightnessOK} />
              <Gate badge label="Calibration" ok={calibrationOK === true} warn={calibrationOK === null} />
            </div>
            <div className="mt-4 text-xs text-amber-400">
              {cameraError && <div>Camera error: {cameraError}</div>}
              {!cameraError && !streamReady && <div>Requesting camera access…</div>}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 p-4">
            <div className="mb-2 text-sm font-medium">Client Inputs</div>
            <div className="flex items-center gap-2">
              <label className="text-sm text-slate-300" htmlFor="height">Height (cm)</label>
              <input
                id="height"
                inputMode="decimal"
                placeholder="e.g., 165"
                className="w-32 rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 text-sm outline-none ring-emerald-500 focus:ring"
                value={heightCm}
                onChange={(e) => setHeightCm(e.target.value.replace(/[^0-9.]/g, ""))}
              />
              <span className="text-xs text-slate-500">Units: {units}</span>
            </div>
            <div className="mt-3 text-xs text-slate-400">
              Tip: Measure height against a wall for best accuracy.
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 p-4">
            <div className="mb-2 text-sm font-medium">Capture Status</div>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {REQUIRED_VIEWS.map((k) => (
                <div key={k} className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900 px-3 py-2">
                  <span className="capitalize">{labelForView(k)}</span>
                  {captures[k] ? (
                    <span className="rounded-full bg-emerald-500/20 px-2 py-0.5 text-xs text-emerald-300">done</span>
                  ) : (
                    <span className="rounded-full bg-slate-700/50 px-2 py-0.5 text-xs text-slate-300">pending</span>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Video + Overlay */}
        <div className="relative aspect-video w-full overflow-hidden rounded-2xl border border-slate-800 bg-black">
          <video ref={videoRef} className="h-full w-full object-contain" playsInline muted />
          <canvas ref={canvasRef} className="pointer-events-none absolute inset-0" />
        </div>

        {/* Action Bar */}
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <StepPill step={step} />

          {step === "intro" && (
            <div className="ml-auto flex gap-2">
              <button
                onClick={() => setStep("calibration")}
                className="rounded-xl bg-emerald-600 px-4 py-2 text-sm font-medium hover:bg-emerald-500"
              >
                Start Calibration
              </button>
            </div>
          )}

          {step === "calibration" && (
            <div className="ml-auto flex items-center gap-3">
              <ManualCalibrationConfirm setOK={() => setCalibrationOK(true)} />
              <button
                onClick={() => setStep("front")}
                disabled={!streamReady || !levelOK || !brightnessOK || !heightCm || calibrationOK !== true}
                className={clsx(
                  "rounded-xl px-4 py-2 text-sm font-medium",
                  (!streamReady || !levelOK || !brightnessOK || !heightCm || calibrationOK !== true)
                    ? "cursor-not-allowed bg-slate-700 text-slate-400"
                    : "bg-emerald-600 hover:bg-emerald-500"
                )}
              >
                Continue → Front
              </button>
            </div>
          )}

          {(step === "front" || step === "side" || step === "back" || step === "arm") && (
            <div className="ml-auto flex items-center gap-2">
              <button
                onClick={handleCapture}
                disabled={!canCapture || !heightCm}
                className={clsx(
                  "rounded-xl px-4 py-2 text-sm font-medium",
                  (!canCapture || !heightCm)
                    ? "cursor-not-allowed bg-slate-700 text-slate-400"
                    : "bg-emerald-600 hover:bg-emerald-500"
                )}
              >
                Capture {labelForView(step as ViewKey)}
              </button>
            </div>
          )}

          {step === "review" && (
            <div className="ml-auto flex items-center gap-2">
              <button
                onClick={() => setStep(missingViews[0] as StepKey || "review")}
                className="rounded-xl bg-slate-800 px-4 py-2 text-sm hover:bg-slate-700"
              >
                {missingViews.length ? `Retake ${labelForView(missingViews[0] as ViewKey)}` : "Retake any"}
              </button>
              <button
                onClick={uploadPayload}
                disabled={busy || missingViews.length > 0}
                className={clsx(
                  "rounded-xl px-4 py-2 text-sm font-medium",
                  busy || missingViews.length > 0
                    ? "cursor-not-allowed bg-slate-700 text-slate-400"
                    : "bg-emerald-600 hover:bg-emerald-500"
                )}
              >
                {busy ? "Preparing…" : "Finish & Upload"}
              </button>
            </div>
          )}
        </div>

        {/* Thumbnails */}
        <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
          {REQUIRED_VIEWS.map((k) => (
            <Thumb key={k} blob={captures[k]} label={labelForView(k)} />
          ))}
        </div>

        {/* Hidden offscreen canvas for capture */}
        <canvas ref={grabRef} className="hidden" />
      </main>

      <footer className="mx-auto max-w-6xl px-4 pb-8 pt-6 text-center text-xs text-slate-500">
        Ensure the printed calibration sheet is fully visible in each photo. Keep the camera level.
      </footer>
    </div>
  );
}

// ---- Small UI components ---------------------------------------------------

function StepPill({ step }: { step: StepKey }) {
  const label =
    step === "intro"
      ? "Intro"
      : step === "calibration"
      ? "Calibration"
      : step === "review"
      ? "Review"
      : `${labelForView(step as ViewKey)} Capture`;
  return (
    <div className="rounded-full border border-slate-800 bg-slate-900 px-3 py-1 text-xs text-slate-300">
      {label}
    </div>
  );
}

function Gate({ label, ok, warn, err, badge = false }: { label: string; ok?: boolean; warn?: boolean; err?: boolean; badge?: boolean }) {
  const color = ok ? "text-emerald-400" : err ? "text-rose-400" : warn ? "text-amber-400" : "text-slate-400";
  const dot = ok ? "bg-emerald-500" : err ? "bg-rose-500" : warn ? "bg-amber-500" : "bg-slate-500";
  const content = (
    <div className="flex items-center gap-2">
      <span className={clsx("h-2.5 w-2.5 rounded-full", dot)} />
      <span>{label}</span>
    </div>
  );
  if (badge) return <div className={clsx("rounded-full bg-slate-900 px-2 py-1", color)}>{content}</div>;
  return <div className={clsx("text-sm", color)}>{content}</div>;
}

function Thumb({ blob, label }: { blob?: Blob; label: string }) {
  const [url, setUrl] = useState<string | null>(null);
  useEffect(() => {
    if (!blob) return setUrl(null);
    const u = URL.createObjectURL(blob);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [blob]);
  return (
    <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
      <div className="flex items-center justify-between px-3 py-2 text-xs">
        <span className="text-slate-300">{label}</span>
        <span className={clsx("rounded-full px-2 py-0.5", blob ? "bg-emerald-500/20 text-emerald-300" : "bg-slate-700/50 text-slate-400")}>{
          blob ? "captured" : "empty"
        }</span>
      </div>
      <div className="aspect-video w-full bg-black">
        {url && <img src={url} alt={label} className="h-full w-full object-contain" />}
      </div>
    </div>
  );
}

function labelForView(view: ViewKey) {
  switch (view) {
    case "front":
      return "Front";
    case "side":
      return "Side";
    case "back":
      return "Back";
    case "arm":
      return "Arm-Relaxed";
    default:
      return view;
  }
}

function ManualCalibrationConfirm({ setOK }: { setOK: () => void }) {
  const [checked, setChecked] = useState(false);
  return (
    <label className="flex cursor-pointer items-center gap-2 text-sm text-slate-300">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => setChecked(e.target.checked)}
        className="h-4 w-4 rounded border-slate-600 bg-slate-900"
      />
      <span>I can see the full calibration sheet in the frame</span>
      <button
        onClick={() => checked && setOK()}
        disabled={!checked}
        className={clsx(
          "ml-2 rounded-lg px-3 py-1 text-xs",
          checked ? "bg-emerald-600 hover:bg-emerald-500" : "cursor-not-allowed bg-slate-700 text-slate-400"
        )}
      >
        Confirm
      </button>
    </label>
  );
}
