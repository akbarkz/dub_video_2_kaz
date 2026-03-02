#!/bin/bash

VIDEO_PATH="$1"

# Check if path was provided
if [ -z "$VIDEO_PATH" ]; then
    echo "Error: Please provide the absolute path to the video file."
    echo "Usage: ./pipeline.sh /path/to/video.mp4"
    exit 1
fi

# Check if the file actually exists
if [ ! -f "$VIDEO_PATH" ]; then
    echo "Error: File not found at $VIDEO_PATH"
    exit 1
fi

# Remove 'separated' folder before running Demucs
if [ -d "separated" ]; then
    echo "Cleaning up old 'separated' directory..."
    rm -rf separated
fi

echo "Step 1: Separating Audio (Vocals vs Background)..."
demucs -d cuda "$VIDEO_PATH" -o separated/

# Extract filename without extension to find the output folder
FILENAME=$(basename "$VIDEO_PATH")
FILENAME_NO_EXT="${FILENAME%.*}"
VOCALS_PATH="separated/htdemucs/$FILENAME_NO_EXT/vocals.wav"
BACKGROUND_PATH="separated/htdemucs/$FILENAME_NO_EXT/other.wav"

echo "Step 2: Diarization & Transcription (WhisperX)..."
# Force the backend to avoid the TorchCodec crash
export TORCHAUDIO_BACKEND="ffmpeg"
whisperx "$VOCALS_PATH" \
    --model medium \
    --align_model WAV2VEC2_ASR_LARGE_LV60K_960H \
    --batch_size 1 \
    --diarize \
    --language en \
    --min_speakers 1 \
    --max_speakers 2 \
    --vad_onset 0.6 \
    --vad_offset 0.4 \
    --chunk_size 20 \
    --no_speech_threshold 0.6 \
    --output_format json \
    --output_dir .

#remove redundant 'words' and 'word_segments' fields from JSON
echo "Cleaning JSON output..."
python clean_vocals_json.py

echo "SUCCESS: Pipeline finished!"