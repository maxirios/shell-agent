from safety import classify

assert classify("ls -a") == "safe"
assert classify("ls | xargs rm") == "risky"
assert classify("echo hi > notes.txt") == "risky"
assert classify("rm -rf /") == "blocked"
assert classify("mkdir demo") == "safe"
assert classify("rm -rf *") == "blocked"
print("OK")
