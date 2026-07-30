# YouTube Auto Sub/Dub Studio 🎙️🎬

An automated pipeline to download, transcribe, translate, and dub YouTube videos. The system takes any video from YouTube, translates the audio into natural-sounding English speech (using Edge TTS), and generates a high-quality dubbed video with optional burnt-in subtitles.

Developer: **Pushkar Ovhal**

---

## 🌟 Key Features

- **Automated Media Downloader**: Wraps `yt-dlp` to download the best quality video and extracts standard 24kHz mono audio tracks with `FFmpeg`.
- **Advanced Speech Recognition**: Employs `faster-whisper` (utilizing GPU/CUDA if available) to extract timestamped dialogue segments.
- **Smart Chunking**: A silence-aware pacing algorithm that automatically groups tiny speech segments (up to 10s max, <0.8s silence gap) for natural translation phrasing and readable subtitles.
- **No-Key Translation**: Features a resilient translation client with a primary Google Translate RPC model and a BeautifulSoup mobile scraping fallback.
- **High-Concurrency TTS**: Uses Microsoft Edge's TTS API via `edge-tts` to generate translation audio clips concurrently using `asyncio.gather` for rapid processing.
- **Precision Audio Mixing**: Uses `pydub` to mix and overlay dubbed audio tracks on top of original audio, maintaining video duration sync.
- **Final Video Rendering**: Compiles everything back into an MP4 container, burning in SRT subtitles if requested.
- **Rich Terminal Interface**: Built with `rich` to show beautiful tables, real-time status spinners, and progress details.

---

## 📐 Architecture & Workflow

The pipeline runs sequentially inside a linear processing loop, sharing a `ProjectContext` state across different subsystems:

```mermaid
graph TD
    CLI["CLI Entrypoint (cli.py / main.py)"] --> Pipeline["Pipeline Orchestrator (pipeline.py)"]
    Pipeline --> YT["YouTube Downloader (youtube.py)"]
    Pipeline --> Whisper["Whisper Transcriber (faster-whisper)"]
    Pipeline --> Chunking["Speech Chunking (media.py)"]
    Pipeline --> Trans["Translation Engine (googlev4.py)"]
    Pipeline --> TTS["TTS Generator (tts.py)"]
    Pipeline --> AudioMix["Audio Mixer & SRT (media.py)"]
    Pipeline --> FFmpeg["FFmpeg Video Renderer (media.py)"]

    YT -.-> |yt-dlp| ExternalYT((YouTube Video))
    Whisper -.-> |PyTorch / CUDA| AudioFile[(wav Audio)]
    Trans -.-> |Google RPC Fallback| GoogleTranslate((Google Translate))
    TTS -.-> |edge-tts| MicrosoftTTS((Edge TTS API))
    AudioMix -.-> |pydub| WAVOut[(final_dub.wav)]
    FFmpeg -.-> |ffmpeg binary| MP4Out[(Final Output Video)]
```

---

## 🛠️ Prerequisites & Installation

### 1. System Requirements
- **Python**: `>= 3.10`
- **FFmpeg**: Must be installed on your system and added to your system's `PATH`.
- **Hardware (Optional but Recommended)**: A CUDA-enabled NVIDIA GPU with proper PyTorch drivers dramatically speeds up the transcription step.

### 2. Download and Setup

Clone the repository and navigate to its directory:
```bash
git clone https://github.com/Pushkar-Ovhal/dubbing-final.git
cd dubbing-final
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

Alternatively, you can install the pipeline as an editable python package:
```bash
pip install -e .
```

---

## 🚀 Usage

You can run the script using the executable command (if installed via pip) or directly using Python.

### CLI Syntax
```bash
yt-dub "<YOUTUBE_URL>" [OPTIONS]
# OR
python main.py "<YOUTUBE_URL>" [OPTIONS]
# OR
python -m dub_agent "<YOUTUBE_URL>" [OPTIONS]
```

### Options
| Option | Short | Description | Default |
| :--- | :--- | :--- | :--- |
| `--female` | `-f` | Use female voice for the English dubbing. | **Active by default** |
| `--male` | `-m` | Use male voice for the English dubbing. | - |
| `--sub` | `-s` | Include English subtitles burnt into the output video. | Disabled (dub only) |
| `--whisper_model` | `-wm` | Whisper model size (`tiny`, `base`, `small`, `medium`, `large-v3`). | `large-v3` |
| `--browser` | `-b` | Extract cookies from browser (`chrome`, `edge`, `firefox`) to bypass YouTube's bot-detection. | None |

### Examples

**Default Dubbing (Female Voice, No Subtitles):**
```bash
yt-dub "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**Male Voice with Subtitles and Small Whisper Model:**
```bash
yt-dub "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -m -s -wm small
```

**Bypassing age/bot restrictions using Chrome cookies:**
```bash
yt-dub "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --browser chrome
```

---

## 📁 Directory Structure

```
├── dub_agent/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py             # CLI Arguments parsing & Setup
│   ├── config.py          # Configuration and Voice presets
│   ├── engine.py          # Base pipeline execution classes
│   ├── exceptions.py      # Custom pipeline exception handlers
│   ├── googlev4.py        # Robust translation module
│   ├── language_map.json  # Supported TTS voices per language
│   ├── media.py           # Audio/Video editing & FFmpeg wrappers
│   ├── models.py          # Dataclasses & Shared directories config
│   ├── pipeline.py        # Main workflow orchestrator
│   ├── renderer.py        # Rendering utilities
│   ├── segmenter.py       # Speech/timing division
│   ├── transcriber.py     # Whisper API/Local transcriber
│   ├── tts.py             # Microsoft Edge TTS async wrapper
│   ├── ui.py              # Console rendering via Rich
│   └── utils.py           # Helper methods
├── tests/                 # Unit/Integration tests
├── main.py                # Legacy launcher
├── pyproject.toml         # Python packaging specs
├── requirements.txt       # Project dependencies
└── README.md              # Project documentation
```

---

## 🤝 Acknowledgements & Credits

- Cookie verification referred from **[mangodxd]**.

---

## 📄 License

This project is licensed under the MIT License - see the `pyproject.toml` file for details.

Developed with ❤️ by **[Pushkar Ovhal](https://github.com/Pushkar-Ovhal)**.

