import re

OWNER = "samstack kit"
JUDGES = "tree"
LIST = "scripts/retired-words.tsv"
READS = re.compile(r"\.(?:md|txt|sh|py|yml|yaml|json|toml|html|js|jsx|ts|tsx|mjs|swift|go|rs)$")

PAST = [
    ("merge train",
     {LIST: "merge[ -]train\tthe merge train is retired: a pull request merges once its check passes\n", "README.md": "It joins the merge train.\n"},
     {LIST: "merge[ -]train\tthe merge train is retired: a pull request merges once its check passes\n", "README.md": "It merges.\n"}),
]


def wants(path):
    return path == LIST or bool(READS.search(path)) and not path.startswith(("scripts/lints/", "node_modules/", "vendor/"))


def problems(files):
    rows = [line.split("\t", 1) for line in files.get(LIST, "").split("\n") if line.strip()]
    if any(len(row) != 2 for row in rows):
        return [(LIST, 1, "write each row as `pattern<TAB>why it is retired and what to say instead`")]
    found = []
    for pattern, why in rows:
        retired = re.compile(pattern, re.I)
        for path, text in files.items():
            if path != LIST and retired.search(text):
                found += [(path, number, why) for number, line in enumerate(text.split("\n"), 1) if retired.search(line)]
    return found
