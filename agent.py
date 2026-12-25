import os
from llama_cpp import Llama

MODEL = os.path.expanduser("~/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf")
llm = Llama(model_path=MODEL, n_ctx=2048, verbose=False)


def ask(prompt):
    result = llm.create_chat_completion(messages=[{"role": "user", "content": prompt}])
    return result["choices"][0]["message"]["content"]


while True:
    prompt = input("> ")
    if prompt == "exit":
        break
    print(ask(prompt))
