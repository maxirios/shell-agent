import os
import subprocess

WHISPER = os.path.expanduser("~/whisper.cpp")
RAW = os.path.expanduser("~/.voice.m4a")
WAV = os.path.expanduser("~/.voice.wav")


def listen():
    if os.path.exists(RAW):
        os.remove(RAW)
    subprocess.run(["termux-microphone-record", "-f", RAW, "-l", "30"], check=True)
    input("Recording… press Enter to stop ")
    subprocess.run(["termux-microphone-record", "-q"], check=True)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            RAW,
            "-ar",
            "16000",
            "-ac",
            "1",
            WAV,
        ],
        check=True,
    )
    r = subprocess.run(
        [
            f"{WHISPER}/build/bin/whisper-cli",
            "-m",
            f"{WHISPER}/models/ggml-base.bin",
            "-f",
            WAV,
            "-l",
            "es",
            "-bs",
            "1",
            "-bo",
            "1",
            "-ac",
            "768",
            "-nt",
            "-np",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout.strip()


if __name__ == "__main__":
    print(listen())
