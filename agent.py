import os
import subprocess
import json
from llama_cpp import Llama
from safety import classify

MODEL = os.path.expanduser("~/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf")
llm = Llama(model_path=MODEL, n_ctx=2048, verbose=False)

SYSTEM_PROMPT = """

You translate requests into Linux commands.
Reply in JSON with the command.
No explanations. No markdowns.
Use the current directory unless the user names another one.
Never use placeholder paths.

"""

SCHEMA = {
    "type": "object",
    "properties": {
        "command": {"type": "string", "maxLength": 200},
    },
    "required": ["command"],
}


def ask(prompt):
    result = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
        max_tokens=200,
        response_format={"type": "json_object", "schema": SCHEMA},
    )
    try:
        reply = json.loads(result["choices"][0]["message"]["content"])
    except json.JSONDecodeError:
        return None
    command = reply["command"].strip()
    if not command or len(command) >= 200:
        return None
    return reply


def run(command):
    try:
        r = subprocess.run(
            reply["command"],
            shell=True,
            timeout=30,
            capture_output=True,
            text=True,
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        return 1, "Command timed out."
    return r.returncode, (r.stdout + r.stderr).strip()


while True:
    prompt = input("> ")
    if prompt == "exit":
        break
    reply = ask(prompt)
    if reply is None:
        print("Invalid response, try rephrasing")
        continue
    print("$", reply["command"])
    level = classify(reply["command"])
    if level == "blocked":
        print("Blocked.")
        continue
    if level == "risky" and input("Run? [y/N] ").strip().lower() != "y":
        continue
    code, output = run(reply["command"])
    print(output)
