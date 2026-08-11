# 🚀 TraceCut

An intelligent **Multimodal AI Video Analysis and Highlight Extraction System** that automatically understands long-form video and finds relevant sections using natural-language requests.

Unlike conventional video editing tools that require manually searching through timestamps, **TraceCut analyzes speech, visual scenes, and on-screen text to build a multimodal timeline**, identify important topics, search for relevant sections, and automatically render the requested part as an MP4 clip.

For example:

```bash
tracecut extract "https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"
```

TraceCut automatically downloads the video, extracts audio and frames, transcribes speech, detects visual scenes, performs OCR, builds a multimodal timeline, searches the timeline, plans the clip, and renders the matching section.

---

# ✨ Features

- 🎬 Local Video Processing
- 🌐 Video URL Ingestion
- 📥 Automatic Video Downloading using yt-dlp
- 🎙️ Whisper Speech Transcription
- 👁️ Visual Scene Detection
- 🔎 Optical Character Recognition (OCR)
- 🧠 Multimodal Timeline Construction
- 🏷️ Topic Detection
- ⭐ Automatic Highlight Detection
- 🔍 Natural-Language Video Search
- ⏱️ Relevant Timestamp Detection
- ✂️ Automatic Clip Planning
- 🎞️ MP4 Clip Rendering
- ⚡ NVIDIA NVENC GPU Acceleration
- 📊 JSON Highlight Metadata
- 🔐 SHA-256 Media Provenance Hashing
- 💻 Command-Line Interface
- 🧪 Automated Unit Tests

---

# 🧠 Core Concept

TraceCut combines multiple sources of information from a video instead of relying only on subtitles or manually provided timestamps.

The system analyzes:

```text
                         Video
                           │
             ┌─────────────┴─────────────┐
             │                           │
           Audio                    Video Frames
             │                           │
             ▼                     ┌─────┴─────┐
      Whisper Speech             Scene       OCR
       Transcription           Detection
             │                     │           │
             └─────────────────────┴───────────┘
                           │
                           ▼
                 Multimodal Timeline
                           │
                ┌──────────┴──────────┐
                │                     │
                ▼                     ▼
         Topic Detection      Highlight Detection
                │                     │
                └──────────┬──────────┘
                           │
                           ▼
                 Natural-Language Query
                           │
                           ▼
                  Relevant Timestamp
                           │
                           ▼
                     Clip Planning
                           │
                           ▼
                  NVIDIA NVENC / FFmpeg
                           │
                           ▼
                       MP4 Output
```

---

# 🔍 Natural-Language Video Search

The main feature of TraceCut is the ability to search inside a video using normal language.

Instead of manually searching through a 30-minute video:

```text
Where do they explain CUDA cores?
```

TraceCut searches the multimodal timeline and identifies the most relevant section.

Example:

```text
Query:
where they explain CUDA cores

Best match:
355.30s -> 362.44s

Score:
0.70

Topic:
GPU Cores and GPU Chip Architecture

Text:
and then inside each warp are 32 CUDA,
or shading cores, and one tensor core.
```

The selected section is then automatically rendered:

```text
storage/output/highlight_001.mp4
```

---

# 🌐 URL Video Processing

TraceCut can process supported video URLs directly.

Example:

```bash
tracecut extract \
"https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"
```

The system uses **yt-dlp** to download the source media and then processes it through the same multimodal analysis pipeline used for local videos.

---

# 🎬 Local Video Processing

TraceCut also supports local video files.

Example:

```bash
tracecut extract \
storage/test/video.mp4 \
--request "where they explain CUDA cores"
```

---

# ⚙️ Multimodal Processing Pipeline

TraceCut processes a video through multiple analysis stages.

## 1. Media Ingestion

The system accepts:

- Local video files
- Supported video URLs

The source media is ingested and prepared for analysis.

---

## 2. Audio Extraction

FFmpeg extracts the audio track from the source video.

```text
Video
  │
  ▼
FFmpeg
  │
  ▼
Audio
```

---

## 3. Speech Transcription

TraceCut uses **Whisper** to generate timestamped speech segments.

Example:

```text
355.30s -> 362.44s

"and then inside each warp are 32 CUDA,
or shading cores, and one tensor core."
```

These timestamped speech segments become part of the multimodal timeline.

---

## 4. Frame Extraction

Video frames are extracted at regular intervals using FFmpeg.

Example:

```text
0s
2s
4s
6s
8s
...
```

The extracted frames are used for visual scene analysis and OCR.

---

## 5. Visual Scene Detection

TraceCut analyzes extracted frames to detect significant visual scenes throughout the video.

This provides additional visual context alongside the speech transcript.

---

## 6. Optical Character Recognition

OCR detects text appearing inside video frames.

This can capture information such as:

- Presentation slides
- Diagrams
- Code
- Labels
- Titles
- On-screen explanations

---

## 7. Multimodal Timeline

Speech, visual scenes, and OCR information are combined into a unified timeline.

```text
Video Timeline
      │
      ├── Speech Event
      │
      ├── Visual Scene
      │
      ├── OCR Event
      │
      ├── Speech Event
      │
      └── Visual Scene
```

This timeline becomes the central representation used by the intelligence layer.

---

# 🏷️ Topic Detection

TraceCut identifies topics from the multimodal timeline.

Example topics:

```text
GPU Cores and GPU Chip Architecture
GPU Chip Architecture and GPU Cores
SIMT and Warps and GPU Cores
```

Topic information helps organize the video and improve natural-language search relevance.

---

# ⭐ Highlight Detection

TraceCut can identify potentially important sections of a video.

The highlight detector considers technical and explanatory content when assigning relevance.

Examples of high-value technical terms include:

```text
GPU
CPU
graphics
processor
architecture
core
cores
CUDA
memory
bandwidth
parallel
SIMD
SIMT
warp
threads
tensor
neural
AI
ray tracing
algorithm
matrix
matrices
transistor
transistors
```

TraceCut can also exclude common CTA and promotional content such as:

```text
like and subscribe
subscribe
thanks for watching
patreon
sponsor
sponsored by
this video is sponsored
follow me
follow us
```

---

# 🔎 Query Engine

The Query Engine searches the multimodal timeline using a natural-language request.

Example:

```text
User Request
      │
      ▼
"where they explain CUDA cores"
      │
      ▼
Query Engine
      │
      ▼
Timeline Search
      │
      ▼
Relevant Events
      │
      ▼
Best Matching Section
```

The search result contains:

- Start timestamp
- End timestamp
- Relevance score
- Topic
- Matching text

---

# ✂️ Clip Planning

After finding the relevant section, TraceCut converts the search result into a clip plan.

The clip planner applies duration constraints and generates an output filename.

```text
Relevant Section
       │
       ▼
  Clip Planner
       │
       ▼
Start / End Time
       │
       ▼
Output Filename
```

Example:

```text
Start:
355.30s

End:
362.44s

Output:
highlight_001.mp4
```

---

# ⚡ NVIDIA GPU Acceleration

TraceCut supports NVIDIA hardware-accelerated video encoding through **NVENC**.

The rendering pipeline can use:

```text
h264_nvenc
```

Architecture:

```text
Input Video
     │
     ▼
Timestamp Selection
     │
     ▼
FFmpeg
     │
     ▼
NVIDIA NVENC
     │
     ▼
H.264 MP4
```

This allows the final clip-rendering stage to take advantage of NVIDIA GPU hardware acceleration.

---

# 📊 Output

TraceCut generates rendered MP4 clips and JSON metadata.

Example:

```text
storage/output/
│
├── highlight_001.mp4
├── highlight_002.mp4
├── highlight_003.mp4
└── highlights.json
```

Example result:

```text
Best match:
355.30s -> 362.44s

Score:
0.70

Topic:
GPU Cores and GPU Chip Architecture

Text:
and then inside each warp are 32 CUDA,
or shading cores, and one tensor core.

Output:
storage/output/highlight_001.mp4
```

---

# 🔐 Media Provenance

TraceCut supports **SHA-256 media provenance hashing**.

The source media can be fingerprinted using SHA-256 to provide a reproducible identifier for processed media.

```text
Video
  │
  ▼
SHA-256 Hash
  │
  ▼
Media Fingerprint
```

---

# 🖥️ Command-Line Interface

TraceCut provides a command-line interface for video processing and extraction.

## Display Help

```bash
tracecut --help
```

Output:

```text
usage: tracecut [-h] {process,extract} ...

Multimodal AI video analysis and highlight extraction.

positional arguments:
  {process,extract}
    process          Analyze a video and generate highlights.
    extract          Find and render a requested part of a video.
```

---

# 🎯 Process a Video

Automatically analyze a video and generate highlights:

```bash
tracecut process video.mp4 --highlights 10
```

---

# 🔍 Extract a Requested Section

Search for a specific section:

```bash
tracecut extract video.mp4 \
--request "where they explain CUDA cores"
```

---

# 🌐 Extract from a Video URL

```bash
tracecut extract \
"https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"
```

---

# 🎙️ Select Whisper Model

The extraction command supports selecting the Whisper model:

```bash
tracecut extract video.mp4 \
--request "where they explain GPU architecture" \
--whisper-model small
```

The default model is:

```text
small
```

---

# 📁 Specify Output Directory

```bash
tracecut extract video.mp4 \
--request "where they explain CUDA cores" \
--output storage/output
```

---

# 🧪 Automated Tests

TraceCut includes automated unit tests for important core components.

Run the tests:

```bash
PYTHONPATH=backend pytest -q
```

Current test result:

```text
......                                                                 [100%]

6 passed in 0.14s
```

Tests currently cover:

- Highlight detector creation
- CTA exclusion
- Technical text scoring
- Query engine initialization
- Clip planner duration limits
- Clip output naming

---

# 🏗️ System Architecture

```text
                         Video Input
                              │
                ┌─────────────┴─────────────┐
                │                           │
           Local Video                  Video URL
                │                           │
                │                         yt-dlp
                │                           │
                └─────────────┬─────────────┘
                              │
                              ▼
                       Media Ingestion
                              │
                     ┌────────┴────────┐
                     │                 │
                     ▼                 ▼
              Audio Extraction    Frame Extraction
                     │                 │
                     ▼           ┌─────┴─────┐
                  Whisper        │           │
                     │        Scene        OCR
                     │       Detection
                     │          │           │
                     └──────────┴───────────┘
                              │
                              ▼
                    Multimodal Timeline
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
              Topic Detection    Highlight Detection
                    │                   │
                    └─────────┬─────────┘
                              │
                              ▼
                        Query Engine
                              │
                              ▼
                     Relevant Timestamp
                              │
                              ▼
                        Clip Planner
                              │
                              ▼
                     FFmpeg / NVENC
                              │
                              ▼
                         MP4 Output
```

---

# 📂 Project Structure

```text
TraceCut
│
├── backend/
│   └── app/
│       │
│       ├── audio/
│       │   ├── extractor.py
│       │   ├── models.py
│       │   └── transcriber.py
│       │
│       ├── core/
│       │   └── config.py
│       │
│       ├── ingestion/
│       │   ├── downloader.py
│       │   ├── metadata.py
│       │   └── service.py
│       │
│       ├── intelligence/
│       │   ├── highlight_detector.py
│       │   ├── query_engine.py
│       │   ├── timeline.py
│       │   ├── timeline_builder.py
│       │   └── topic_detector.py
│       │
│       ├── provenance/
│       │   └── hashing.py
│       │
│       ├── rendering/
│       │   ├── batch_renderer.py
│       │   ├── clip_planner.py
│       │   └── clip_renderer.py
│       │
│       ├── vision/
│       │   ├── analyzer.py
│       │   ├── frame_extractor.py
│       │   ├── ocr.py
│       │   ├── scene_detector.py
│       │   └── text_regions.py
│       │
│       └── cli.py
│
├── tests/
│   ├── __init__.py
│   ├── test_clip_planner.py
│   ├── test_highlight_detector.py
│   └── test_query_engine.py
│
├── storage/
│   ├── audio/
│   ├── clips/
│   ├── exports/
│   ├── frames/
│   ├── media/
│   ├── output/
│   └── test/
│
├── pyproject.toml
├── .gitignore
├── LICENSE
└── README.md
```

---

# ⚙️ Technologies Used

- Python
- OpenAI Whisper
- FFmpeg
- FFprobe
- NVIDIA NVENC
- yt-dlp
- OpenCV
- OCR
- NumPy
- pytest

---

# 💻 System Requirements

Recommended environment:

- Python 3.11+
- FFmpeg
- FFprobe
- Tesseract OCR
- NVIDIA GPU with NVENC support for GPU-accelerated rendering

Verify FFmpeg:

```bash
ffmpeg -version
```

Verify FFprobe:

```bash
ffprobe -version
```

Check NVIDIA NVENC encoders:

```bash
ffmpeg -hide_banner -encoders | grep nvenc
```

---

# 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/NOS7300/tracecut.git
```

Go into the project:

```bash
cd tracecut
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install the project:

```bash
pip install -e .
```

Install testing tools:

```bash
pip install pytest
```

---

# ▶️ Complete Example

Run TraceCut against a video:

```bash
tracecut extract \
"https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"
```

TraceCut performs:

```text
Video URL
    │
    ▼
yt-dlp Download
    │
    ▼
Audio Extraction
    │
    ▼
Whisper Transcription
    │
    ▼
Frame Extraction
    │
    ├── Scene Detection
    │
    └── OCR
    │
    ▼
Multimodal Timeline
    │
    ├── Topic Detection
    │
    └── Highlight Detection
    │
    ▼
Natural-Language Query
    │
    ▼
Relevant Timestamp
    │
    ▼
Clip Planning
    │
    ▼
FFmpeg / NVIDIA NVENC
    │
    ▼
MP4 Highlight
```

---

# 📈 Example Result

Example query:

```text
where they explain CUDA cores
```

TraceCut identified:

```text
Best match:
355.30s -> 362.44s

Score:
0.70

Topic:
GPU Cores and GPU Chip Architecture

Text:
and then inside each warp are 32 CUDA,
or shading cores, and one tensor core.
```

Generated output:

```text
storage/output/highlight_001.mp4
```

---

# 🔮 Future Improvements

- Semantic embedding-based video search
- Vector database integration
- LLM-powered query understanding
- Multiple ranked search results
- Web-based interface
- Automatic subtitles
- Automatic clip titles
- Automatic summaries
- Thumbnail generation
- Speaker identification
- Improved temporal boundary detection
- GPU-accelerated video decoding
- Batch processing
- REST API
- Docker deployment
- Background job processing

---

# 📄 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author

**Nandan Parambalath**

GitHub:

https://github.com/NOS7300

---