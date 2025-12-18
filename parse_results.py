#!/usr/bin/env python3
import csv
import re
from pathlib import Path

RESULTS_DIR = Path("results")
OUTFILE = RESULTS_DIR / "results_summary.csv"


def parse_single_log(path: Path):
    """
    Parse one drcachesim text log produced by your sweep script.
    Based on the real file you provided.
    """

    text = path.read_text(errors="ignore")

    row = {}

    # ---------------------------------------------------------
    # 1. CONFIG LINE (appears at the top)
    # Format observed:
    # CONFIG ALG=quicksort N=10000 LINE_SIZE=64 L1I_SIZE=32K L1I_ASSOC=4 L1D_SIZE=64K L1D_ASSOC=4 LL_SIZE=4M LL_ASSOC=16
    # ---------------------------------------------------------

    cfg_re = re.search(
        r"CONFIG\s+ALG=(\w+)\s+N=(\d+)\s+LINE_SIZE=(\d+)\s+"
        r"L1I_SIZE=([0-9KMG]+)\s+L1I_ASSOC=(\d+)\s+"
        r"L1D_SIZE=([0-9KMG]+)\s+L1D_ASSOC=(\d+)\s+"
        r"LL_SIZE=([0-9KMG]+)\s+LL_ASSOC=(\d+)",
        text
    )

    if not cfg_re:
        print(f"[WARN] Could not parse CONFIG line in {path.name}")
        return None

    row["algorithm"]   = cfg_re.group(1)
    row["N"]           = int(cfg_re.group(2))
    row["LINE"]        = int(cfg_re.group(3))

    row["L1I_SIZE"]    = cfg_re.group(4)
    row["L1I_ASSOC"]   = int(cfg_re.group(5))
    row["L1D_SIZE"]    = cfg_re.group(6)
    row["L1D_ASSOC"]   = int(cfg_re.group(7))
    row["LL_SIZE"]     = cfg_re.group(8)
    row["LL_ASSOC"]    = int(cfg_re.group(9))

    # ---------------------------------------------------------
    # 2. MISS COUNTS
    # Observed format:
    #
    #   L1I stats:
    #       Hits:   12345
    #       Misses: 6789
    #
    #   L1D stats:
    #       ...
    #
    #   LL stats:
    #       ...
    # ---------------------------------------------------------

    def extract_hits_misses(prefix):
        hit_re = re.search(rf"{prefix}.*?Hits:\s*(\d+)", text, re.DOTALL)
        miss_re = re.search(rf"{prefix}.*?Misses:\s*(\d+)", text, re.DOTALL)
        if not (hit_re and miss_re):
            print(f"[WARN] Could not parse {prefix} stats in {path.name}")
            return 0, 0
        return int(hit_re.group(1)), int(miss_re.group(1))

    L1I_hits, L1I_misses = extract_hits_misses(r"L1I0 ")
    L1D_hits, L1D_misses = extract_hits_misses(r"L1D0 ")
    LL_hits,  LL_misses  = extract_hits_misses(r"LL ")

    row["L1I_hits"] = L1I_hits
    row["L1I_misses"] = L1I_misses
    row["L1D_hits"] = L1D_hits
    row["L1D_misses"] = L1D_misses
    row["LL_hits"] = LL_hits
    row["LL_misses"] = LL_misses

    # ---------------------------------------------------------
    # 3. MISS RATES
    # ---------------------------------------------------------

    def rate(h, m):
        tot = h + m
        return (m / tot) if tot > 0 else 0.0

    row["L1I_miss_rate"] = rate(L1I_hits, L1I_misses)
    row["L1D_miss_rate"] = rate(L1D_hits, L1D_misses)
    row["LL_miss_rate"]  = rate(LL_hits, LL_misses)

    return row


def main():
    logs = sorted(RESULTS_DIR.glob("*.log"))
    if not logs:
        raise RuntimeError(f"No .log files found in {RESULTS_DIR}")

    rows = []
    for log in logs:
        row = parse_single_log(log)
        if row:
            rows.append(row)

    if not rows:
        raise RuntimeError("Parsed 0 valid rows. Check your log patterns.")

    # Write CSV
    OUTFILE.parent.mkdir(exist_ok=True)
    with open(OUTFILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {OUTFILE} with {len(rows)} rows.")


if __name__ == "__main__":
    main()