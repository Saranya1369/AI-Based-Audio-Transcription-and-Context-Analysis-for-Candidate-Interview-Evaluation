import os
import speech_recognition as sr
from pydub import AudioSegment
from config import Config

# Configure ffmpeg paths
ffmpeg_path = Config.FFMPEG_PATH
if ffmpeg_path:
    os.environ['PATH'] += os.pathsep + ffmpeg_path
    AudioSegment.converter = os.path.join(ffmpeg_path, "ffmpeg.exe")
    AudioSegment.ffprobe = os.path.join(ffmpeg_path, "ffprobe.exe")
# If FFMPEG_PATH is empty, pydub will use ffmpeg from system PATH

def process_audio_file(filepath):
    """
    Process audio file and return transcript
    """
    # Convert to WAV if needed
    if not filepath.lower().endswith('.wav'):
        try:
            audio = AudioSegment.from_file(filepath)
            wav_path = filepath.rsplit('.', 1)[0] + '.wav'
            audio.export(wav_path, format='wav')
            filepath = wav_path
        except Exception as e:
            return f"Error converting audio file: {str(e)}. Please ensure ffmpeg is installed."

    # Check audio duration
    audio = AudioSegment.from_wav(filepath)
    duration_ms = len(audio)
    duration_min = duration_ms / (1000 * 60)
    
    if duration_min > 1:
        # Split long audio into 1-minute chunks
        return process_long_audio(filepath, duration_ms)
    else:
        # Process short audio normally
        return process_short_audio(filepath)

def process_short_audio(filepath):
    """
    Process audio files under 1 minute
    """
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(filepath) as source:
            audio_data = recognizer.record(source)
        transcript = recognizer.recognize_google(audio_data)
        return transcript
    except Exception as e:
        return f"Error processing audio: {str(e)}"

def process_long_audio(filepath, duration_ms):
    """
    Process long audio files by splitting into chunks
    """
    audio = AudioSegment.from_wav(filepath)
    chunk_length_ms = 60 * 1000  # 1 minute chunks
    chunks = []
    
    for i in range(0, duration_ms, chunk_length_ms):
        chunk = audio[i:i + chunk_length_ms]
        chunks.append(chunk)
    
    full_transcript = ""
    recognizer = sr.Recognizer()
    
    for i, chunk in enumerate(chunks):
        try:
            # Export chunk to temporary file
            chunk_path = f"{filepath}_chunk_{i}.wav"
            chunk.export(chunk_path, format='wav')
            
            with sr.AudioFile(chunk_path) as source:
                audio_data = recognizer.record(source)
            transcript_chunk = recognizer.recognize_google(audio_data)
            full_transcript += f"[Chunk {i+1}] {transcript_chunk} "
            
            # Clean up chunk file
            os.remove(chunk_path)
            
        except Exception as e:
            full_transcript += f"[Chunk {i+1} Error: {str(e)}] "
    
    return full_transcript.strip()

def save_transcript(candidate_id, transcript):
    """
    Save transcript to file
    """
    transcripts_dir = Config.TRANSCRIPTS_FOLDER
    os.makedirs(transcripts_dir, exist_ok=True)
    transcript_path = os.path.join(transcripts_dir, f"transcript_{candidate_id}.txt")

    with open(transcript_path, 'w', encoding='utf-8') as f:
        f.write(transcript)

    return transcript_path