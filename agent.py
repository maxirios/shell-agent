import os
from llama_cpp import Llama

MODEL = os.path.expanduser("~/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf")
llm = Llama(model_path=MODEL, n_ctx=2048, verbose=False)

SYSTEM_PROMPT = """

You translate requests into Linux commands.
Reply with exactly one command.
No explanations. No markdowns.
Use the current directory unless the user names another one.
Never use placeholder paths.

"""


def ask(prompt):
    result = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
        max_tokens=80,
    )
    text = result["choices"][0]["message"]["content"]
    lines = [l for l in text.splitlines() if not l.startswith("```")]
    return "\n".join(lines).strip().strip("`")


while True:
    prompt = input("> ")
    if prompt == "exit":
        break
    print("$", ask(prompt))
