OWNER = "samstack kit"
JUDGES = "changed"
DOCS = ("CONTRIBUTING.md", "docs/CONTRIBUTING.md")
CEILING = 4000

PAST = [("sixty kilobytes", {DOCS[0]: "x" * 59779}, {DOCS[0]: "x" * 3587})]


def wants(path):
    return path in DOCS


def problems(files):
    return [(path, 1, f"holds {len(text.encode())} bytes, over its {CEILING}: every agent reads this file whole, so make the new rule "
                      "a lint, type or loop whose message names the fix, or leave what the code says to the code")
            for path, text in files.items() if len(text.encode()) > CEILING]
