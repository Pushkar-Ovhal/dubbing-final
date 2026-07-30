# YouTube Auto Sub/Dub Studio Architecture & Workflow Report

This report describes the high-level architecture, module breakdown, and data-flow pipeline for the YouTube Auto Sub/Dub Studio repository.

---

## 1. High-Level Architecture

The system is designed as a linear processing pipeline. It reads user requests from the command line, orchestrates several AI/ML and rendering components, and outputs a dubbed video (with optional subtitles embedded).

### System Component Diagram

```mermaid
graph TD
    %% CLI & Core Orchestrator
    CLI["CLI / Entrypoint<br/>(cli.py)"] --> Pipeline["Pipeline Orchestrator<br/>(pipeline.py)"]

    %% Modules / Subsystems
    Pipeline --> YT["YouTube Downloader<br/>(youtube.py)"]
    Pipeline --> Whisper["Whisper Transcriber<br/>(faster-whisper)"]
    Pipeline --> Chunking["Speech Chunking<br/>(media.py)"]
    Pipeline --> Trans["Translation Engine<br/>(googlev4.py)"]
    Pipeline --> TTS["TTS Generator<br/>(tts.py)"]
    Pipeline --> AudioMix["Audio Mixer & SRT<br/>(media.py)"]
    Pipeline --> FFmpeg["FFmpeg Video Renderer<br/>(media.py)"]

    %% External libraries & APIs
    YT -.-> |yt-dlp| ExternalYT((YouTube Video))
    Whisper -.-> |PyTorch / CUDA| AudioFile[(wav Audio)]
    Trans -.-> |batchexecute / web scrape| GoogleTranslate((Google Translate))
    TTS -.-> |edge-tts| MicrosoftTTS((Edge TTS API))
    AudioMix -.-> |pydub| WAVOut[(final_dub.wav)]
    FFmpeg -.-> |ffmpeg binary| MP4Out[(Final Output Video)]
```

---

## 2. Core Execution Workflow

The pipeline execution flow proceeds in a sequential set of steps, passing data inside a shared context structure.

### Pipeline Workflow Sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as User CLI
    participant P as Pipeline (pipeline.py)
    participant Y as Downloader (youtube.py)
    participant W as Whisper (faster-whisper)
    participant T as Translator (googlev4.py)
    participant TTS as TTS Engine (tts.py)
    participant M as Media Utils (media.py)

    User->>P: Execute with URL & Target Settings
    activate P
    P->>Y: download_project(url)
    activate Y
    Y-->>P: ProjectContext (mp4 video & wav audio)
    deactivate Y

    P->>W: WhisperModel.transcribe(audio_path)
    activate W
    W-->>P: Raw segments with times & texts
    deactivate W

    P->>M: smart_chunk(raw_segments)
    activate M
    M-->>P: List of SubtitleSegments (grouped)
    deactivate M

    P->>T: translate_batch(texts, target)
    activate T
    T-->>P: Translated texts (sub/dub)
    deactivate T

    P->>TTS: tts(text, voice, output_path) [Async Concurrently]
    activate TTS
    TTS-->>P: Individual .mp3 audio clips
    deactivate TTS

    P->>M: mix_dubbing(original_audio, segments)
    activate M
    Note over M: Overlays TTS clips onto silence track matching original duration
    M-->>P: final_dub.wav
    deactivate M

    rect rgb(240, 248, 255)
        Note over P, M: Optional: Subtitle generation (.srt)
        P->>M: generate_srt(segments)
    end

    P->>M: render_video(mp4, srt, wav)
    activate M
    Note over M: FFmpeg merges audio, burns subtitles if enabled
    M-->>P: Final Video MP4
    deactivate M
    
    P-->>User: Complete! Output path displayed
    deactivate P
```

---

## 3. Data Models

All state during a dubbing and subtitling session is stored in two structured dataclasses found in [models.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/models.py):

### `ProjectContext`
Holds the references to downloaded raw assets, intermediate timing records, and output files.
* **Fields**:
  * `video_id` (`str`): The unique ID of the YouTube video.
  * `video_path` (`Path`): Path to downloaded source MP4 video.
  * `audio_path` (`Path`): Path to extracted mono 24kHz source WAV audio.
  * `segments` (`List[SubtitleSegment]`): The structured speech segments.
  * `subtitle_path` (`Optional[Path]`): Path to the generated SRT file.
  * `dub_audio_path` (`Optional[Path]`): Path to the generated mixed WAV track.
  * `output_path` (`Optional[Path]`): Path to the final output video.

### `SubtitleSegment`
Represents a cohesive chunk of text, timing constraints, and translation details.
* **Fields**:
  * `start` (`float`): Start time in seconds.
  * `end` (`float`): End time in seconds.
  * `source_text` (`str`): Raw English text transcribed by Whisper.
  * `translated_text_sub` (`Optional[str]`): Text to show in subtitles (if translated).
  * `translated_text_dub` (`Optional[str]`): Text to speak in dubbing (if translated).
  * `tts_audio_path` (`Optional[Path]`): Path to the single synthesized voice file (`temp/tts_{i}.mp3`).

---

## 4. Architectural Components & Files

The directory structure is organized with a single package folder [dub_agent](file:///d:/backup%20dubber/YT-Dubber/dub_agent) holding the implementation. Below is the file-by-file breakdown:

| File / Component | Primary Responsibilities | Core Logic & APIs |
| :--- | :--- | :--- |
| **[main.py](file:///d:/backup%20dubber/YT-Dubber/main.py)** | Legacy launcher | Delegates to `dub_agent.cli:main` |
| **[cli.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/cli.py)** | CLI Interface | Parses arguments (gender, whisper model size, browser cookies) and triggers `run_pipeline` |
| **[pipeline.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/pipeline.py)** | Orchestration Engine | Coordinates step-by-step pipeline execution, resource cleanup, and console messages |
| **[youtube.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/youtube.py)** | Media Fetching | Wraps `yt-dlp` to download video and `ffmpeg` to extract a 24kHz mono WAV audio file |
| **[media.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/media.py)** | Audio/Video processing | Handles smart segment grouping, overlays TTS clips with `pydub`, creates SRT files, and uses `ffmpeg` to render outputs |
| **[googlev4.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/googlev4.py)** | Translation Client | Batch-translates text segments using batch RPC (primary) or HTML scrape fallback |
| **[tts.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/tts.py)** | Voice Synthesis | Interacts with `edge-tts` to download MP3 voice clips, featuring retry and timeout logic |
| **[models.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/models.py)** | Pathing & Dataclasses | Declares shared directories (`.cache`, `temp`, `output`) and structure classes |
| **[config.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/config.py)** | Configurations | Manages fallback configuration settings and voice pools |
| **[ui.py](file:///d:/backup%20dubber/YT-Dubber/dub_agent/ui.py)** | Console Interface | Uses `rich` to print beautiful progress lines and status headers |

---

## 5. Key Pipeline Optimization Highlights

### Smart Chunking (`smart_chunk`)
Whisper outputs fine-grained segment timings. For translation and TTS, tiny segments (e.g. single-word phrases) lead to unnatural speech cadence. The `smart_chunk` routine groups contiguous segments together using:
* **Silence gap check**: Groups segments if they are separated by less than `0.8` seconds.
* **Duration threshold**: Limits maximum chunk size to `10.0` seconds to keep SRT lines readable and prevent translator overload.

### Dual-Method Translation (`GoogleTranslator`)
Includes two fallback modes to translate strings without API keys:
1. **RPC Mode (Primary)**: Mocks `batchexecute` requests that translate.google.com uses in browser interactions, returning structured JSON response segments.
2. **Scraping Mode (Fallback)**: Sends standard HTTP GET requests to Google's mobile translate endpoint (`https://translate.google.com/m`) and extracts translations using `BeautifulSoup`.

### High-Concurrency TTS (`asyncio.gather`)
To avoid slow sequential HTTP requests when dubbing long videos, individual speech clips are generated concurrently. Each segment's translation is requested asynchronously in a parallel thread pool using `asyncio.gather` with automatic retry logic on timeout or small file errors.
