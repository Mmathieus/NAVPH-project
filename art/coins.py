"""
Coins of a completed contract, three coins that fall on each other.

Run from the repo root: python art/coins.py
Writes MeineMine/Assets/Audio/Coins.wav, mono, 16-bit.
"""
import array
import math
import random
import wave

import sprites

OUTPUT = sprites.REPOSITORY / "MeineMine" / "Assets" / "Audio" / "Coins.wav"

RATE = 44100
# Highest sample, 1 is the full scale, sets the loudness against the other sounds of the game
PEAK = 0.458

# Start in seconds, lowest tone in Hz, length in seconds and volume of every coin, the last one rings the longest
COINS = [
    (0, 2100, 0.22, 0.79),
    (0.07, 2500, 0.2, 0.63),
    (0.15, 1900, 0.34, 1),
]
# Multiple of the lowest tone and its volume, no whole multiples -> it rings like metal, not like a flute
TONES = [(1, 1), (1.53, 0.7), (2.31, 0.55), (3.07, 0.3)]
# Every coin has its tones off by up to this share, two coins never ring the same
DETUNE = 0.01
# How fast the lowest tone fades, higher ones fade faster in proportion
FADE = 5
# Seconds at the start and at the end of a coin, without them the cut would click
ATTACK, RELEASE = 0.001, 0.01


def coin(tone, length, seed):
    """Samples of one coin, the seed detunes its tones."""
    random_source = random.Random(seed)
    tones = [(multiple * random_source.uniform(1 - DETUNE, 1 + DETUNE), volume) for multiple, volume in TONES]
    samples = []
    for index in range(int(length * RATE)):
        time = index / RATE
        ring = sum(
            volume * math.exp(-time * FADE * multiple / length) * math.sin(2 * math.pi * tone * multiple * time)
            for multiple, volume in tones
        )
        samples.append(ring * min(1, time / ATTACK) * min(1, (length - time) / RELEASE))
    return samples


def build():
    """All coins over each other, scaled to PEAK."""
    samples = [0] * int(max(start + length for start, _, length, _ in COINS) * RATE)
    for seed, (start, tone, length, volume) in enumerate(COINS, 1):
        for index, sample in enumerate(coin(tone, length, seed), int(start * RATE)):
            # Rounding can put the last sample of a coin past the end
            if index < len(samples):
                samples[index] += sample * volume
    scale = PEAK / max(map(abs, samples))
    return [sample * scale for sample in samples]


def save(samples):
    with OUTPUT.open("wb") as file, wave.open(file, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(RATE)
        writer.writeframes(array.array("h", [round(sample * 32767) for sample in samples]).tobytes())


if __name__ == "__main__":
    save(build())
