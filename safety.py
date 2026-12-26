import re

SAFE = {
    "cd",
    "ls",
    "pwd",
    "df",
    "du",
    "cat",
    "head",
    "tail",
    "wc",
    "grep",
    "echo",
    "whoami",
    "ps",
    "mkdir",
    "touch",
    "stat",
    "file",
    "which",
    "uname",
    "free",
    "id",
}
BLOCKED = {
    "sudo",
    "su",
    "tsu",
    "doas",
    "dd",
    "shred",
    "shutdown",
    "reboot",
    "poweroff",
    "halt",
}
PROTECTED = {"/", "/*", "~", "~/", "~/*", "$HOME", ".", "..", "*"}


def classify(command):
    words = [w.strip("\"'") for w in re.split(r"[\s|;&()`]+", command)]
    names = [w.split("/")[-1] for w in words]
    if any(n in BLOCKED or n.startswith("mkfs") for n in names):
        return "blocked"
    if "rm" in names and any(w in PROTECTED for w in words):
        return "blocked"
    if re.search(r"[;&<>`$()\n]", command):
        return "risky"
    for part in command.split("|"):
        tokens = part.split()
        if not tokens or tokens[0] not in SAFE:
            return "risky"
    return "safe"


def auto_ok(command):
    if re.search(r"[<>`$()\n]", command):
        return False
    if re.search(r"\s-(delete|exec|ok|fprint|fls)", command):
        return False
    for part in re.split(r"\|\||&&|[|;&]", command):
        tokens = part.split()
        if not tokens or tokens[0] not in SAFE | {"find"}:
            return False
    return True
