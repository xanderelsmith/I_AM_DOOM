"""
Doctor Doom (Latveria) Windows Theme — Cinematic Sound Scheme Synthesizer
Generates 12 high-quality 44.1 kHz 16-bit stereo WAV sound effects for Windows system actions.
No external dependencies required (uses standard library only).
"""

import math
import os
import random
import struct
import wave

SAMPLE_RATE = 44100
TWO_PI = 2.0 * math.pi


def clamp(v, lo=-1.0, hi=1.0):
    return lo if v < lo else (hi if v > hi else v)


def soft_limit(x, drive=1.1):
    return math.tanh(x * drive)


def lowpass_filter(samples, cutoff_hz_fn):
    """Simple 1-pole time-varying low-pass filter."""
    out = [0.0] * len(samples)
    y = 0.0
    dt = 1.0 / SAMPLE_RATE
    for i, x in enumerate(samples):
        fc = max(40.0, min(18000.0, cutoff_hz_fn(i / SAMPLE_RATE)))
        rc = 1.0 / (TWO_PI * fc)
        alpha = dt / (rc + dt)
        y = y + alpha * (x - y)
        out[i] = y
    return out


def add_stereo_reverb(mono, decay=0.42, wet=0.30, tail_sec=0.7):
    """Lightweight stereo comb + allpass reverb for a spacious Castle Doom hall feel."""
    tail_samples = int(tail_sec * SAMPLE_RATE)
    n = len(mono) + tail_samples
    inp = mono + [0.0] * tail_samples

    # Prime-ish delay lengths (in samples) for L and R channels
    delays_l = [1553, 2111, 2749, 3407]
    delays_r = [1601, 2161, 2801, 3463]

    def comb_bank(delays):
        acc = [0.0] * n
        for d in delays:
            buf = [0.0] * n
            g = decay * (0.92 if d > 2500 else 1.0)
            for i in range(n):
                prev = buf[i - d] if i >= d else 0.0
                # Slight damping on feedback for natural stone-hall decay
                prev2 = buf[i - d - 1] if i >= d + 1 else 0.0
                fb = 0.5 * (prev + prev2) * g
                val = inp[i] + fb
                buf[i] = val
                acc[i] += val
        scale = 1.0 / len(delays)
        return [v * scale for v in acc]

    rev_l = comb_bank(delays_l)
    rev_r = comb_bank(delays_r)

    left = [soft_limit((1.0 - wet) * inp[i] + wet * rev_l[i], 1.05) for i in range(n)]
    right = [soft_limit((1.0 - wet) * inp[i] + wet * rev_r[i], 1.05) for i in range(n)]
    return left, right


def metallic_bell(duration, base_freq, amp=0.6, decay_rate=3.2, shimmer=0.0):
    """Synthesizes a dark Latverian iron/titanium metallic strike."""
    n = int(duration * SAMPLE_RATE)
    partials = [
        (1.000, 1.00, 1.0),
        (2.000, 0.55, 1.4),
        (2.756, 0.38, 1.9),
        (4.070, 0.22, 2.5),
        (5.404, 0.14, 3.2),
        (6.720, 0.08, 4.0),
    ]
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        attack = min(1.0, t / 0.004)
        s = 0.0
        for ratio, weight, d_mult in partials:
            env = math.exp(-decay_rate * d_mult * t)
            mod = 1.0 + shimmer * math.sin(TWO_PI * 6.5 * t) * math.exp(-2.0 * t)
            s += weight * env * math.sin(TWO_PI * base_freq * ratio * t * mod)
        out[i] = amp * attack * s * 0.45
    return out


def dark_brass_chord(duration, freqs, amp=0.55, attack=0.18, release=0.45, cutoff_start=320.0, cutoff_peak=1800.0):
    """Rich detuned dark orchestral brass / Gothic pipe-organ pad."""
    n = int(duration * SAMPLE_RATE)
    raw = [0.0] * n
    detunes = [-0.004, 0.0, 0.004]
    for i in range(n):
        t = i / SAMPLE_RATE
        # Envelope
        if t < attack:
            env = (t / attack) ** 1.3
        elif t > duration - release:
            rem = max(0.0, (duration - t) / release)
            env = rem ** 1.5
        else:
            env = 1.0
        s = 0.0
        for f in freqs:
            for d in detunes:
                # Band-limited-ish sawtooth via first 7 harmonics
                f_det = f * (1.0 + d)
                for h in range(1, 8):
                    s += (1.0 / h) * math.sin(TWO_PI * f_det * h * t)
        raw[i] = env * s * (amp / (len(freqs) * len(detunes) * 1.4))

    def cutoff_fn(t):
        if t < attack * 1.2:
            return cutoff_start + (cutoff_peak - cutoff_start) * (t / (attack * 1.2))
        return cutoff_peak * math.exp(-0.9 * max(0.0, t - attack * 1.2)) + 260.0

    return lowpass_filter(raw, cutoff_fn)


def arcane_shimmer(duration, start_freq, end_freq, amp=0.35, noise_mix=0.25):
    """Emerald mystical energy sweep with FM sparkle and filtered air."""
    n = int(duration * SAMPLE_RATE)
    rng = random.Random(42)
    raw = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        u = t / duration
        env = math.sin(math.pi * u) ** 1.4
        freq = start_freq + (end_freq - start_freq) * (u ** 1.2)
        phase += TWO_PI * freq / SAMPLE_RATE
        fm = math.sin(phase + 2.2 * math.sin(TWO_PI * (freq * 1.5) * t))
        noise = (rng.random() * 2.0 - 1.0) * noise_mix
        raw[i] = amp * env * (fm * (1.0 - noise_mix) + noise)
    return lowpass_filter(raw, lambda t: 900.0 + 3800.0 * math.sin(math.pi * min(1.0, t / duration)))


def mix_tracks(tracks, offsets_sec=None):
    """Mixes multiple mono tracks with optional start offsets."""
    if offsets_sec is None:
        offsets_sec = [0.0] * len(tracks)
    total_len = 0
    for tr, off in zip(tracks, offsets_sec):
        total_len = max(total_len, int(off * SAMPLE_RATE) + len(tr))
    out = [0.0] * total_len
    for tr, off in zip(tracks, offsets_sec):
        o = int(off * SAMPLE_RATE)
        for i, v in enumerate(tr):
            out[o + i] += v
    return out


def save_wav(path, left, right, peak_target=0.82):
    """Normalizes stereo float tracks and writes 16-bit 44.1 kHz WAV."""
    n = min(len(left), len(right))
    peak = max(1e-6, max(max(abs(x) for x in left[:n]), max(abs(x) for x in right[:n])))
    gain = peak_target / peak
    frames = bytearray()
    for i in range(n):
        l_val = int(clamp(left[i] * gain) * 32767)
        r_val = int(clamp(right[i] * gain) * 32767)
        frames.extend(struct.pack("<hh", l_val, r_val))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(frames)


def generate_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    sounds = {}

    # 1. Windows Logon — Regal Castle Doom brass D-minor chord + iron bell + emerald arcane rise
    logon = mix_tracks([
        dark_brass_chord(2.4, [73.42, 110.0, 146.83, 174.61, 220.0], amp=0.72, attack=0.35, release=0.85, cutoff_start=240, cutoff_peak=2200),
        metallic_bell(1.8, 293.66, amp=0.50, decay_rate=1.8, shimmer=0.015),
        metallic_bell(1.6, 440.00, amp=0.35, decay_rate=2.2, shimmer=0.02),
        arcane_shimmer(1.9, 260.0, 880.0, amp=0.32, noise_mix=0.22),
    ], [0.0, 0.02, 0.38, 0.10])
    sounds["Doom_WindowsLogon.wav"] = add_stereo_reverb(logon, decay=0.52, wet=0.36, tail_sec=1.0)

    # 2. Windows Logoff — Descending Latverian brass cadence + heavy iron seal
    logoff = mix_tracks([
        dark_brass_chord(1.4, [146.83, 174.61, 220.0], amp=0.60, attack=0.12, release=0.6, cutoff_start=1400, cutoff_peak=1600),
        dark_brass_chord(1.5, [73.42, 110.0, 146.83], amp=0.65, attack=0.15, release=0.75, cutoff_start=900, cutoff_peak=700),
        arcane_shimmer(1.1, 660.0, 140.0, amp=0.30, noise_mix=0.28),
        metallic_bell(0.9, 110.0, amp=0.55, decay_rate=4.2),
    ], [0.0, 0.55, 0.25, 0.85])
    sounds["Doom_WindowsLogoff.wav"] = add_stereo_reverb(logoff, decay=0.48, wet=0.34, tail_sec=0.85)

    # 3. Notification — Crisp titanium double-chime + emerald sparkle
    notif = mix_tracks([
        metallic_bell(0.65, 587.33, amp=0.55, decay_rate=4.5, shimmer=0.01),
        metallic_bell(0.85, 880.00, amp=0.48, decay_rate=3.4, shimmer=0.015),
        arcane_shimmer(0.55, 520.0, 1040.0, amp=0.22, noise_mix=0.15),
    ], [0.0, 0.11, 0.04])
    sounds["Doom_Notification.wav"] = add_stereo_reverb(notif, decay=0.38, wet=0.28, tail_sec=0.5)

    # 4. Default Beep — Clean, resonant dark iron ping
    beep = mix_tracks([
        metallic_bell(0.45, 440.0, amp=0.60, decay_rate=6.0),
        metallic_bell(0.35, 220.0, amp=0.30, decay_rate=7.5),
    ], [0.0, 0.0])
    sounds["Doom_DefaultBeep.wav"] = add_stereo_reverb(beep, decay=0.30, wet=0.22, tail_sec=0.35)

    # 5. Asterisk (Info) — Subtle mystic harmonic chime
    asterisk = mix_tracks([
        metallic_bell(0.55, 659.25, amp=0.48, decay_rate=4.8, shimmer=0.012),
        metallic_bell(0.70, 987.77, amp=0.36, decay_rate=3.8, shimmer=0.018),
    ], [0.0, 0.09])
    sounds["Doom_Asterisk.wav"] = add_stereo_reverb(asterisk, decay=0.35, wet=0.26, tail_sec=0.45)

    # 6. Exclamation (Warning) — Dramatic Latverian iron gong + low brass accent
    exclam = mix_tracks([
        metallic_bell(0.95, 233.08, amp=0.68, decay_rate=3.0),
        metallic_bell(0.85, 293.66, amp=0.45, decay_rate=3.6),
        dark_brass_chord(0.75, [73.42, 116.54], amp=0.55, attack=0.04, release=0.45, cutoff_start=1800, cutoff_peak=1200),
    ], [0.0, 0.06, 0.0])
    sounds["Doom_Exclamation.wav"] = add_stereo_reverb(exclam, decay=0.44, wet=0.32, tail_sec=0.6)

    # 7. Critical Stop (Error) — Heavy armored slam + ominous minor-second low brass
    crit = mix_tracks([
        metallic_bell(0.70, 110.0, amp=0.80, decay_rate=5.0),
        metallic_bell(0.75, 116.54, amp=0.55, decay_rate=4.5),
        dark_brass_chord(0.85, [65.41, 69.30, 130.81], amp=0.70, attack=0.02, release=0.55, cutoff_start=1500, cutoff_peak=900),
    ], [0.0, 0.02, 0.0])
    sounds["Doom_CriticalStop.wav"] = add_stereo_reverb(crit, decay=0.45, wet=0.30, tail_sec=0.6)

    # 8. Device Connect — Cybernetic Doombot power-up (ascending harmonic sweep + lock click)
    dev_in = mix_tracks([
        arcane_shimmer(0.42, 220.0, 740.0, amp=0.45, noise_mix=0.14),
        metallic_bell(0.35, 587.33, amp=0.42, decay_rate=6.5),
        metallic_bell(0.45, 880.00, amp=0.46, decay_rate=5.2),
    ], [0.0, 0.12, 0.24])
    sounds["Doom_DeviceConnect.wav"] = add_stereo_reverb(dev_in, decay=0.30, wet=0.22, tail_sec=0.35)

    # 9. Device Disconnect — Cybernetic Doombot power-down (descending sweep)
    dev_out = mix_tracks([
        arcane_shimmer(0.42, 680.0, 180.0, amp=0.44, noise_mix=0.16),
        metallic_bell(0.35, 523.25, amp=0.38, decay_rate=6.8),
        metallic_bell(0.45, 293.66, amp=0.44, decay_rate=5.5),
    ], [0.0, 0.05, 0.18])
    sounds["Doom_DeviceDisconnect.wav"] = add_stereo_reverb(dev_out, decay=0.30, wet=0.22, tail_sec=0.35)

    # 10. Empty Recycle Bin — Arcane disintegration whoosh + metallic vault seal
    bin_snd = mix_tracks([
        arcane_shimmer(0.65, 920.0, 150.0, amp=0.52, noise_mix=0.45),
        metallic_bell(0.45, 196.0, amp=0.55, decay_rate=5.8),
        metallic_bell(0.30, 392.0, amp=0.30, decay_rate=7.5),
    ], [0.0, 0.34, 0.36])
    sounds["Doom_EmptyRecycleBin.wav"] = add_stereo_reverb(bin_snd, decay=0.36, wet=0.26, tail_sec=0.45)

    # 11. Windows UAC (User Account Control) — Regal Latverian authority chord
    uac = mix_tracks([
        metallic_bell(0.75, 440.0, amp=0.55, decay_rate=3.8),
        metallic_bell(0.85, 659.25, amp=0.45, decay_rate=3.2),
        dark_brass_chord(0.75, [110.0, 164.81, 220.0], amp=0.50, attack=0.05, release=0.45, cutoff_start=1200, cutoff_peak=1900),
    ], [0.0, 0.08, 0.02])
    sounds["Doom_WindowsUAC.wav"] = add_stereo_reverb(uac, decay=0.42, wet=0.30, tail_sec=0.55)

    # 12. Navigation Start — Ultra-subtle crisp metallic tick (pleasant for Explorer clicks)
    nav = metallic_bell(0.11, 1320.0, amp=0.28, decay_rate=32.0)
    sounds["Doom_NavigationStart.wav"] = add_stereo_reverb(nav, decay=0.14, wet=0.10, tail_sec=0.12)

    for fname, (l_ch, r_ch) in sounds.items():
        target = 0.45 if "NavigationStart" in fname else 0.82
        save_wav(os.path.join(out_dir, fname), l_ch, r_ch, peak_target=target)
        print(f"Generated {fname} ({len(l_ch) / SAMPLE_RATE:.2f}s)")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    generate_all(os.path.join(base, "Sounds"))
