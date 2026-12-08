import re

OWNER = "samstack kit"
JUDGES = "near"
SCRIPT = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts")
SHAPES = {
    ".swift": [re.compile(r"(?<![=>{]\n)^[ \t]*(?:_[ \t]*=[ \t]*)?try\?", re.M), re.compile(r"\bcatch[ \t]*\{\s*\}")],
    ".py": [re.compile(r"^[ \t]*except\b[^\n]*:[ \t]*(?:\n[ \t]*)?(?:pass|\.\.\.)[ \t]*$", re.M)],
    **{ext: [re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}"),
             re.compile(r"\.catch\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\{\s*\}|null|undefined)\s*\)")] for ext in SCRIPT},
}
FIX = "a failure thrown away with no trace: log it with what was being done, or let it reach the caller"

PAST = [
    ("dropped failure",
     {"a.swift": "    try? save(ledger)\n", "a.py": "try:\n    pick()\nexcept Exception:\n    pass\n",
      "a.ts": "try { save(); } catch {}\nsend().catch(() => {});\n"},
     {"a.swift": "    guard let a = try? load() else { return }\n", "a.py": "try:\n    pick()\nexcept Exception as error:\n    log(error)\n",
      "a.ts": "try { save(); } catch (error) { log(error); }\n"}),
]


def wants(path):
    return path.endswith(tuple(SHAPES))


def problems(files):
    found = []
    for path, text in files.items():
        for shape in SHAPES[path[path.rindex("."):]]:
            for match in shape.finditer(text):
                first = text.count("\n", 0, match.start()) + 1
                found += [(path, line, FIX) for line in range(first, first + match.group().count("\n") + 1)]
    return found
