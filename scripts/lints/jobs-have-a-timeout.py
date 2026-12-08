import re

OWNER = "samstack kit"
JUDGES = "tree"
MOST = 360
BLOCK = re.compile(r"^jobs:\s*(?:#.*)?$")
KEY = re.compile(r"""^( +)["']?([A-Za-z_][A-Za-z0-9_-]*)["']?\s*:\s*(.*?)\s*$""")

W = ".github/workflows/ci.yml"
GOOD = "jobs:\n  test:\n    runs-on: ubuntu-latest\n    timeout-minutes: 20\n    steps:\n      - run: make\n  call:\n    uses: \"./.github/workflows/build.yml\"\n  far:\n    uses: org/repo/.github/workflows/b.yml@v1\n"
PAST = [
    ("none", {W: "jobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: make\n        timeout-minutes: 5\n"}, {W: GOOD}),
    ("too long", {W: "jobs:\n  test:\n    timeout-minutes: 100000\n"}, {W: GOOD}),
    ("one line", {W: "jobs: {test: {runs-on: ubuntu-latest}}\n"}, {W: GOOD}),
]


def wants(path):
    return path.startswith(".github/workflows/") and path.endswith((".yml", ".yaml"))


def jobs(lines, start):
    found, step, inner = [], None, None
    for number, line in enumerate(lines[start + 1:], start + 2):
        body = line.strip()
        if not body or body.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            break
        step = step or indent
        key = KEY.match(line)
        if indent == step:
            found.append((number, key.group(2) if key else body, {}))
            inner = None
        elif found:
            inner = inner or indent
            if indent == inner and key:
                found[-1][2][key.group(2)] = key.group(3).split("#")[0].strip()
    return found


def problems(files):
    found = []
    for path, text in files.items():
        lines = text.split("\n")
        start = next((number for number, line in enumerate(lines) if line.startswith("jobs:")), None)
        if start is None or not BLOCK.match(lines[start]):
            found.append((path, (start or 0) + 1, "put `jobs:` alone on its line, each job indented under it, so this lint can read their timeouts"))
            continue
        for number, name, keys in jobs(lines, start):
            minutes = keys.get("timeout-minutes", "")
            if ".github/workflows/" in keys.get("uses", ""):
                continue
            if not (re.fullmatch(r"[1-9][0-9]*", minutes) and int(minutes) <= MOST):
                found.append((path, number, f"job {name} has no timeout-minutes from 1 to {MOST}, so a hung step holds a runner for hours: "
                                            "give the job one a little over its slowest green run"))
    return found
