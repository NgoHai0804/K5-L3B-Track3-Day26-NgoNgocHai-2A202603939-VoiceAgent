"""TTS miễn phí dùng Microsoft Edge TTS (``edge-tts``) — không cần API key.

Edge TTS trả về MP3; service này decode sang PCM 16-bit mono bằng PyAV rồi phát
thành ``TTSAudioRawFrame``. Có giọng tiếng Việt, ví dụ ``vi-VN-HoaiMyNeural``
(nữ) và ``vi-VN-NamMinhNeural`` (nam).

Chỉ dùng khi ``TTS_PROVIDER=edge``. Cần ``edge-tts`` và ``av`` (PyAV).
"""

from __future__ import annotations

import asyncio
import io
from collections.abc import AsyncGenerator
from dataclasses import dataclass, field

from loguru import logger
from pipecat.frames.frames import ErrorFrame, Frame, TTSAudioRawFrame
from pipecat.services.settings import TTSSettings
from pipecat.services.tts_service import TTSService
from pipecat.utils.types import NOT_GIVEN, NotGiven

SAMPLE_RATE = 24000
DEFAULT_VOICE = "vi-VN-HoaiMyNeural"


@dataclass
class EdgeTTSSettings(TTSSettings):
    """Settings cho Edge TTS (thêm ``speed``)."""

    speed: float | None | NotGiven = field(default_factory=lambda: NOT_GIVEN)


def _decode_mp3_to_pcm(mp3: bytes, rate: int) -> bytes:
    """Decode MP3 bytes -> PCM 16-bit mono tại ``rate``."""
    import av

    container = av.open(io.BytesIO(mp3))
    resampler = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=rate)
    pcm = bytearray()
    for frame in container.decode(audio=0):
        for resampled in resampler.resample(frame):
            pcm += resampled.to_ndarray().tobytes()
    for resampled in resampler.resample(None):
        pcm += resampled.to_ndarray().tobytes()
    return bytes(pcm)


async def _edge_tts_mp3(text: str, voice: str, rate: str) -> bytes:
    """Sinh MP3 bằng Microsoft Edge TTS (miễn phí)."""
    import edge_tts

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    mp3 = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            mp3 += chunk["data"]
    if not mp3:
        raise RuntimeError("edge-tts không trả về audio")
    return bytes(mp3)


async def _gtts_mp3(text: str) -> bytes:
    """Sinh MP3 bằng Google TTS (miễn phí, dự phòng khi edge-tts lỗi)."""
    from gtts import gTTS

    def _synth() -> bytes:
        buf = io.BytesIO()
        gTTS(text, lang="vi").write_to_fp(buf)
        return buf.getvalue()

    data = await asyncio.to_thread(_synth)
    if not data:
        raise RuntimeError("gTTS không trả về audio")
    return data


async def _synthesize_mp3(text: str, voice: str, rate: str) -> bytes:
    """Thử edge-tts vài lần; nếu vẫn lỗi thì dùng gTTS dự phòng."""
    last: Exception | None = None
    for attempt in range(3):
        try:
            return await _edge_tts_mp3(text, voice, rate)
        except Exception as exc:  # noqa: BLE001
            last = exc
            logger.warning(f"Edge TTS lỗi (lần {attempt + 1}/3): {exc}")
            await asyncio.sleep(0.5 * (attempt + 1))
    logger.warning(f"Edge TTS thất bại, dùng gTTS dự phòng. Lỗi cuối: {last}")
    return await _gtts_mp3(text)


class EdgeTTSService(TTSService):
    """Text-to-speech miễn phí qua Microsoft Edge (``edge-tts``)."""

    Settings = EdgeTTSSettings
    _settings: EdgeTTSSettings

    def __init__(
        self,
        *,
        voice: str = DEFAULT_VOICE,
        sample_rate: int | None = None,
        settings: Settings | None = None,
        **kwargs,
    ):
        self._out_rate = sample_rate or SAMPLE_RATE
        voice = (voice or "").strip()
        if "-" not in voice:  # "marin"/"cedar"... là giọng OpenAI, không phải edge
            logger.warning(f"Edge TTS: voice {voice!r} không phải giọng edge, dùng {DEFAULT_VOICE}")
            voice = DEFAULT_VOICE

        default_settings = self.Settings(model="edge-tts", voice=voice, language="vi", speed=1.0)
        if settings is not None:
            default_settings.apply_update(settings)

        super().__init__(
            pause_frame_processing=True,
            push_start_frame=True,
            push_stop_frames=True,
            sample_rate=self._out_rate,
            settings=default_settings,
            **kwargs,
        )

    def can_generate_metrics(self) -> bool:
        """Edge TTS hỗ trợ đo TTFB."""
        return True

    def _rate_str(self) -> str:
        speed = self._settings.speed
        if not isinstance(speed, (int, float)) or speed <= 0:
            return "+0%"
        return f"{int(round((speed - 1.0) * 100)):+d}%"

    async def run_tts(self, text: str, context_id: str) -> AsyncGenerator[Frame, None]:
        """Tổng hợp ``text`` thành audio và yield các frame PCM."""
        if not text.strip():
            return
        voice = self._settings.voice or DEFAULT_VOICE
        try:
            mp3 = await _synthesize_mp3(text, voice, self._rate_str())
            await self.stop_ttfb_metrics()
            pcm = await asyncio.to_thread(_decode_mp3_to_pcm, mp3, self._out_rate)
        except Exception as exc:  # noqa: BLE001
            yield ErrorFrame(error=f"TTS lỗi: {exc}")
            return

        step = int(self._out_rate * 0.02) * 2  # ~20ms mono s16
        for i in range(0, len(pcm), step):
            yield TTSAudioRawFrame(pcm[i : i + step], self._out_rate, 1, context_id=context_id)
