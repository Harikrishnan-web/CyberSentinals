"""Rebuild the bundled sample from the KDD 10% archive or a local copy."""
import csv
import gzip
import hashlib
import io
import random
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/5976042"
SHA = "8045aca0d84e70e622d1148d7df782496f6333bf6eb979a1b0837c42a9fd9561"
FIELDS = ["duration", "src_bytes", "dst_bytes", "failed_logins", "count", "srv_count", "serror_rate", "same_srv_rate", "dst_host_count"]
INDEX = [0, 4, 5, 10, 22, 23, 24, 28, 31]
CAP = {"normal": 1300, "neptune": 400, "smurf": 300, "back": 200, "satan": 180, "ipsweep": 150, "portsweep": 140}

def main():
    raw = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urlopen(URL, timeout=90).read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Source checksum differs")
    groups = {name: set() for name in CAP}
    for row in csv.reader(io.StringIO(gzip.decompress(raw).decode("ascii"))):
        family = row[-1].rstrip(".")
        if family in groups:
            groups[family].add(tuple(row[i] for i in INDEX))
    rng = random.Random(42)
    # Exclude ambiguous feature vectors shared by multiple labels.
    seen = set()
    ambiguous = set()
    for rows in groups.values():
        ambiguous.update(seen & rows)
        seen.update(rows)
    with (ROOT / "data/traffic.csv").open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(FIELDS + ["family", "split"])
        for name, group in groups.items():
            rows = sorted(group - ambiguous)
            rng.shuffle(rows)
            rows = rows[:CAP[name]]
            for i, row in enumerate(rows):
                split = "test" if name == "portsweep" or i < max(1, len(rows)//4) else "train"
                writer.writerow([*row, name, split])

if __name__ == "__main__":
    main()
