from typing import Optional
import base64
import tempfile
import os

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_active_user
from app.database import get_db
from app.config import get_settings
from app.schemas import STTRequest, STTResponse

router = APIRouter()

# Lazy load Vosk model
_vosk_model = None
_vosk_recognizer = None


def get_vosk_model():
    global _vosk_model, _vosk_recognizer
    if _vosk_model is None:
        try:
            from vosk import Model, KaldiRecognizer
            settings = get_settings()
            if os.path.exists(settings.vosk_model_path):
                _vosk_model = Model(settings.vosk_model_path)
                _vosk_recognizer = KaldiRecognizer(_vosk_model, 16000)
            else:
                return None, None
        except Exception as e:
            print(f"Vosk model load error: {e}")
            return None, None
    return _vosk_model, _vosk_recognizer


@router.post("/transcribe", response_model=STTResponse)
async def transcribe_audio(
    request: STTRequest,
    current_user = Depends(get_current_active_user)
):
    """Transcribe base64 encoded audio using Vosk (offline STT)"""
    model, recognizer = get_vosk_model()
    if not model:
        raise HTTPException(status_code=503, detail="Modelo STT no disponible. Instale vosk-model-es")

    try:
        # Decode base64 audio
        audio_data = base64.b64decode(request.audio_base64)

        # Save to temp file (Vosk needs WAV 16kHz mono)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        # Transcribe
        import wave
        import json

        wf = wave.open(tmp_path, "rb")
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
            wf.close()
            os.unlink(tmp_path)
            raise HTTPException(status_code=400, detail="Audio debe ser WAV 16kHz mono 16-bit")

        recognizer.Reset()
        results = []
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if recognizer.AcceptWaveform(data):
                res = json.loads(recognizer.Result())
                results.append(res.get("text", ""))

        final_res = json.loads(recognizer.FinalResult())
        results.append(final_res.get("text", ""))

        wf.close()
        os.unlink(tmp_path)

        full_text = " ".join(filter(None, results))
        confidence = 0.9  # Vosk doesn't provide per-word confidence easily

        return STTResponse(text=full_text, confidence=confidence, language=request.language)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en transcripción: {str(e)}")


@router.post("/transcribe/file", response_model=STTResponse)
async def transcribe_audio_file(
    file: UploadFile = File(...),
    language: str = Form("es"),
    current_user = Depends(get_current_active_user)
):
    """Transcribe uploaded audio file (WAV 16kHz mono)"""
    model, recognizer = get_vosk_model()
    if not model:
        raise HTTPException(status_code=503, detail="Modelo STT no disponible. Instale vosk-model-es")

    if not file.filename.endswith(".wav"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos WAV")

    try:
        audio_data = await file.read()

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        import wave
        import json

        wf = wave.open(tmp_path, "rb")
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
            wf.close()
            os.unlink(tmp_path)
            raise HTTPException(status_code=400, detail="Audio debe ser WAV 16kHz mono 16-bit")

        recognizer.Reset()
        results = []
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if recognizer.AcceptWaveform(data):
                res = json.loads(recognizer.Result())
                results.append(res.get("text", ""))

        final_res = json.loads(recognizer.FinalResult())
        results.append(final_res.get("text", ""))

        wf.close()
        os.unlink(tmp_path)

        full_text = " ".join(filter(None, results))
        confidence = 0.9

        return STTResponse(text=full_text, confidence=confidence, language=language)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en transcripción: {str(e)}")