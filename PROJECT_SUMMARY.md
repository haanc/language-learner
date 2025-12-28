# Language Learning Assistant - Project Summary

## Project Overview

**Language Learning Assistant** (语言学习助手) is a desktop application that helps users learn languages through video/audio content. It extracts audio from YouTube/Bilibili videos or local files, transcribes speech using Azure OpenAI Whisper, translates with grammar annotations using GPT, and generates comprehensive Word documents for study.

## Development Timeline

- **Start Date**: December 27, 2024
- **Completion Date**: December 28, 2024
- **Development Approach**: Vibe Coding with AI assistance

## Technical Stack

| Component | Technology |
|-----------|------------|
| **UI Framework** | CustomTkinter (Fluent Design) |
| **Language** | Python 3.14 |
| **Speech Recognition** | Azure OpenAI Whisper API |
| **Translation & Annotation** | Azure OpenAI GPT-5.2-chat |
| **Audio Extraction** | yt-dlp + ffmpeg |
| **Document Generation** | python-docx |
| **Packaging** | PyInstaller + Inno Setup |

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GUI Layer (gui_fluent.py)                │
│         CustomTkinter + Fluent Design Components            │
├─────────────────────────────────────────────────────────────┤
│                     Processing Pipeline                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Audio     │  │  Whisper    │  │   GPT Translation   │  │
│  │  Extractor  │→ │ Transcriber │→ │   & Annotation      │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
├─────────────────────────────────────────────────────────────┤
│                    Output Layer                              │
│              Word Document Generator (python-docx)           │
└─────────────────────────────────────────────────────────────┘
```

## Key Features

### 1. Multi-Source Audio Input
- YouTube video extraction
- Bilibili video extraction
- Local audio/video files
- Microphone recording (planned)

### 2. AI-Powered Processing
- Speech-to-text with Whisper
- Intelligent translation
- Grammar point annotations
- Vocabulary highlighting with usage examples

### 3. Modern UI Design
- Fluent Design System (Dark Mode)
- Card-based selectable components
- Visual timeline for activity log
- Real-time progress tracking

### 4. Performance Optimizations
- **Smart Segment Merging**: Reduces API calls by merging short segments
- **Batch Processing**: 40 segments per batch (vs. original 10)
- **Parallel Processing**: 3 concurrent API threads
- **Retry Mechanism**: Automatic retry with exponential backoff

### 5. Standalone Deployment
- Single executable (no Python required)
- Bundled ffmpeg
- Windows installer with shortcuts

## File Structure

```
language-learner/
├── gui_fluent.py          # Main UI (Fluent Design)
├── audio_extractor.py     # Audio extraction module
├── transcriber.py         # Whisper API integration
├── translator.py          # GPT translation (optimized)
├── doc_generator.py       # Word document generation
├── requirements.txt       # Python dependencies
├── LanguageLearner.spec   # PyInstaller config
├── LanguageLearner.iss    # Inno Setup script
├── dist/
│   └── LanguageLearner.exe
└── installer/
    └── LanguageLearner_Setup_v1.0.0.exe
```

## Performance Metrics

| Metric | Before Optimization | After Optimization |
|--------|--------------------|--------------------|
| Segments per batch | 10 | 40 |
| API calls (753 segments) | ~76 | ~10 |
| Processing threads | 1 | 3 |
| Estimated time reduction | - | 60-70% |

## UI Evolution

1. **v0.1** - Basic Tkinter with native widgets
2. **v0.2** - Modern dark theme with custom components
3. **v1.0** - Fluent Design with CustomTkinter
   - Card-based selection (replacing radio buttons)
   - Timeline activity log
   - Smooth animations and hover effects

## Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| Chinese display in WSL | Packaged as Windows native app |
| Large audio files (>25MB) | Auto-compression with ffmpeg |
| Slow processing (many segments) | Parallel processing + segment merging |
| ffmpeg not in PATH | Auto-detection of common install paths |
| API rate limits | Exponential backoff retry mechanism |

## Output Sample

The generated Word document includes:
- Side-by-side original text and translation
- Grammar notes for each sentence
- Vocabulary list with meanings and usage examples
- Summary vocabulary table

## Future Enhancements

- [ ] Microphone recording support
- [ ] More language options
- [ ] Custom vocabulary highlighting
- [ ] Flashcard generation
- [ ] Progress saving and resume
- [ ] Cloud sync for learning history

## Credits

- **Developer**: Han Cao
- **AI Assistant**: Claude (Anthropic)
- **APIs**: Azure OpenAI (Whisper, GPT)
- **Open Source**: yt-dlp, ffmpeg, CustomTkinter

---

*Built with Vibe Coding - December 2024*
