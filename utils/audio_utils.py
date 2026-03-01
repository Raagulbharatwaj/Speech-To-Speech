import os
from pydub import AudioSegment
import static_ffmpeg

# Ensure ffmpeg is available for pydub
ffmpeg_exe = static_ffmpeg.get_ffmpeg_exe()
AudioSegment.converter = ffmpeg_exe

def validate_audio(file_path):
    """
    Validates if the file is a supported audio format.
    """
    supported_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
    ext = os.path.splitext(file_path)[1].lower()
    return ext in supported_extensions

def convert_to_wav(input_path, output_path, sample_rate=16000):
    """
    Converts input audio to WAV format with specified sample rate and mono channel.
    Required for Sarvam STT.
    """
    try:
        audio = AudioSegment.from_file(input_path)
        audio = audio.set_frame_rate(sample_rate).set_channels(1)
        audio.export(output_path, format="wav")
        return True
    except Exception as e:
        print(f"Error converting audio: {e}")
        return False

def get_audio_duration(file_path):
    """
    Returns the duration of the audio file in seconds.
    """
    try:
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0
    except Exception as e:
        print(f"Error getting duration: {e}")
        return 0
