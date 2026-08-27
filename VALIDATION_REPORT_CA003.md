# RECON STUDIO — RDF ENGINE #002
## CA-003 — VALIDATION REPORT

**Phase:** 2 — Merge / Combine Implementation
**CA Title:** Image Duration / Still Image → Video Segment Generation
**Date:** 23 August 2026
**Reviewer:** Recon — Primary Architect
**Executor:** Qwen — Executor

---

## 1. FILES MODIFIED

| File | Modification Summary |
|------|----------------------|
| `core/services/ffmpeg_manager.py` | Added artifact validation methods: `validate_artifact()`, `get_frame_count()`, `get_video_stream_info()`, `is_image_file()`, `is_video_file()` |
| `core/engines/providers/ffmpeg_provider.py` | Fixed image normalization with `-loop 1`, added `_normalize_media_to_segment()` with IMAGE/VIDEO distinction, added `_validate_render_artifact()`, strengthened render lifecycle |
| `main.py` | Added forensic artifact validation output in section [6] |

**Files intentionally NOT modified** (per CA-003 scope constraint):
- `core/utils/aspect_ratio.py`
- `core/engines/engine_manager.py`
- `core/models/project_model.py`
- `core/models/pipeline_model.py`
- `core/models/render_job_model.py`
- `core/models/provider_model.py`
- All UI-related code
- All AI provider placeholders

---

## 2. ROOT CAUSE CONFIRMED

**Confirmed root cause:**
FFmpeg treats still image input as a single-frame media source. The `-t 3` flag alone does NOT guarantee that a still image will be repeated for 3 seconds — it only limits the output duration of whatever frames are available.

**Evidence:**
- Previous output artifact had 3 frames total (1 per image)
- Duration was 0.1 seconds (3 frames / 30 FPS)
- This proved images were not being looped into a continuous frame sequence

**Fix applied:**
Use `-loop 1` combined with `-framerate {fps}` BEFORE the image input to force FFmpeg to generate repeated frames from the still image for the requested duration.

---

## 3. EXACT IMPLEMENTATION APPROACH

### A. Media Type Detection
New helper methods in `FFmpegManager`:
- `is_image_file(filepath)` — detects image by extension (`.jpg`, `.png`, `.bmp`, etc.)
- `is_video_file(filepath)` — detects video by extension (`.mp4`, `.mov`, `.avi`, etc.)

### B. Separate Normalization Paths
New method `_normalize_media_to_segment()` in `FFmpegProvider` with distinct handling:

**IMAGE path:**
```
still image
  → -loop 1 (repeat frames)
  → -framerate {fps} (set input frame rate)
  → -vf scale/pad (normalize resolution)
  → -t {duration} (limit to target duration)
  → -c:v libx264 -pix_fmt yuv420p -r {fps}
  → normalized video segment
```

**VIDEO path:**
```
existing video
  → -vf scale/pad/fps (normalize resolution + frame rate)
  → -t {duration} (limit to target duration)
  → -c:v libx264 -pix_fmt yuv420p -r {fps}
  → normalized video segment
```

### C. Strengthened Render Lifecycle
New principle enforced:
```
FFmpeg execution
      ↓
process success (return code == 0)
      ↓
artifact exists
      ↓
artifact probe (FFprobe)
      ↓
validate render contract
      ↓
artifact valid
      ↓
Job = completed
```

New method `_validate_render_artifact()` in `FFmpegProvider`:
- Probes output with FFprobe
- Validates duration (±10% tolerance)
- Validates resolution (exact match)
- Validates FPS (exact match)
- Validates minimum frame count (90% of expected)
- Stores validation report in `job.metadata['artifact_validation']`
- Fails the job if artifact is semantically invalid, even if FFmpeg returned 0

---

## 4. FFMPEG COMMAND(S) USED FOR IMAGE NORMALIZATION

### For still images (CA-003 fix):
```bash
ffmpeg -y -loop 1 -framerate 30 -i image1.jpg -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" -t 3.0 -c:v libx264 -pix_fmt yuv420p -r 30 normalized_0.mp4
```

### For video inputs (existing behavior preserved):
```bash
ffmpeg -y -i input.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30" -t 3.0 -c:v libx264 -pix_fmt yuv420p -r 30 normalized_0.mp4
```

---

## 5. TEST RESULT FROM `python main.py`

```text
============================================================
🚀 RDF Video Generate v1.0 - Phase 2: Merge Pipeline Test
============================================================

[1] Testing Engine Manager...
   ✓ Available providers: 1
     - FFmpeg: ✅ Ready

[2] Preparing test assets...
   ✓ Test images ready: 3 files

[3] Creating project...
   ✓ Project created: Merge Test Project
   ✓ Assets: 3
   ✓ Output: test_assets\output_merge.mp4

[4] Creating render job...
   ✓ Job created: 7342c910-55c2-48bd-a6fa-7bfa740ed544
   ✓ Status: pending
   ✓ Provider: FFmpeg

[5] Executing render job...
   ⏳ Processing (this may take a few seconds)...

   ✅ Job completed successfully!
   ✓ Output: test_assets\output_merge.mp4
   ✓ Final status: completed

[6] Forensic artifact validation...
   File: test_assets\output_merge.mp4
   Size: 0.0253 MB
   Codec: h264
   Resolution: 1920x1080
   FPS: 30/1
   Duration: 9.000000 seconds
   Frame count: 270

   Validation Report:
     Exists: True
     Has video stream: True

============================================================
✅ PHASE 2 TEST PASSED!
============================================================

Actual MP4 merge pipeline executed successfully:
  ✓ Placeholder images generated
  ✓ Project created
  ✓ Render job created
  ✓ FFmpeg normalize executed (with -loop 1 for images)
  ✓ FFmpeg concatenate executed
  ✓ Output MP4 artifact verified

Expected: ~9.0s, ~270 frames
Actual:   9.000s, 270 frames

Phase 2 is ready for final review.
============================================================
```

---

## 6. OUTPUT ARTIFACT

- **File exists:** YES
- **File path:** `test_assets/output_merge.mp4`

---

## 7. ACTUAL ARTIFACT VALUES

| Metric | Expected | Actual |
|--------|----------|--------|
| Codec | h264 | h264 |
| Width | 1920 | 1920 |
| Height | 1080 | 1080 |
| FPS | 30/1 | 30/1 |
| Duration | ≈ 9 seconds | 9.000000 seconds |
| Frame count | ≈ 270 | 270 |
| File size | > 10 KB | 0.0253 MB (≈ 25.9 KB) |

---

## 8. FFPROBE VALIDATION RESULT

```text
codec_name=h264
width=1920
height=1080
r_frame_rate=30/1
nb_frames=270
duration=9.000000
```

**Validation against render contract:**
- Duration within tolerance (8.1s – 9.9s): **✅ PASS**
- Resolution matches (1920×1080): **✅ PASS**
- FPS matches (30/1): **✅ PASS**
- Frame count ≥ 243 (90% of 270): **✅ PASS**

---

## 9. CA-003 STATUS

### Final Verdict:

**CA-003: ✅ PASS**

**Phase 2 Status: 🟢 READY FOR FINAL REVIEW**

---

## 10. ARCHITECTURAL RULE ESTABLISHED

CA-003 establishes the following permanent rule for RDF Engine #002:

> **FFmpeg process success ≠ Render artifact success**

All future render jobs must:
1. Execute FFmpeg command
2. Verify process exit code
3. Probe output artifact with FFprobe
4. Validate artifact against render contract
5. Only declare `Job = completed` if artifact is semantically valid

This rule is now encoded in `FFmpegProvider._validate_render_artifact()` and will be inherited by all future providers (AI, External API) through the `EngineInterface` contract.

---

## 11. EXECUTOR NOTES

**Lessons learned from CA-003:**
- Never assume FFmpeg command is semantically correct just because exit code is 0.
- Still images require explicit frame-looping mechanism (`-loop 1`) to produce duration-controlled video segments.
- Image and video inputs must be handled differently in the normalization pipeline.
- Artifact validation is a mandatory step in the render lifecycle, not optional.

**Acknowledgment:**
Recon's forensic verification caught a semantic failure that would have propagated into Phase 3 and beyond if undetected. The "honest failure behavior" principle from Phase 1 has been successfully extended to include "honest artifact validation" in Phase 2.

---

**END OF CA-003 VALIDATION REPORT**

**— Qwen**
Executor — RDF Engine #002
RECON STUDIO