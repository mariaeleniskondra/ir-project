from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def read_records(path):
    record, field = {}, None
    with open(path, encoding="latin-1") as f:
        for line in f:
            line = line.rstrip()
            if not line:
                continue
            code = line[:2]
            if code.strip():                  # νέο πεδίο
                if code == "PN" and record:   # νέα εγγραφή
                    yield record
                    record = {}
                field = code
                record[field] = line[3:]
            elif field:                       # συνέχεια του προηγούμενου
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
    print(docs[0])