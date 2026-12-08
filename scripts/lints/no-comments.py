import _comments

OWNER = "samstack kit"
JUDGES = "lines"
FIX = ("a new comment: put the why in the commit message and rename or extract until the code says it; "
       "delete this line by hand. Only a licence header, an outside quirk with its link, "
       "and what a tool reads stay")

PAST = [
    ("jsx", {"a.tsx": "const a = 1; // why\n"}, {"a.tsx": "<p>See https://example.com or src/* only</p>;\n"}),
    ("narration",
     {"src/a.ts": "// Each kind keeps its own bucket.\nexport const order = 1;\n", "a.sh": "# why\necho hi\n"},
     {"src/a.ts": "export const tieOrder = 1;\nconst home = \"https://example.com/\";\n", "a.sh": "#!/bin/sh\necho \"#1\"\n"}),
]


def wants(path):
    return _comments.may_read(path) and not any(part in _comments.SKIP_DIRS for part in path.split("/"))


def problems(files):
    found = []
    for path, text in files.items():
        try:
            spans = _comments.find(path, text)
        except Exception as error:
            found.append((path, 1, f"couldn't be read for comments, so fix its syntax: {error}"))
            continue
        for start, end in _comments.removable(spans):
            first = _comments.line_of(text, start)
            last = _comments.line_of(text, max(end - 1, start))
            found += [(path, line, FIX) for line in range(first, last + 1)]
    return found
