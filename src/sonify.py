"""Mapeamentos de autômatos celulares 1D para sequências simbólicas e áudio (MIDI/WAV)."""

from __future__ import annotations

import math
import struct
import warnings
import wave
from pathlib import Path
from typing import Sequence

try:
    import mido
    HAS_MIDO = True
except ImportError:
    mido = None  # type: ignore[assignment]
    HAS_MIDO = False

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    np = None  # type: ignore[assignment]
    HAS_NUMPY = False


# 16 graus diatônicos consecutivos em Dó maior (C4–D6, sem viés pentatônico):
# bijetivo 1-para-1 com índices brutos em [0, 15].
# Duas oitavas exatas C4–C6 possuem 15 graus (0..14); o índice 15 corresponde a D6.
C_MAJOR_16_MIDI: tuple[int, ...] = (
    60, 62, 64, 65, 67, 69, 71,  # C4 D4 E4 F4 G4 A4 B4
    72, 74, 76, 77, 79, 81, 83,  # C5 D5 E5 F5 G5 A5 B5
    84, 86,                      # C6 D6
)

C_MAJOR_16_NAMES: tuple[str, ...] = (
    "C4", "D4", "E4", "F4", "G4", "A4", "B4",
    "C5", "D5", "E5", "F5", "G5", "A5", "B5",
    "C6", "D6",
)

BPM_DEFAULT = 120
NOTE_DURATION_BEATS = 0.5  # colcheia (eighth note) = 0.5 semínima = 0.25 s a 120 BPM


def map_window4(history: Sequence[Sequence[int]], center: int | None = None) -> list[int]:
    """Extrai 4 células centrais por linha como inteiro big-endian em [0, 15]."""
    indices: list[int] = []
    for row in history:
        n = len(row)
        c = (n // 2) if center is None else center
        bits = [row[(c + offset) % n] for offset in (-2, -1, 0, 1)]
        val = (bits[0] << 3) | (bits[1] << 2) | (bits[2] << 1) | bits[3]
        indices.append(val)
    return indices


def map_density15(history: Sequence[Sequence[int]], center: int | None = None) -> list[int]:
    """Soma 15 células consecutivas centradas por linha -> inteiro exato em [0, 15]."""
    indices: list[int] = []
    for row in history:
        n = len(row)
        c = (n // 2) if center is None else center
        val = sum(row[(c + offset) % n] for offset in range(-7, 8))
        indices.append(val)
    return indices


def map_history(
    history: Sequence[Sequence[int]],
    mapping: str,
    center: int | None = None,
) -> list[int]:
    """Aplica o mapeamento nomeado ('window4' ou 'density15')."""
    if mapping == "window4":
        return map_window4(history, center=center)
    if mapping == "density15":
        return map_density15(history, center=center)
    raise ValueError(f"Mapeamento inválido: {mapping}. Use 'window4' ou 'density15'.")


def indices_to_midi(indices: Sequence[int]) -> list[int]:
    """Converte índices em [0, 15] para alturas MIDI na escala C_MAJOR_16_MIDI."""
    out: list[int] = []
    for idx in indices:
        if not 0 <= idx <= 15:
            raise ValueError(f"Índice fora do intervalo [0, 15]: {idx}")
        out.append(C_MAJOR_16_MIDI[idx])
    return out


def midi_to_freq(midi_note: int) -> float:
    """Converte nota MIDI para frequência (Hz) em afinação igual A4=440 Hz."""
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def _encode_vlq(value: int) -> bytes:
    """Codifica inteiro não-negativo como Variable-Length Quantity (MIDI SMF)."""
    bytes_list = [value & 0x7F]
    value >>= 7
    while value:
        bytes_list.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(bytes_list))


def _write_midi_fallback(
    midi_notes: Sequence[int],
    out_path: Path,
    bpm: int = BPM_DEFAULT,
    velocity: int = 90,
    ticks_per_beat: int = 480,
) -> None:
    """Fallback em Python puro para Standard MIDI File (formato 0, voz única)."""
    tempo_us = int(round(60_000_000 / bpm))
    note_ticks = int(round(ticks_per_beat * NOTE_DURATION_BEATS))

    track_data = bytearray()
    # Meta-evento Set Tempo (FF 51 03 tt tt tt)
    track_data += _encode_vlq(0) + b"\xFF\x51\x03" + tempo_us.to_bytes(3, "big")
    # Program Change para Acoustic Grand Piano (canal 0, programa 0)
    track_data += _encode_vlq(0) + bytes([0xC0, 0x00])

    for note in midi_notes:
        note_int = int(note)
        track_data += _encode_vlq(0) + bytes([0x90, note_int, velocity])
        track_data += _encode_vlq(note_ticks) + bytes([0x80, note_int, 0])

    # End of Track
    track_data += _encode_vlq(0) + b"\xFF\x2F\x00"

    header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ticks_per_beat)
    track = b"MTrk" + struct.pack(">I", len(track_data)) + bytes(track_data)
    out_path.write_bytes(header + track)


def write_midi(
    midi_notes: Sequence[int],
    out_path: str | Path,
    bpm: int = BPM_DEFAULT,
    velocity: int = 90,
    ticks_per_beat: int = 480,
) -> str:
    """Grava arquivo MIDI de voz única (colcheias, 120 BPM por padrão).

    Retorna o backend utilizado ('mido' ou 'stdlib-fallback').
    """
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if HAS_MIDO:
        mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
        track = mido.MidiTrack()
        mid.tracks.append(track)

        track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
        track.append(mido.Message("program_change", program=0, time=0))

        note_ticks = int(round(ticks_per_beat * NOTE_DURATION_BEATS))
        for note in midi_notes:
            note_int = int(note)
            track.append(mido.Message("note_on", note=note_int, velocity=velocity, time=0))
            track.append(mido.Message("note_off", note=note_int, velocity=0, time=note_ticks))

        track.append(mido.MetaMessage("end_of_track", time=0))
        mid.save(str(path))
        return "mido"

    warnings.warn(
        "Pacote 'mido' não encontrado; usando escritor MIDI SMF em Python puro. "
        "Para usar o backend recomendado, execute: pip install mido",
        RuntimeWarning,
        stacklevel=2,
    )
    _write_midi_fallback(
        midi_notes,
        path,
        bpm=bpm,
        velocity=velocity,
        ticks_per_beat=ticks_per_beat,
    )
    return "stdlib-fallback"


def write_wav_sine(
    midi_notes: Sequence[int],
    out_path: str | Path,
    bpm: int = BPM_DEFAULT,
    sample_rate: int = 22050,
    amplitude: float = 0.5,
    fade_ms: float = 10.0,
) -> str:
    """Grava áudio mono PCM 16-bit (.wav) com senoides e envelope suave anti-clique.

    Retorna o backend utilizado ('numpy' ou 'stdlib-fallback').
    """
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    note_sec = (60.0 / bpm) * NOTE_DURATION_BEATS  # 0.25 s para colcheia a 120 BPM
    n_samples = int(round(sample_rate * note_sec))
    fade_samples = min(int(round(sample_rate * (fade_ms / 1000.0))), n_samples // 2)

    if HAS_NUMPY:
        t = np.arange(n_samples, dtype=np.float64) / sample_rate
        env = np.ones(n_samples, dtype=np.float64)
        if fade_samples > 0:
            ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade_samples)))
            env[:fade_samples] = ramp
            env[-fade_samples:] = ramp[::-1]

        chunks = []
        for note in midi_notes:
            freq = midi_to_freq(int(note))
            wave_seg = amplitude * env * np.sin(2.0 * np.pi * freq * t)
            chunks.append(wave_seg)

        signal = np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float64)
        pcm = np.clip(signal * 32767.0, -32768.0, 32767.0).astype("<i2")

        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(pcm.tobytes())
        return "numpy"

    warnings.warn(
        "Pacote 'numpy' não encontrado; gerando WAV senoidal em Python puro (mais lento). "
        "Para acelerar, execute: pip install numpy",
        RuntimeWarning,
        stacklevel=2,
    )
    env_list = [1.0] * n_samples
    if fade_samples > 0:
        for i in range(fade_samples):
            val = 0.5 * (1.0 - math.cos(math.pi * i / max(fade_samples - 1, 1)))
            env_list[i] = val
            env_list[n_samples - 1 - i] = val

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for note in midi_notes:
            freq = midi_to_freq(int(note))
            two_pi_f = 2.0 * math.pi * freq / sample_rate
            buf = bytearray(n_samples * 2)
            for i in range(n_samples):
                sample = amplitude * env_list[i] * math.sin(two_pi_f * i)
                pcm_val = max(-32768, min(32767, int(sample * 32767.0)))
                struct.pack_into("<h", buf, i * 2, pcm_val)
            wf.writeframes(bytes(buf))
    return "stdlib-fallback"
