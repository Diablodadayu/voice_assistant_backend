from fastapi import UploadFile, File
import wave
from vosk import Model, KaldiRecognizer

import json
import os
from app.asr.formatter import convert_to_wav
from app.config import *

# -----------------------------
# 1. Load Vosk Model
# -----------------------------
model = Model(VOSK_MODEL_PATH)

async def transcribe_audio(file: UploadFile = File(...)):
    # Save the uploaded file
    input_path = "temp_input"
    output_path = "temp.wav"

    with open(input_path, "wb") as f:
        f.write(await file.read())

    # Convert to WAV
    convert_to_wav(input_path, output_path)

    # Run Vosk
    wf = wave.open(output_path, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())

    text_result = ""

    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break

        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text_result += " " + result.get("text", "")
        else:
            partial = json.loads(rec.PartialResult())

    # Final result
    final_result = json.loads(rec.FinalResult())
    text_result += " " + final_result.get("text", "")

    # Cleanup
    wf.close()
    os.remove(input_path)
    os.remove(output_path)

    text = text_result.strip()


    return text