# Audio-Text Alignment Engine

This tool generates perfectly time-synced SRT subtitles by aligning an audio file with its transcript using `stable-ts` (based on OpenAI Whisper).

## Features
- **Frame-Accurate Timing**: Uses `stable-ts` for high-precision alignment.
- **Strict Formatting**: 
  - Max 2 lines per subtitle.
  - No overlapping timestamps.
  - Smart line splitting (approx. 42 chars/line).
- **Music Handling**: Aligns only the provided text, naturally skipping instrumental sections.

## Installation

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Install FFMPEG**:
   - **(Completed)** FFMPEG has been installed locally in `ffmpeg_bin`. The included scripts will automatically use it.


## Usage

You can run the aligner from the command line:

```bash
python aligner.py <audio_file> <transcript_file> <output_srt>
```

### Arguments
- `audio_path`: Path to the input audio file (mp3, wav, m4a, etc.)
- `text_path`: Path to the text file containing the lyrics/transcript.
- `output_path`: Path where the SRT file will be saved.
- `--model`: (Optional) Whisper model to use. Default is `base`. Options: `tiny`, `base`, `small`, `medium`, `large`.
- `--device`: (Optional) `cuda` for GPU or `cpu`. Default: auto-detect.

### Example

```bash
python aligner.py song.mp3 lyrics.txt output.srt --model small
```

Or use the provided batch script (Windows):

```bat
run_aligner.bat song.mp3 lyrics.txt output.srt
```

## Input Requirements
- **Audio**: Clear audio file.
- **Text**: Plain text file with the lyrics/transcript. The text should be in the correct order. formatting (newlines) in the text file will be respected where possible but the engine may regroup words for better timing.
