import re

OWNER = "samstack kit"
JUDGES = "tree"
ON = re.compile(r"""^["']?on["']?\s*:\s*(.*?)\s*$""")
EVENT = r"pull_request(?:_target|_review|_review_comment)?"
ITEM = re.compile(rf"""^\s*(?:-\s*)?["']?{EVENT}["']?\s*(?::.*)?(?:#.*)?$""")
FIX = ("triggers on a pull request: a pull request merges once the pre-PR check passes and main's run checks it after; "
       "put the check in scripts/check-commands and keep the workflow to push, schedule or dispatch")

W = ".github/workflows/ci.yml"
PAST = [
    ("block list", {W: "on:\n  pull_request:\n  push:\n    branches: [main]\n"}, {W: "on:\n  push:\n    branches: [main]\n"}),
    ("flow list", {W: "on: [push, pull_request]\n"}, {W: "on: [push]\n"}),
    ("inline map", {W: "on:\n  pull_request: { branches: [main] }\n"},
     {W: "on:\n  workflow_dispatch:\n    inputs:\n      pull_request:\n        type: string\n"}),
    ("split flow", {W: "on: [push,\n  pull_request]\n"}, {W: "on: [push,\n  release]\n"}),
]


def wants(path):
    return path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))


def triggers(text):
    lines = [line.split(" #")[0].rstrip() for line in text.split("\n")]
    for start, line in enumerate(lines):
        on = ON.match(line)
        if not on:
            continue
        flow, step = on.group(1), None
        for number in range(start + 1, len(lines)):
            body = lines[number]
            if not body.strip() or body.lstrip().startswith("#"):
                continue
            indent = len(body) - len(body.lstrip(" "))
            if flow:
                if flow.count("[") + flow.count("{") <= flow.count("]") + flow.count("}"):
                    break
                flow += " " + body.strip()
                continue
            if indent == 0 and not body.startswith("-"):
                break
            step = indent if step is None else step
            if indent == step and ITEM.match(body):
                yield number + 1
        if re.search(rf"\b{EVENT}\b", flow):
            yield start + 1


def problems(files):
    return [(path, number, FIX) for path, text in files.items() for number in triggers(text)]
