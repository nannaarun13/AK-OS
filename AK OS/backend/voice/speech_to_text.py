import os
import time
import logging
import threading
from typing import Dict, List, Optional, Any, Union, Generator

# Configure logging for AK OS Speech-To-Text
logger = logging.getLogger("AKOS.SpeechToText")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] STT: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

WhisperModel = None
WHISPER_AVAILABLE = False


class SpeechToText:
    """
    Production-grade Speech-To-Text engine for AK OS using Faster Whisper.
    Supports CUDA/CPU auto-detection, lazy loading, multi-threading safety,
    and multiple Indian regional languages (Telugu, Hindi, English).
    """

    SUPPORTED_MODELS = ["tiny", "base", "small", "medium", "large-v3"]
    SUPPORTED_LANGUAGES = {
        "english": "en",
        "telugu": "te",
        "hindi": "hi",
        "auto": None
    }

    def __init__(self):
        self.model_name = "base"
        self.model = None
        self.device = "cpu"
        self.compute_type = "int8"
        self._lock = threading.RLock()
        self._is_loaded = False
        self.total_transcriptions = 0
        self.total_errors = 0

    def _detect_best_device(self) -> tuple[str, str]:
        device = "cpu"
        compute_type = "int8"
        try:
            import torch
            if torch.cuda.is_available():
                device = "cuda"
                compute_type = "float16"
                logger.info("CUDA detected. Hardware acceleration enabled.")
            else:
                logger.info("CUDA unavailable. Using CPU.")
        except Exception:
            logger.info("PyTorch not installed. Using CPU.")
        return device, compute_type

    def load_model(self, model_name: Optional[str] = None) -> bool:
        global WhisperModel, WHISPER_AVAILABLE
        if self._is_loaded:
            return True
        try:
            from faster_whisper import WhisperModel as FWModel
            WhisperModel = FWModel
            WHISPER_AVAILABLE = True
        except ImportError:
            logger.error("Faster Whisper not installed. Please run: pip install faster-whisper")
            return False
        if model_name and model_name in self.SUPPORTED_MODELS:
            self.model_name = model_name
        self.device, self.compute_type = self._detect_best_device()
        try:
            self.model = WhisperModel(self.model_name, device=self.device, compute_type=self.compute_type)
            self._is_loaded = True
            logger.info(f"Model '{self.model_name}' loaded on {self.device} ({self.compute_type}).")
            return True
        except Exception as e:
            logger.error(f"Model loading failed: {e}", exc_info=True)
            return False

    def reload_model(self) -> bool:
        with self._lock:
            self._is_loaded = False
            self.model = None
            return self.load_model(self.model_name)

    def change_model(self, new_model: str) -> bool:
        if new_model not in self.SUPPORTED_MODELS:
            logger.error(f"Unsupported model: {new_model}")
            return False
        with self._lock:
            self.model_name = new_model
            self._is_loaded = False
            self.model = None
            return self.load_model(new_model)

    def transcribe(self, audio_file: str, language: Optional[str] = "auto") -> Dict[str, Any]:
        start_time = time.time()
        if not self._is_loaded:
            if not self.load_model():
                return {"text": "Whisper model not available.", "error": True}
        if not os.path.exists(audio_file):
            err_msg = f"Audio file not found: {audio_file}"
            logger.error(err_msg)
            return {"text": err_msg, "error": True}
        target_lang = self.SUPPORTED_LANGUAGES.get(language.lower(), None) if language else None
        with self._lock:
            try:
                segments, info = self.model.transcribe(
                    audio_file,
                    language=target_lang,
                    vad_filter=True,
                    vad_parameters=dict(min_silence_duration_ms=500)
                )
                text_parts, segment_data = [], []
                for seg in segments:
                    text_parts.append(seg.text.strip())
                    segment_data.append({
                        "start": seg.start,
                        "end": seg.end,
                        "text": seg.text.strip(),
                        "confidence": getattr(seg, 'avg_logprob', 0.0)
                    })
                full_text = " ".join(text_parts).strip()
                processing_time = round(time.time() - start_time, 2)
                self.total_transcriptions += 1
                return {
                    "text": full_text,
                    "language": info.language,
                    "language_confidence": info.language_probability,
                    "duration": info.duration,
                    "segments": segment_data,
                    "processing_time": processing_time,
                    "error": False
                }
            except Exception as e:
                self.total_errors += 1
                logger.error(f"Transcription Error: {str(e)}", exc_info=True)
                return {"text": f"Speech To Text Error: {str(e)}", "error": True}

    def transcribe_stream(self, audio_file: str, language: Optional[str] = "auto") -> Generator[Dict[str, Any], None, None]:
        if not self._is_loaded:
            self.load_model()
        target_lang = self.SUPPORTED_LANGUAGES.get(language.lower(), None) if language else None
        with self._lock:
            try:
                segments, info = self.model.transcribe(audio_file, language=target_lang, vad_filter=True)
                for seg in segments:
                    yield {
                        "start": seg.start,
                        "end": seg.end,
                        "text": seg.text.strip(),
                        "language": info.language
                    }
            except Exception as e:
                logger.error(f"Stream Transcription Error: {str(e)}")
                yield {"text": "", "error": str(e)}

    def transcribe_realtime(self, audio_chunk_path: str) -> str:
        try:
            res = self.transcribe(audio_chunk_path)
            return res.get("text", "")
        except Exception as e:
            logger.error(f"Realtime error: {e}")
            return ""

    def batch_transcribe(self, audio_files: List[str], language: Optional[str] = "auto") -> Dict[str, Dict[str, Any]]:
        results = {}
        for file in audio_files:
            logger.info(f"Batch processing: {file}")
            results[file] = self.transcribe(file, language)
        return results

    def detect_language_confidence(self, audio_file: str) -> Dict[str, Union[str, float]]:
        if not self._is_loaded:
            if not self.load_model():
                return {"language": "unknown", "confidence": 0.0}
        if not os.path.exists(audio_file):
            return {"language": "unknown", "confidence": 0.0}
        with self._lock:
            try:
                _, info = self.model.transcribe(audio_file)
                return {
                    "language": getattr(info, "language", "unknown"),
                    "confidence": getattr(info, "language_probability", 0.0)
                }
            except Exception as e:
                logger.error(f"Language Detection Error: {e}")
                return {"language": "unknown", "confidence": 0.0}

    def detect_language(self, audio_file: str) -> str:
        return self.detect_language_confidence(audio_file).get("language", "unknown")

    def is_loaded(self) -> bool:
        return self._is_loaded and self.model is not None

    def model_info(self) -> Dict[str, str]:
        return {
            "model_name": self.model_name,
            "device": self.device,
            "compute_type": self.compute_type
        }

    def health(self) -> Dict[str, Any]:
        return {
            "service": "speech_to_text",
            "model": self.model_name,
            "loaded": self.is_loaded(),
            "device": self.device,
            "compute_type": self.compute_type,
            "total_transcriptions": self.total_transcriptions,
            "total_errors": self.total_errors,
            "status": "healthy" if self.is_loaded() else "standby"
        }

    def service_shutdown(self) -> bool:
        with self._lock:
            try:
                self.model = None
                self._is_loaded = False
                logger.info("SpeechToText service shutdown completed.")
                return True
            except Exception as e:
                logger.error(f"Service shutdown error: {e}")
                return False


from core.lazy import LazyProxy
stt = LazyProxy(SpeechToText)


def transcribe(audio_file: str) -> str:
    result = stt.transcribe(audio_file)
    return result.get("text", "")

def transcribe_stream(
    audio_file: str,
    language: str = "auto"
) -> Generator[Dict[str, Any], None, None]:

    return stt.transcribe_stream(
        audio_file,
        language
    )

def detect_language(audio_file: str) -> str:
    return stt.detect_language(audio_file)

def health() -> Dict[str, Any]:
    return stt.health()

def load_model(model_name: Optional[str] = None) -> bool:
    return stt.load_model(model_name)

def reload_model() -> bool:
    return stt.reload_model()

def service_shutdown() -> bool:

    return stt.service_shutdown()

def change_model(
    model_name: str
) -> bool:

    return stt.change_model(
        model_name
    )
    
