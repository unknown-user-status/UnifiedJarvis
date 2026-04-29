"""
Audio Pipeline for UnifiedJarvis

Handles real-time audio processing from Jarvis-MK37,
integrated into the OpenJarvis framework.
"""

import asyncio
import numpy as np
from typing import Optional, Callable, AsyncGenerator
from dataclasses import dataclass

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False

from ..config import get_config


@dataclass
class AudioConfig:
    """Configuration for audio processing"""
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    dtype: str = "float32"
    input_device: Optional[str] = None
    output_device: Optional[str] = None


class AudioPipeline:
    """
    Real-time audio processing pipeline from Jarvis-MK37.
    
    Handles microphone input, audio processing, and speaker output
    with ultra-low latency suitable for voice interaction.
    """
    
    def __init__(self, config: Optional[AudioConfig] = None):
        if not SOUNDDEVICE_AVAILABLE:
            raise ImportError(
                "sounddevice package is required. "
                "Install with: pip install sounddevice"
            )
        
        self.config = config or AudioConfig()
        self._recording = False
        self._playing = False
        self._audio_callback: Optional[Callable] = None
        
        # Load configuration from unified config
        unified_config = get_config()
        if unified_config.voice.enabled:
            self.config.sample_rate = unified_config.voice.sample_rate
            self.config.channels = unified_config.voice.channels
            self.config.chunk_size = unified_config.voice.chunk_size
            if unified_config.voice.input_device:
                self.config.input_device = unified_config.voice.input_device
            if unified_config.voice.output_device:
                self.config.output_device = unified_config.voice.output_device
    
    def list_devices(self) -> dict:
        """List available audio devices"""
        devices = sd.query_devices()
        return {
            "input": [d for d in devices if d['max_input_channels'] > 0],
            "output": [d for d in devices if d['max_output_channels'] > 0],
        }
    
    async def start_recording(
        self, 
        callback: Optional[Callable[[np.ndarray], None]] = None
    ) -> None:
        """Start recording audio from microphone"""
        if self._recording:
            raise RuntimeError("Already recording")
        
        self._audio_callback = callback
        self._recording = True
        
        def audio_callback(indata, frames, time, status):
            if status:
                print(f"Audio status: {status}")
            if self._audio_callback:
                self._audio_callback(indata.copy())
        
        try:
            self.stream = sd.InputStream(
                samplerate=self.config.sample_rate,
                channels=self.config.channels,
                dtype=self.config.dtype,
                blocksize=self.config.chunk_size,
                device=self.config.input_device,
                callback=audio_callback
            )
            self.stream.start()
        except Exception as e:
            self._recording = False
            raise RuntimeError(f"Failed to start recording: {e}")
    
    async def stop_recording(self) -> None:
        """Stop recording audio"""
        if not self._recording:
            return
        
        if hasattr(self, 'stream'):
            self.stream.stop()
            self.stream.close()
        
        self._recording = False
        self._audio_callback = None
    
    def is_recording(self) -> bool:
        """Check if currently recording"""
        return self._recording
    
    async def play_audio(self, audio_data: np.ndarray) -> None:
        """Play audio through speakers"""
        if self._playing:
            await self.stop_playing()
        
        self._playing = True
        
        try:
            sd.play(
                audio_data,
                samplerate=self.config.sample_rate,
                device=self.config.output_device
            )
            sd.wait()  # Wait for audio to finish playing
        except Exception as e:
            print(f"Failed to play audio: {e}")
        finally:
            self._playing = False
    
    async def stop_playing(self) -> None:
        """Stop playing audio"""
        sd.stop()
        self._playing = False
    
    def is_playing(self) -> bool:
        """Check if currently playing"""
        return self._playing
    
    async def record_chunk(
        self, 
        duration: float = 1.0
    ) -> np.ndarray:
        """Record a single chunk of audio"""
        recording = sd.rec(
            int(duration * self.config.sample_rate),
            samplerate=self.config.sample_rate,
            channels=self.config.channels,
            dtype=self.config.dtype,
            device=self.config.input_device
        )
        sd.wait()
        return recording
    
    async def audio_generator(
        self, 
        duration: float = 1.0
    ) -> AsyncGenerator[np.ndarray, None]:
        """Generate audio chunks continuously"""
        while self._recording:
            chunk = await self.record_chunk(duration)
            yield chunk
            await asyncio.sleep(0.01)  # Small delay to prevent CPU overload
    
    def get_audio_level(self, audio_data: np.ndarray) -> float:
        """Calculate audio level (RMS) for VAD"""
        if len(audio_data) == 0:
            return 0.0
        
        rms = np.sqrt(np.mean(audio_data ** 2))
        return float(rms)
    
    def is_silence(
        self, 
        audio_data: np.ndarray, 
        threshold: float = 0.01
    ) -> bool:
        """Check if audio is below silence threshold"""
        level = self.get_audio_level(audio_data)
        return level < threshold
    
    def detect_voice_activity(
        self, 
        audio_data: np.ndarray,
        threshold: float = 0.018
    ) -> bool:
        """
        Detect voice activity in audio chunk.
        Returns True if voice is detected above threshold.
        """
        return not self.is_silence(audio_data, threshold)


class VoiceActivityDetector:
    """
    Voice Activity Detection (VAD) for always-on voice mode.
    
    From Jarvis-MK37 - detects when user starts/stops speaking
    to enable hands-free voice interaction.
    """
    
    def __init__(self, threshold: float = 0.018, silence_duration: float = 1.2):
        self.threshold = threshold
        self.silence_duration = silence_duration
        self._speaking = False
        self._silence_start = None
        self._audio_pipeline = AudioPipeline()
    
    async def process_audio_chunk(
        self, 
        audio_data: np.ndarray
    ) -> bool:
        """
        Process audio chunk and detect voice activity.
        Returns True when speech segment ends.
        """
        import time
        
        has_voice = self._audio_pipeline.detect_voice_activity(
            audio_data, 
            self.threshold
        )
        
        if has_voice:
            self._speaking = True
            self._silence_start = None
            return False
        elif self._speaking:
            # User was speaking, now silent
            if self._silence_start is None:
                self._silence_start = time.time()
            elif time.time() - self._silence_start >= self.silence_duration:
                # Silence duration exceeded, speech segment ended
                self._speaking = False
                self._silence_start = None
                return True
        
        return False
    
    def reset(self) -> None:
        """Reset VAD state"""
        self._speaking = False
        self._silence_start = None
    
    def is_speaking(self) -> bool:
        """Check if currently detecting speech"""
        return self._speaking
    
    def calibrate_threshold(self, audio_samples: list) -> float:
        """
        Auto-calibrate threshold based on ambient noise.
        From Jarvis-MK37 - adjusts detection threshold based on environment.
        """
        if not audio_samples:
            return self.threshold
        
        noise_levels = [
            self._audio_pipeline.get_audio_level(sample)
            for sample in audio_samples
        ]
        
        avg_noise = np.mean(noise_levels)
        max_noise = np.max(noise_levels)
        
        # Set threshold slightly above average noise level
        new_threshold = avg_noise + (max_noise - avg_noise) * 0.3
        
        # Ensure threshold is within reasonable bounds
        new_threshold = max(0.01, min(new_threshold, 0.1))
        
        self.threshold = new_threshold
        return new_threshold


def is_available() -> bool:
    """Check if audio pipeline is available"""
    return SOUNDDEVICE_AVAILABLE


def create_pipeline(**kwargs) -> AudioPipeline:
    """Factory function to create audio pipeline"""
    config = AudioConfig(**kwargs)
    return AudioPipeline(config)
