import argparse
import os
import sys
import shutil
import warnings
import torch
import stat

# Suppress warnings
warnings.filterwarnings("ignore")

try:
    import stable_whisper
except ImportError:
    print("Error: 'stable-ts' library not found. Please install requirements first.")
    sys.exit(1)

def check_ffmpeg():
    """Check if ffmpeg is installed and available in PATH."""
    # Check for local ffmpeg_bin folder relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    local_ffmpeg = os.path.join(script_dir, "ffmpeg_bin")
    if os.path.exists(local_ffmpeg):
        os.environ["PATH"] = local_ffmpeg + os.pathsep + os.environ["PATH"]

    if not shutil.which("ffmpeg"):
        print("Error: 'ffmpeg' not found. Please follow the instructions to install ffmpeg.")
        sys.exit(1)

def format_timestamp(seconds):
    """Converts seconds to SRT timestamp format HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def generate_srt(result, output_path, max_chars=42, max_lines=2):
    """
    Generates an SRT file from the alignment result with strict constraints:
    - Max 2 lines per subtitle
    - Max characters per line ~42 (soft limit)
    - No overlapping timings
    - Time-synced to audio
    """
    
    # Use stable-ts built-in splitting for better accuracy
    # Split segments that are too long
    # max_chars=84 (approx 2 lines of 42 chars)
    # max_words=None (let duration guide)
    result = result.split_by_length(max_chars=max_chars * max_lines, max_words=None)
    
    # Further refinement: standard SRT export with specific formatting options
    # We use segment_level=True to treat grouped words as subtitles
    # Ensure no empty segments
    segments = [s for s in result.segments if s.text.strip()]
    
    with open(output_path, 'w', encoding='utf-8') as f:
        count = 1
        for i, seg in enumerate(segments):
            start = seg.start
            end = seg.end
            text = seg.text.strip()
            
            # Additional safety: if previous end > current start, fix overlap
            if i > 0:
                prev_end = segments[i-1].end
                if prev_end > start:
                   start = prev_end  # Shift start to avoid overlap (or adjust prev_end)
            
            # Simple line breaking if text is too long for one line
            # This is a basic approach; stable-ts split_by_length handles most cases
            if len(text) > max_chars and '\n' not in text:
                 # Try to split at space near middle
                 mid = len(text) // 2
                 split_idx = text.find(' ', mid)
                 if split_idx != -1:
                     text = text[:split_idx] + '\n' + text[split_idx+1:]
            
            # Ensure max 2 lines
            lines = text.split('\n')
            if len(lines) > max_lines:
                # Force join if too many lines (should rely on split_by_length ideally)
                text = ' '.join(lines)
            
            f.write(f"{count}\n")
            f.write(f"{format_timestamp(start)} --> {format_timestamp(end)}\n")
            f.write(f"{text}\n\n")
            count += 1
            
    print(f"SRT file saved to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Audio-Text Alignment Engine")
    parser.add_argument("audio_path", help="Path to the audio file")
    parser.add_argument("text_path", help="Path to the transcript text file")
    parser.add_argument("output_path", help="Path to save the output SRT file")
    parser.add_argument("--model", default="base", help="Whisper model to use (tiny, base, small, medium, large)")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu", help="Device to use (cuda/cpu)")
    
    args = parser.parse_args()
    
    check_ffmpeg()
    
    if not os.path.exists(args.audio_path):
        print(f"Error: Audio file not found: {args.audio_path}")
        return
        
    if not os.path.exists(args.text_path):
        print(f"Error: Text file not found: {args.text_path}")
        return

    print(f"Loading model '{args.model}' on {args.device}...")
    try:
        model = stable_whisper.load_model(args.model, device=args.device)
    except Exception as e:
        print(f"Error loading model: {e}")
        return
    
    print("Aligning audio and text...")
    # Load text content
    with open(args.text_path, 'r', encoding='utf-8') as f:
        text_content = f.read()

    try:
        # Align
        # regroup=True enables improved segmentation based on punctuation and gaps
        # suppress_silence=True removes silent parts
        result = model.align(args.audio_path, text_content, language='en', regroup=True, suppress_silence=True)
        
        # Post-process and save
        # We handle SRT generation ourselves to ensure strict compliance with user requests
        generate_srt(result, args.output_path)
        
    except Exception as e:
        print(f"Error during alignment: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
