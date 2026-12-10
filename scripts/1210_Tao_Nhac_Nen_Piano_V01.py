# -*- coding: utf-8 -*-
"""
Tạo bản nhạc nền hòa tấu Piano & Strings dịu nhẹ, sâu lắng, không bản quyền
("Ký Ức 20 Năm INDECO") và nén thành MP3 128kbps bằng ffmpeg.
"""

import array
import math
import subprocess
from pathlib import Path

PROJ = Path(r"D:\WebQuaTang\indeco-20-nam-ha-long")
AUDIO_DIR = PROJ / "assets" / "audio"
WAV_TMP = AUDIO_DIR / "_tmp_piano_strings.wav"
MP3_OUT = AUDIO_DIR / "ky-uc-20-nam-indeco.mp3"

SR = 44100
BPM = 72.0
BEAT = 60.0 / BPM  # 0.83333s

# Midi note -> Hz
def midi_hz(m: int) -> float:
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


# Tiến trình hợp âm ấm áp, tri ân (C - G/B - Am7 - Em7 - Fmaj7 - C/E - Dm7 - G11) x 2
PROGRESSION = [
    # (bass, pad_notes, arpeggio_notes, melody_events[(beat_offset, midi, dur_beats, vel)])
    (48, [60, 64, 67], [48, 55, 60, 64, 67, 64, 60, 55], [(0.0, 72, 2.0, 0.75), (2.0, 74, 1.0, 0.68), (3.0, 76, 1.0, 0.72)]),
    (47, [59, 62, 67], [47, 55, 59, 62, 67, 62, 59, 55], [(0.0, 74, 2.5, 0.72), (2.5, 72, 0.5, 0.62), (3.0, 71, 1.0, 0.68)]),
    (45, [57, 60, 64, 67], [45, 52, 57, 60, 64, 60, 57, 52], [(0.0, 72, 2.0, 0.74), (2.0, 76, 1.0, 0.70), (3.0, 79, 1.0, 0.74)]),
    (40, [55, 59, 62, 64], [40, 47, 52, 55, 59, 55, 52, 47], [(0.0, 76, 3.0, 0.72), (3.0, 74, 1.0, 0.64)]),
    (41, [57, 60, 64, 65], [41, 48, 53, 57, 60, 57, 53, 48], [(0.0, 72, 1.5, 0.70), (1.5, 74, 0.5, 0.65), (2.0, 76, 1.5, 0.72), (3.5, 77, 0.5, 0.66)]),
    (40, [55, 60, 64], [40, 48, 52, 55, 60, 55, 52, 48], [(0.0, 76, 2.5, 0.72), (2.5, 74, 0.5, 0.64), (3.0, 72, 1.0, 0.68)]),
    (38, [53, 57, 60, 62], [38, 45, 50, 53, 57, 53, 50, 45], [(0.0, 74, 2.0, 0.70), (2.0, 72, 1.0, 0.65), (3.0, 69, 1.0, 0.64)]),
    (43, [55, 59, 62, 65], [43, 50, 55, 57, 60, 62, 59, 55], [(0.0, 71, 2.0, 0.70), (2.0, 72, 1.0, 0.66), (3.0, 74, 1.0, 0.70)]),
    # Phrase 2 - nâng cao trào nhẹ đầy tự hào
    (48, [60, 64, 67], [48, 55, 60, 64, 67, 72, 67, 64], [(0.0, 76, 2.0, 0.78), (2.0, 79, 1.5, 0.80), (3.5, 76, 0.5, 0.70)]),
    (47, [59, 62, 67], [47, 55, 59, 62, 67, 71, 67, 62], [(0.0, 74, 2.0, 0.75), (2.0, 79, 1.0, 0.74), (3.0, 76, 1.0, 0.70)]),
    (45, [57, 60, 64, 67], [45, 52, 57, 60, 64, 67, 64, 60], [(0.0, 72, 1.5, 0.72), (1.5, 74, 0.5, 0.68), (2.0, 76, 2.0, 0.76)]),
    (43, [55, 59, 62], [43, 50, 55, 59, 62, 59, 55, 50], [(0.0, 74, 3.0, 0.72), (3.0, 72, 1.0, 0.66)]),
    (41, [57, 60, 64], [41, 48, 53, 57, 60, 64, 60, 57], [(0.0, 69, 1.5, 0.70), (1.5, 72, 0.5, 0.68), (2.0, 76, 1.5, 0.74), (3.5, 74, 0.5, 0.68)]),
    (38, [53, 57, 60, 62], [38, 45, 50, 53, 57, 53, 50, 45], [(0.0, 72, 2.0, 0.70), (2.0, 74, 2.0, 0.72)]),
    (43, [55, 59, 62, 65], [43, 50, 55, 59, 62, 59, 55, 50], [(0.0, 74, 2.0, 0.70), (2.0, 71, 2.0, 0.66)]),
    (48, [60, 64, 67], [48, 55, 60, 64, 67, 64, 60, 55], [(0.0, 72, 4.0, 0.74)]),
]


def add_piano_note(buf_l, buf_r, start_sec: float, midi: int, dur_sec: float, vel: float, pan: float = 0.0):
    freq = midi_hz(midi)
    start_i = int(start_sec * SR)
    total_sec = dur_sec + 1.4
    n_samples = int(total_sec * SR)
    total_len = len(buf_l)

    gain_l = vel * math.cos((pan + 1.0) * math.pi / 4.0)
    gain_r = vel * math.sin((pan + 1.0) * math.pi / 4.0)
    w = 2.0 * math.pi * freq / SR

    for i in range(n_samples):
        idx = (start_i + i) % total_len
        t = i / SR
        att = 1.0 - math.exp(-t * 85.0)
        dec = math.exp(-t * (1.8 if t < dur_sec else 3.8))
        env = att * dec
        # Warm acoustic piano harmonic blend (1st, 2nd, 3rd)
        val = (
            0.72 * math.sin(w * i)
            + 0.21 * math.sin(2.0 * w * i) * math.exp(-t * 2.5)
            + 0.07 * math.sin(3.0 * w * i) * math.exp(-t * 4.5)
        ) * env
        buf_l[idx] += val * gain_l
        buf_r[idx] += val * gain_r


def add_string_pad(buf_l, buf_r, start_sec: float, notes: list[int], dur_sec: float, vel: float = 0.12):
    start_i = int(start_sec * SR)
    n_samples = int(dur_sec * SR)
    total_len = len(buf_l)
    freqs = [midi_hz(m) for m in notes]

    for i in range(n_samples):
        idx = (start_i + i) % total_len
        u = i / n_samples
        # Smooth bell swell envelope per bar
        env = math.sin(math.pi * u) ** 0.85
        sample_l = 0.0
        sample_r = 0.0
        t = i / SR
        for k, f in enumerate(freqs):
            # Subtle chorus detune left/right
            v_l = math.sin(2.0 * math.pi * (f * 0.9988) * t + k)
            v_r = math.sin(2.0 * math.pi * (f * 1.0012) * t + k * 1.7)
            sample_l += v_l
            sample_r += v_r
        scale = vel * env / max(1, len(freqs))
        buf_l[idx] += sample_l * scale
        buf_r[idx] += sample_r * scale


def apply_reverb_and_write(buf_l, buf_r):
    total_len = len(buf_l)
    # Gentle multi-tap stereo reverb
    taps = [(int(0.037 * SR), 0.22), (int(0.079 * SR), 0.16), (int(0.131 * SR), 0.11)]
    out_l = [0.0] * total_len
    out_r = [0.0] * total_len
    for i in range(total_len):
        dry_l, dry_r = buf_l[i], buf_r[i]
        wet_l, wet_r = 0.0, 0.0
        for d, g in taps:
            wet_l += buf_r[(i - d) % total_len] * g
            wet_r += buf_l[(i - d) % total_len] * g
        out_l[i] = dry_l * 0.82 + wet_l * 0.38
        out_r[i] = dry_r * 0.82 + wet_r * 0.38

    peak = max(max(abs(x) for x in out_l), max(abs(x) for x in out_r), 1e-6)
    norm = 0.72 / peak  # -2.8 dBFS gentle listening level

    pcm = array.array("h")
    for l, r in zip(out_l, out_r):
        pcm.append(max(-32767, min(32767, int(l * norm * 32767))))
        pcm.append(max(-32767, min(32767, int(r * norm * 32767))))

    import wave
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    with wave.open(str(WAV_TMP), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main():
    total_beats = len(PROGRESSION) * 4
    total_sec = total_beats * BEAT
    total_samples = int(total_sec * SR)
    buf_l = [0.0] * total_samples
    buf_r = [0.0] * total_samples

    for bar_idx, (bass, pad_notes, arp, mel) in enumerate(PROGRESSION):
        bar_sec = bar_idx * 4.0 * BEAT
        # String pad
        add_string_pad(buf_l, buf_r, bar_sec, [bass + 12] + pad_notes, 4.0 * BEAT, vel=0.14)
        # Soft arpeggio (8th notes)
        for step, note in enumerate(arp):
            add_piano_note(
                buf_l,
                buf_r,
                bar_sec + step * 0.5 * BEAT,
                note,
                1.4 * BEAT,
                vel=0.16 if step > 0 else 0.22,
                pan=-0.25 + (step / 7.0) * 0.5,
            )
        # Expressive melody
        for offset, note, dur_b, vel in mel:
            add_piano_note(
                buf_l,
                buf_r,
                bar_sec + offset * BEAT,
                note,
                dur_b * BEAT,
                vel=vel * 0.42,
                pan=0.08,
            )

    apply_reverb_and_write(buf_l, buf_r)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(WAV_TMP),
            "-codec:a",
            "libmp3lame",
            "-b:a",
            "128k",
            str(MP3_OUT),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    WAV_TMP.unlink(missing_ok=True)
    print(f"[OK] Đã tạo {MP3_OUT} ({MP3_OUT.stat().st_size // 1024} KB, {total_sec:.1f}s)")


if __name__ == "__main__":
    main()
