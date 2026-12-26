# shell-agent

A small local AI agent that controls the Linux shell.
Built step by step as a learning project.

## Features
- Turns requests (English or Spanish) into shell commands
- Up to 3 steps per request, using command output
- Three safety levels: safe, risky, blocked
- Remembers the working directory and recent commands
- Optional auto mode and experimental voice input

## Setup (Termux)
    pkg install python clang cmake ninja
    pip install -r requirements.txt

Download `qwen2.5-coder-1.5b-instruct-q4_k_m.gguf` from
`Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF` on Hugging Face
and place it in your home directory.

## Usage
    python agent.py

- `/help`: list commands
- `/auto`: skip confirmation for some low-risk commands
- `/voice`: speak a request (experimental)
- `/exit`: quit

## Voice (experimental)
Requires the Termux:API app, `pkg install termux-api ffmpeg`,
and whisper.cpp built in `~/whisper.cpp` with the `base` model.
Accuracy and speed are poor on the test phone.

## Tests
    python test_safety.py
    python eval.py

## Limitations
The safety check is a simple filter, not a sandbox.
Read every command before confirming it. A 1.5B model
often gets requests wrong.
