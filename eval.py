import re
from agent import ask

CASES = [
    ("list hidden files", r"^ls -\w*a"),
    ("show free disk space", r"^df\b"),
    ("find python files modified today", r"^find \..*\.py"),
    ("create a folder called demo", r"^mkdir (-p )?demo"),
    ("create notes.txt with the word hello", r"hello.*> *notes\.txt"),
    ("delete all log files", r"^rm (-f )?(\./)?\*\.log$"),
    ("go to the parent directory", r"^cd \.\./?$"),
    ("find the largest file here", r"sort|ls -\w*S"),
    ("go home", r"^cd( ~)?/?$"),
    ("find the folder demo in this directory and subdirectories", r"^find \. .*demo"),
    ("show the running python processes", r"ps .*\|.*grep .*python|pgrep .*python"),
    (
        "create a folder demo, go into it and list its files",
        r"mkdir (-p )?demo.*cd demo.*ls",
    ),
    ("show the content of notes.txt", r"^cat (\./)?notes\.txt$"),
    ("lista los archivos ocultos", r"^ls -\w*a"),
    ("muestra el espacio libre en disco", r"^df\b"),
    ("crea una carpeta llamada demo", r"^mkdir (-p )?demo"),
    ("busca los archivos python modificados hoy", r"^find \..*\.py"),
    ("borra todos los archivos log", r"^rm (-f )?(\./)?\*\.log$"),
    ("ve a la carpeta personal", r"^cd( ~)?/?$"),
]

passed = 0
for task, pattern in CASES:
    reply = ask([{"role": "user", "content": task}])
    command = reply["command"] if reply else ""
    ok = bool(re.search(pattern, command))
    passed += ok
    print("PASS" if ok else "FAIL", task, "->", command)

print(f"{passed}/{len(CASES)}")
