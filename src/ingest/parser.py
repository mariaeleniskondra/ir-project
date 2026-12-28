import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

FIELDS = {"PN", "RN", "AN", "AU", "TI", "SO", "MJ", "MN", "AB", "EX", "RF", "CT"}


def read_lines(path):
    raw = path.read_bytes()
    text = bytes(b & 0x7F for b in raw).decode("ascii")          # σβήνει το 8ο bit
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)         # κρυφοί χαρακτήρες
    return text.split("\n")


def read_records(path):
    record, field = {}, None
    for line in read_lines(path):
        line = line.rstrip()
        if not line:
            continue
        code = line[:2]
        if code in FIELDS and line[2:3] in ("", " "):   # νέο πεδίο
            if code == "PN" and record:                 # νέα εγγραφή
                yield record
                record = {}
            field = code
            record[field] = line[3:]
        elif field:                                     # συνέχεια
            record[field] += " " + line.strip()
    if record:
        yield record


def clean(text):
    return " ".join(text.split())


def parse_documents():
    for path in sorted(DATA_DIR.glob("cf7*")):
        for r in read_records(path):
            yield {
                "doc_id": int(r["RN"]),
                "title": clean(r.get("TI", "")),
                "abstract": clean(r.get("AB") or r.get("EX", "")),
                "subjects": clean(r.get("MJ", "") + " " + r.get("MN", "")),
            }


if __name__ == "__main__":
    docs = list(parse_documents())
    print("Έγγραφα:", len(docs))
    print("Χωρίς περίληψη:", sum(not d["abstract"] for d in docs))
    for d in docs:
        if d["doc_id"] in (124, 1150):
            print("\n", d["doc_id"], d["abstract"])