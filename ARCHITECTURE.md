# RDF Video Generate - Architecture Documentation

## Overview

RDF Video Generate adalah **Video Generation & Media Composition Engine** yang modular, extensible, dan provider-independent.

## Core Principles

1. **UI adalah wajah engine, bukan engine itu sendiri**
2. **Provider-independent**: Siap untuk FFmpeg, AI lokal, API eksternal
3. **Project-centric**: Bukan sekadar input→output, tapi sistem project management
4. **Build properly, even when starting small**

## Architecture Layers

RDF Video Engine
│
├── Engine Interface (Contract)
├── Engine Manager (Orchestrator)
├── Capability Registry
│
├── Provider Layer
│ ├── FFmpeg Provider (v1.0)
│ ├── Local AI Provider (v2.0+)
│ └── External/API Provider (future)
│
├── Pipeline Layer
│ ├── Text → Video
│ ├── Image → Video
│ ├── Video → Video
│ └── Media → Composite
│
├── Processing Layer
│ ├── Transition
│ ├── Audio
│ ├── Subtitle
│ ├── Effects
│ ├── Resize
│ └── Aspect Ratio
│
├── Asset Layer
├── Render Layer
└── Output Layer


## Data Models

### Project Model
- Metadata (name, created_at, modified_at, version)
- Canvas (width, height, fps, background_color)
- Assets (images, videos, audio, text)
- Timeline (clips, audio_tracks, subtitle_tracks, transitions)
- Render Settings (output_path, format, codec, quality)

### Pipeline Model
- Text-to-Video (text_content, animation, font, duration)
- Image-to-Video (ken_burns, zoom, pan, transition)
- Video-to-Video (merge, append, concat)
- Media-to-Composite (overlay, mix)

### Render Job Model
- Job ID, Project ID, Provider Name
- Status (pending, running, completed, failed, cancelled)
- Progress (0-100%)
- Output path, timestamps, error messages

## Development Phases

### Phase 1: Foundation (Current)
- ✅ Engine Interface
- ✅ Data Models (Project, Pipeline, Provider, RenderJob)
- ✅ Engine Manager
- ✅ FFmpeg Provider (placeholder)
- ✅ FFmpeg Manager (binary wrapper)

### Phase 2: Merge/Combine
- FFmpeg commands untuk append, merge
- Transitions (fade, dissolve, wipe)
- Background music
- Subtitle overlay

### Phase 3: Image-to-Video (Template)
- Ken Burns effect
- Slideshow
- Zoom, pan
- Cinematic effects

### Phase 4: Text-to-Video (Template)
- Text animations (typewriter, fade, bounce)
- Font styling
- Duration control

### Phase 5-6: AI Integration (Future)
- Local AI (Stable Video Diffusion)
- External API integration

### Phase 7: UI Development
- PySide6 interface
- Dark mode
- Preview, timeline, settings

## File Structure

rdf_video_generator/
├── main.py
├── requirements.txt
├── ARCHITECTURE.md
├── RESUME_BLOCK_PHASE1.md
│
├── core/
│ ├── contracts/
│ │ └── engine_interface.py
│ ├── models/
│ │ ├── project_model.py
│ │ ├── pipeline_model.py
│ │ ├── provider_model.py
│ │ └── render_job_model.py
│ ├── engines/
│ │ ├── engine_manager.py
│ │ └── providers/
│ │ └── ffmpeg_provider.py
│ └── services/
│ └── ffmpeg_manager.py
│
└── ffmpeg/
├── ffmpeg.exe
└── ffprobe.exe


## Design Decisions

### Why JSON for Project Files?
- Lightweight
- Human-readable
- Cross-platform
- Easy to parse and generate

### Why Provider-Independent?
- Flexibility: bisa ganti provider tanpa ubah UI
- Future-proof: siap untuk AI, API, dll
- Testability: bisa test dengan mock provider

### Why Project-Centric?
- Save/load work
- Continue editing later
- Version control
- Collaboration (future)

## Testing

Run `main.py` untuk test arsitektur dasar:
```bash
python main.py

Ini akan:
Test Engine Manager
Test Project creation
Test Project save/load
Test Pipeline config
Test Render job
Next Steps
Lihat RESUME_BLOCK_PHASE1.md untuk roadmap lengkap.