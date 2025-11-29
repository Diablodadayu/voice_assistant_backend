# -----------------------------
# 2. Helpers: Convert audio → WAV PCM 16k mono
# -----------------------------
import subprocess

def convert_to_wav(input_path, output_path):
    """
    Convert input audio (any format) to 16kHz mono PCM WAV using ffmpeg.
    """
    command = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-f", "wav",
        output_path,
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)