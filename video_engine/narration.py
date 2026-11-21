"""
EduGenius AI - Text-to-Speech & Narration Synthesis Engine
Supports multilingual narration (English, Hindi, Telugu) using gTTS with
automatic fallback to synthetic educational acoustic waveforms when offline.
"""

from pathlib import Path
import math
import struct
import wave


class NarrationEngine:
    """Produces synchronized educational voice audio for video scenes."""

    @staticmethod
    def generate_narration(text: str, language: str = "en", output_path: str | Path = None) -> dict:
        """
        Synthesize audio narration from text.
        Returns:
            {
                "audio_path": Path,
                "duration_seconds": float,
                "engine": str
            }
        """
        if output_path is None:
            output_path = Path("temp_narration.wav")
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Estimate reading duration based on average human speech rate (~135 words/min = 2.25 words/sec)
        words = text.split()
        estimated_duration = max(3.5, len(words) / 2.2)

        # 1. Attempt gTTS if network is reachable
        try:
            from gtts import gTTS
            lang_code = language.lower()
            if lang_code not in ["en", "hi", "te", "es", "fr"]:
                lang_code = "en"

            mp3_path = output_path.with_suffix(".mp3")
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(str(mp3_path))

            # Verify file size
            if mp3_path.exists() and mp3_path.stat().st_size > 1000:
                return {
                    "audio_path": mp3_path,
                    "duration_seconds": estimated_duration,
                    "engine": f"gTTS ({lang_code})"
                }
        except Exception:
            # Network unavailable or gTTS unreachable
            pass

        # 2. Pure Python Modulated Audio Synthesizer (Zero external dependencies)
        # Generates clean, pleasant acoustic tones synchronized to syllable timing
        wav_path = output_path.with_suffix(".wav")
        NarrationEngine._synthesize_voice_tones(text, str(wav_path), duration_sec=estimated_duration)

        return {
            "audio_path": wav_path,
            "duration_seconds": estimated_duration,
            "engine": "EduGenius Acoustic Synthesizer (Offline)"
        }

    @staticmethod
    def _synthesize_voice_tones(text: str, filename: str, duration_sec: float):
        """
        Synthesizes speech-cadenced audio using the standard library wave module.
        Generates harmonic formant frequencies (fundamental F0 ~ 150Hz + formants)
        modulated by word pauses to simulate speech cadence.
        """
        sample_rate = 22050
        num_samples = int(sample_rate * duration_sec)

        # Break text into words to simulate syllable bursts
        words = text.split()
        num_words = max(1, len(words))
        samples_per_word = num_samples / num_words

        with wave.open(filename, "w") as wav_file:
            wav_file.setnchannels(1) # Mono
            wav_file.setsampwidth(2) # 16-bit
            wav_file.setframerate(sample_rate)

            frames = bytearray()
            for i in range(num_samples):
                word_idx = int(i / samples_per_word)
                progress_in_word = (i % samples_per_word) / samples_per_word

                # Pause at end of word (last 15% of word interval)
                if progress_in_word > 0.85:
                    amplitude = 0.0
                else:
                    # Attack-decay envelope
                    envelope = math.sin(progress_in_word / 0.85 * math.pi)
                    t = i / sample_rate

                    # Voice pitch modulation (~140Hz with vibrato)
                    f0 = 140.0 + 10.0 * math.sin(2 * math.pi * 3.0 * t)
                    # Formants
                    sample_val = (
                        0.6 * math.sin(2 * math.pi * f0 * t) +
                        0.3 * math.sin(2 * math.pi * (f0 * 2) * t) +
                        0.1 * math.sin(2 * math.pi * (f0 * 3.5) * t)
                    )
                    amplitude = sample_val * envelope * 12000 # Max 16-bit is 32767

                sample_int = int(max(-32767, min(32767, amplitude)))
                frames.extend(struct.pack("<h", sample_int))

            wav_file.writeframes(frames)
