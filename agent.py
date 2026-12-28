import os
import subprocess
import threading
import shutil
import itertools
import tempfile
import readline
import re
import json
from llama_cpp import Llama
from safety import classify, auto_ok
from voice import listen

MODEL = os.path.expanduser("~/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf")
llm = Llama(model_path=MODEL, n_ctx=2048, verbose=False)

SYSTEM_PROMPT = """

You translate requests into Linux commands.
Reply in JSON with the command, and done=true if it completes the task.
Relative paths start at the current directory. Use paths shown in earlier output.
Never use placeholder paths.

"""

SCHEMA = {
    "type": "object",
    "properties": {
        "command": {"type": "string", "maxLength": 200},
        "done": {"type": "boolean"},
    },
    "required": ["command", "done"],
}

HELP = "/help /auto /voice /exit"

FOLDER = "\033[38;2;231;201;137m"
GREEN = "\033[38;2;0;255;0m"
RED = "\033[38;2;255;80;80m"
RESET = "\033[0m"

FRAMES = ["...", "·..", ".·.", "..·", "...", "..."]


def partial_command(text):
    m = re.search(r'"command"\s*:\s*"((?:[^"\\]|\\.)*)', text)
    if not m:
        return ""
    try:
        return json.loads(f'"{m.group(1)}"').replace("\n", "⏎")
    except ValueError:
        return ""


def draw(old, new, rows):
    if rows:
        print(f"\033[{rows}A", end="")
    print(f"\r\033[J$ {old}\033[90m{new}\033[0m", end="", flush=True)
    return (len(old + new) + 1) // shutil.get_terminal_size().columns


def spin(stop):
    for frame in itertools.cycle(FRAMES):
        print(f"\r$ {frame}", end="", flush=True)
        if stop.wait(0.15):
            return


def ask(messages, show=False):
    stop = threading.Event()
    spinner = threading.Thread(target=spin, args=(stop,), daemon=True)
    if show:
        spinner.start()

    def stop_spinner():
        stop.set()
        if spinner.is_alive():
            spinner.join()

    try:
        stream = llm.create_chat_completion(
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            temperature=0.1,
            max_tokens=200,
            response_format={"type": "json_object", "schema": SCHEMA},
            stream=True,
        )
        text, shown, rows = "", "", 0
        for chunk in stream:
            text += chunk["choices"][0]["delta"].get("content") or ""
            command = partial_command(text) if show else ""
            if len(command) > len(shown):
                stop_spinner()
                rows = draw(shown, command[len(shown) :], rows)
                shown = command
    finally:
        stop_spinner()

    if shown:
        draw(shown, "", rows)
        print()
    elif show:
        print("\r\033[J", end="")

    try:
        reply = json.loads(text)
    except json.JSONDecodeError:
        return None
    command = reply["command"].strip()
    if not command or len(command) >= 200 or re.search(r"<\w+>", command):
        return None
    return reply


def run(command):
    with tempfile.NamedTemporaryFile("r") as f:
        script = f'{command}\ncode=$?\npwd > "{f.name}"\nexit $code'
        try:
            r = subprocess.run(
                script,
                shell=True,
                timeout=30,
                capture_output=True,
                text=True,
                errors="replace",
            )
        except subprocess.TimeoutExpired:
            return 1, "Command timed out."
        cwd = f.read().strip()
    if cwd:
        os.chdir(cwd)
    return r.returncode, (r.stdout + r.stderr).strip()


history = []


def handle(task):
    messages = history + [{"role": "user", "content": task}]
    previous = None
    for step in range(3):
        reply = ask(messages, show=True)
        if reply is None:
            print("Invalid response, try rephrasing")
            return
        command = reply["command"]
        if command == previous:
            print("Repeated command. Stopping.")
            return
        if command.split()[0] == "exit":
            print("Could not solve it.")
            return
        level = classify(command)
        if level == "blocked":
            print(f"{RED}Blocked.{RESET}")
            return
        if level == "risky" and not (auto and auto_ok(command)):
            if input("Run? [y/N] ").strip().lower() != "y":
                return
        code, output = run(command)
        history.append({"role": "user", "content": task})
        history.append({"role": "assistant", "content": json.dumps(reply)})
        history.append({"role": "user", "content": f"Output:\n{output[-300:]}"})
        del history[:-9]
        print(output or "(no output)")
        if code == 0 and reply["done"]:
            return
        previous = command
        messages.append({"role": "assistant", "content": json.dumps(reply)})
        messages.append(
            {
                "role": "user",
                "content": f"Exit code: {code}\nOutput:\n{output[-1000:]}\nNext command?\n"
                "if it failed, try a different command that fixes it.",
            }
        )
    print("Step limit reached.")


def short_cwd():
    path = os.getcwd().replace(os.path.expanduser("~"), "~", 1)
    parts = path.split("/")
    if len(parts) > 3:
        path = ".../" + "/".join(parts[-2:])
    return path


auto = False

if __name__ == "__main__":
    while True:
        try:
            print(f"{FOLDER} {short_cwd()}{RESET}")
            prompt = input(f"\001{GREEN}\002❯ \001{RESET}\002").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break
        if not prompt:
            continue
        if prompt == "/exit":
            break
        if prompt == "/help":
            print(HELP)
            continue
        if prompt == "/auto":
            auto = not auto
            print("Auto mode:", "on" if auto else "off")
            continue
        if prompt == "/voice":
            try:
                prompt = listen()
            except (OSError, subprocess.CalledProcessError):
                print("Voice input failed.")
                continue
            print("Heard:", prompt)
        handle(prompt)
