# TraceCut

An intelligent **Multimodal AI Video Analysis and Highlight Extraction System** that automatically understands long-form video and finds relevant sections using natural-language requests.

Unlike conventional video editing tools that require manually searching through timestamps, **TraceCut analyzes speech, visual scenes, and on-screen text to build a multimodal timeline**.

Users can simply describe what they want from a video:

```bash
tracecut extract "https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"

✨ Features
🎬 Local video processing
🌐 Video URL ingestion
📥 Automatic video downloading using yt-dlp
🎙️ Whisper speech transcription
👁️ Visual scene detection
🔎 Optical Character Recognition (OCR)
🧠 Multimodal timeline construction
🏷️ Automatic topic detection
⭐ Intelligent highlight detection
💬 Natural-language video search
✂️ Automatic clip planning
🚀 NVIDIA NVENC GPU rendering
📄 JSON highlight metadata
🔐 SHA-256 media provenance
🖥️ Command-line interface
🧪 Automated tests
🧠 Core Concept

TraceCut combines multiple sources of information from a video instead of relying only on subtitles or speech.

The system analyzes:

Video
  │
  ├── Audio
  │     │
  │     └── Whisper Transcription
  │
  └── Video Frames
        │
        ├── Scene Detection
        │
        └── OCR
              │
              ▼
       Multimodal Timeline
              │
       ┌──────┴──────┐
       │             │
       ▼             ▼
 Topic Detection   Highlight Detection
       │             │
       └──────┬──────┘
              │
              ▼
      Natural Language Query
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
🔍 Natural-Language Video Search

The main feature of TraceCut is the ability to search inside a video using normal language.

Instead of manually looking through a long video, the user can describe the section they want.

Example:

tracecut extract video.mp4 \
--request "where they explain CUDA cores"

TraceCut analyzes the video and searches its multimodal timeline.

Example result:

Best match: 355.30s -> 362.44s
Score: 0.70

Topic:
GPU Cores and GPU Chip Architecture

Text:
and then inside each warp are 32 CUDA,
or shading cores, and one tensor core.

The selected section is then automatically rendered into an MP4 clip.

🌐 URL Video Processing

TraceCut supports video URLs through yt-dlp.

Example:

tracecut extract \
"https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"

The complete pipeline becomes:

Video URL
    │
    ▼
yt-dlp
    │
    ▼
Downloaded Video
    │
    ▼
Audio Extraction
    │
    ▼
Frame Extraction
    │
    ├───────────────┐
    ▼               ▼
Whisper          Vision
    │               │
    │          ┌────┴────┐
    │          ▼         ▼
    │       Scenes      OCR
    │          │         │
    └──────────┴─────────┘
               │
               ▼
      Multimodal Timeline
               │
               ▼
        Topic Detection
               │
               ▼
       Natural-Language Search
               │
               ▼
        Relevant Timestamp
               │
               ▼
          Clip Planning
               │
               ▼
       NVIDIA GPU Rendering
               │
               ▼
            MP4 Clip
🎙️ Speech Analysis

TraceCut extracts the audio track from the source video and prepares it for speech recognition.

Whisper generates timestamped speech segments.

Example:

355.30s -> 362.44s

"and then inside each warp are 32 CUDA,
or shading cores, and one tensor core."

These timestamped speech segments become events inside the multimodal timeline.

👁️ Computer Vision

TraceCut also analyzes the visual content of the video.

The vision pipeline includes:

Frame extraction
Scene detection
OCR
Text-region analysis
Visual timeline events

Frames are periodically extracted from the video and associated with timestamps.

Example:

Video
 │
 ├── 00:00 → Frame
 ├── 00:02 → Frame
 ├── 00:04 → Frame
 ├── 00:06 → Frame
 └── ...

This allows TraceCut to combine visual information with speech information.

🔎 OCR

TraceCut uses OCR to detect text displayed inside video frames.

This is useful when important information appears visually rather than being spoken.

For example:

Speech
   +
Visual Scene
   +
On-Screen Text
   │
   ▼
Multimodal Timeline

This allows the system to preserve multiple types of information about the same section of a video.

🏷️ Topic Detection

TraceCut analyzes the generated timeline and identifies topics discussed throughout the video.

For example, during testing on a GPU architecture video, TraceCut identified topics such as:

GPU Cores and GPU Chip Architecture

GPU Chip Architecture and GPU Cores

3D Graphics and Graphics Memory

SIMT and Warps and GPU Cores

Bitcoin Mining and Tensor Cores

Topics help provide additional context for highlight detection and natural-language search.

⭐ Intelligent Highlight Detection

TraceCut can automatically identify potentially important sections of a video.

The highlight detector evaluates speech content using technical and contextual signals.

High-value terms include concepts such as:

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
bitcoin
ray tracing
algorithm
matrix
matrices
transistor
transistors

The system also recognizes hook phrases such as:

how many
why
what happens
the reason
however
but
in order to
this means
the key
the important
imagine
surprisingly
rather than
instead

Promotional and call-to-action sections can be excluded.

Examples:

This video is sponsored by...

Like and subscribe

Thanks for watching

Check out the link

Follow me
💬 Query Engine

TraceCut contains a dedicated query engine for searching the multimodal timeline.

Example:

Query:
where they explain CUDA cores

Possible matches:

1. 355.33s -> 362.47s
   GPU Cores and GPU Chip Architecture

2. 484.83s -> 494.99s
   GPU Chip Architecture and GPU Cores

3. 499.75s -> 515.27s
   GPU Chip Architecture and GPU Cores

4. 382.43s -> 390.17s
   GPU Cores and GPU Chip Architecture

5. 527.55s -> 537.11s
   GPU Chip Architecture and GPU Cores

The highest-ranked result is selected for automatic extraction.

✂️ Automatic Clip Planning

After finding the requested section, TraceCut converts the search result into a clip plan.

The planner ensures that the generated clip follows configured duration limits.

Example:

Search Result

355.30s
   │
   │
362.44s
   │
   ▼
Clip Planner
   │
   ▼
Final Clip

This removes the need for manually specifying start and end timestamps.

🚀 NVIDIA GPU Rendering

TraceCut uses FFmpeg for final video rendering.

When NVIDIA hardware encoding is available, TraceCut uses:

h264_nvenc

Example rendering pipeline:

Source Video
     │
     ▼
Selected Timestamp
     │
     ▼
FFmpeg
     │
     ├── Video → NVIDIA NVENC
     │
     └── Audio → AAC
     │
     ▼
MP4 Highlight

This allows the final clip to be rendered using NVIDIA GPU hardware acceleration.

📄 JSON Metadata

TraceCut generates metadata for extracted highlights.

Example:

[
    {
        "rank": 1,
        "start": 355.30,
        "end": 362.44,
        "duration": 7.14,
        "score": 0.70,
        "topic": "GPU Cores and GPU Chip Architecture",
        "text": "and then inside each warp are 32 CUDA, or shading cores, and one tensor core.",
        "output": "storage/output/highlight_001.mp4"
    }
]

The metadata allows the generated clips to be associated with:

Timestamp
Duration
Relevance score
Topic
Transcript text
Output file
🔐 Media Provenance

TraceCut generates a SHA-256 hash for ingested media.

This provides a reproducible fingerprint for the source video.

The ingestion pipeline records:

Filename
Path
Source URL
SHA-256
Media Metadata

This helps associate analysis results with the exact source media used by the system.

🏗️ System Architecture
                         ┌──────────────────┐
                         │   Video / URL    │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌──────────────────┐
                         │     Ingestion    │
                         │ yt-dlp / Local   │
                         └────────┬─────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                    ▼                           ▼
             ┌──────────────┐           ┌──────────────┐
             │     Audio    │           │     Video    │
             │   Extraction │           │    Frames    │
             └───────┬──────┘           └───────┬──────┘
                     │                          │
                     ▼                          ▼
             ┌──────────────┐           ┌──────────────┐
             │    Whisper   │           │     Vision   │
             │ Transcription│           │ Scene + OCR  │
             └───────┬──────┘           └───────┬──────┘
                     │                          │
                     └────────────┬─────────────┘
                                  │
                                  ▼
                       ┌────────────────────┐
                       │ Multimodal Timeline│
                       └─────────┬──────────┘
                                 │
                  ┌──────────────┴──────────────┐
                  │                             │
                  ▼                             ▼
          ┌──────────────┐              ┌──────────────┐
          │    Topic     │              │   Highlight  │
          │   Detection  │              │   Detection  │
          └──────┬───────┘              └──────┬───────┘
                 │                             │
                 └──────────────┬──────────────┘
                                │
                                ▼
                       ┌───────────────────┐
                       │   Query Engine    │
                       │ Natural Language  │
                       └─────────┬─────────┘
                                 │
                                 ▼
                       ┌───────────────────┐
                       │    Clip Planner   │
                       └─────────┬─────────┘
                                 │
                                 ▼
                       ┌───────────────────┐
                       │ FFmpeg + NVENC    │
                       └─────────┬─────────┘
                                 │
                                 ▼
                       ┌───────────────────┐
                       │    MP4 Output     │
                       └───────────────────┘
⚙️ Technologies Used
Python
OpenAI Whisper
OpenCV
Tesseract OCR
FFmpeg
yt-dlp
NumPy
NVIDIA NVENC
pytest
setuptools
Linux
📂 Project Structure
TraceCut
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │
│   │   ├── audio/
│   │   │   ├── __init__.py
│   │   │   ├── extractor.py
│   │   │   ├── models.py
│   │   │   └── transcriber.py
│   │   │
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py
│   │   │
│   │   ├── database/
│   │   │
│   │   ├── extraction/
│   │   │
│   │   ├── ingestion/
│   │   │   ├── __init__.py
│   │   │   ├── downloader.py
│   │   │   ├── metadata.py
│   │   │   └── service.py
│   │   │
│   │   ├── intelligence/
│   │   │   ├── __init__.py
│   │   │   ├── highlight_detector.py
│   │   │   ├── query_engine.py
│   │   │   ├── timeline.py
│   │   │   ├── timeline_builder.py
│   │   │   └── topic_detector.py
│   │   │
│   │   ├── provenance/
│   │   │   ├── __init__.py
│   │   │   └── hashing.py
│   │   │
│   │   ├── rendering/
│   │   │   ├── __init__.py
│   │   │   ├── batch_renderer.py
│   │   │   ├── clip_planner.py
│   │   │   └── clip_renderer.py
│   │   │
│   │   ├── vision/
│   │   │   ├── __init__.py
│   │   │   ├── analyzer.py
│   │   │   ├── frame_extractor.py
│   │   │   ├── ocr.py
│   │   │   ├── scene_detector.py
│   │   │   └── text_regions.py
│   │   │
│   │   └── workers/
│   │
│   └── ...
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
├── .gitignore
├── pyproject.toml
└── README.md
🚀 Installation
1. Clone the Repository
git clone https://github.com/NOS7300/tracecut.git
2. Enter the Project
cd tracecut
3. Create a Virtual Environment
python -m venv .venv
4. Activate the Environment
Linux / macOS
source .venv/bin/activate
Windows
.venv\Scripts\activate
5. Install TraceCut
pip install -e .
6. Install Testing Tools
pip install pytest
7. Verify Installation
tracecut --help

Expected:

usage: tracecut [-h] {process,extract} ...

Multimodal AI video analysis and highlight extraction.
🛠️ System Requirements

TraceCut requires:

Python 3.11+
FFmpeg
Tesseract OCR
yt-dlp
Sufficient storage for downloaded videos and extracted frames

For GPU-accelerated rendering:

NVIDIA GPU
NVIDIA NVENC support
FFmpeg compiled with NVENC support

CPU-based processing can still be used for components that do not require GPU acceleration.

▶️ Usage
Automatic Highlight Extraction

Analyze a local video and generate the highest-ranked highlights:

tracecut process video.mp4 --highlights 10

Example:

tracecut process storage/test/speech_test.mp4 \
--highlights 3

Output:

storage/output/
├── highlight_001.mp4
├── highlight_002.mp4
├── highlight_003.mp4
└── highlights.json
💬 Natural-Language Extraction

Search a local video using natural language:

tracecut extract video.mp4 \
--request "where they explain CUDA cores"
🌐 URL + Natural-Language Extraction

Process a supported online video directly:

tracecut extract \
"https://www.youtube.com/watch?v=VIDEO_ID" \
--request "where they explain CUDA cores"

TraceCut will:

1. Download the video
2. Extract audio
3. Extract frames
4. Generate transcript
5. Detect visual scenes
6. Run OCR
7. Build multimodal timeline
8. Detect topics
9. Search the requested section
10. Plan the clip
11. Render the result
🔧 Command Reference
Show Help
tracecut --help
Process Video
tracecut process VIDEO

Options:

--highlights
--whisper-model
--output

Example:

tracecut process video.mp4 \
--highlights 5 \
--whisper-model small \
--output storage/output
Extract Requested Section
tracecut extract VIDEO \
--request "DESCRIPTION"

Options:

--request
--whisper-model
--output

Example:

tracecut extract video.mp4 \
--request "where they explain how GPU cores work"
🧪 Testing

TraceCut includes automated tests for core components.

Run:

PYTHONPATH=backend pytest -q

Current test suite:

6 passed

The tests cover:

Highlight detection
CTA exclusion
Technical-content scoring
Query engine initialization
Clip planning
Clip duration constraints
Clip output naming

Python syntax can also be checked using:

python -m compileall -q backend

Git whitespace validation:

git --no-pager diff --check
📊 Example End-to-End Test

A long-form GPU architecture video was used to test the complete pipeline.

The system successfully processed:

Video:
3840 × 2160
30 FPS
AV1

Duration:
~28 minutes

Speech segments:
311

Visual scenes:
9

Multimodal timeline events:
322

Detected topics:
8

Natural-language query:

where they explain CUDA cores

Best result:

355.30s -> 362.44s

Topic:
GPU Cores and GPU Chip Architecture

Score:
0.70

The selected section was then rendered using:

h264_nvenc

and produced:

storage/output/highlight_001.mp4
📈 Processing Pipeline

TraceCut separates the video processing workflow into independent stages.

┌─────────────────────────────────────────────┐
│                 INGESTION                   │
│                                             │
│        Local File / Video URL               │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│              MEDIA ANALYSIS                 │
│                                             │
│  Audio Extraction       Frame Extraction    │
└──────────────┬──────────────────┬───────────┘
               │                  │
               ▼                  ▼
        ┌────────────┐     ┌──────────────┐
        │  Whisper   │     │ Scene + OCR  │
        └─────┬──────┘     └──────┬───────┘
              │                   │
              └─────────┬─────────┘
                        ▼
              ┌──────────────────┐
              │ Multimodal       │
              │ Timeline         │
              └────────┬─────────┘
                       │
              ┌────────┴────────┐
              ▼                 ▼
       Topic Detection    Highlight Detection
              │                 │
              └────────┬────────┘
                       ▼
                Query Engine
                       │
                       ▼
                Clip Planner
                       │
                       ▼
                 FFmpeg/NVENC
                       │
                       ▼
                  MP4 Output
📁 Generated Data

TraceCut uses separate directories for generated processing data:

storage/
├── audio/
│   └── Extracted WAV files
│
├── frames/
│   └── Extracted video frames
│
├── media/
│   └── Ingested/downloaded videos
│
├── clips/
│   └── Intermediate clips
│
├── exports/
│   └── Exported media
│
├── output/
│   └── Final highlights
│
└── test/
    └── Test media

Generated media is excluded from Git using .gitignore.

🔮 Future Improvements

The current implementation provides the core extraction pipeline.

Potential future improvements include:

🧠 Semantic embeddings for deeper video search
🤖 LLM-based query understanding
🌐 Web-based user interface
🖼️ Automatic thumbnail generation
📝 Automatic subtitle generation
🔎 Multiple ranked search results
✂️ Generate multiple clips from one query
🗂️ Persistent video indexing
⚡ Faster incremental processing
📱 Automatic vertical video generation
🎬 YouTube Shorts / Reels formatting
🔄 Background job processing
🎮 Multi-GPU processing
📊 Advanced highlight ranking
💾 Persistent analysis database
📄 License

This project is currently provided without a license.

👨‍💻 Author

Nandan Parambalath

GitHub:

https://github.com/NOS7300