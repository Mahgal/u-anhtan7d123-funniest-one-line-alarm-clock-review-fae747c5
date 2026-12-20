"""Funniest One-Line Alarm Clock Review.

Draft thinking, kept with the entry so the joke's construction is
auditable. The brief wants a review of one exact clock, not a joke
about mornings: so the line opens like a store rating, names the one
feature that matters at 6:30 (the snooze button), and then turns.

First draft: "One star: the snooze button works perfectly, which is
exactly the problem, because it lets me fail in nine-minute
installments." It was close, but "fail" is abstract and "exactly the
problem" spends words the punchline needs. The revision swaps in the
star glyphs a real review carries, drops the filler clause, and lands
on "ruin my morning", which is concrete, self-inflicted, and funnier
because the clock did its job flawlessly. The nine-minute installment
is the specific detail: every snooze user knows that exact interval,
and "installments" makes lateness sound like a payment plan the
reviewer signed voluntarily.

Gate: 1 to 140 characters of UTF-8, one line. The audit layer below
(--selftest / --audit) re-derives length, anchors, clause shape and a
SHA-256 digest twice and demands byte-identical results, so the entry
that ships is the entry that was checked. No network, no clock, no
randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = (
    "★☆☆☆☆ The snooze button works flawlessly, which is the whole "
    "problem: it lets me wreck my morning in nine-minute installments."
)
LIMIT = 140
ANCHORS = ("snooze button", "flawlessly", "nine-minute", "installments")


def entry_line() -> str:
    """Return the review, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'★☆") for w in words]
    lengths = [len(w) for w in stripped if w]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped if w}),
    }


def punctuation_profile(line: str) -> dict:
    """One colon: verdict first, evidence after, nothing wasted."""
    return {
        "commas": line.count(","),
        "colons": line.count(":"),
        "periods": line.count("."),
        "hyphens": line.count("-"),
        "filled_stars": line.count("★"),
        "empty_stars": line.count("☆"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Split on the colon so setup and punchline stay visible."""
    setup, _, punch = line.partition(":")
    return {
        "setup_chars": len(setup.strip()),
        "punch_chars": len(punch.strip()),
        "setup": setup.strip(),
        "punch": punch.strip(),
    }


def anchor_check(line: str) -> dict:
    """Snooze button, flawless work, nine minutes: all must survive."""
    return {anchor: (anchor in line) for anchor in ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "utf8_bytes": len(line.encode("utf-8")),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    # Revision pass invariants: one filled star, four empty, and the
    # installment punchline must close the line, not open it.
    assert report_a["filled_stars"] == 1 and report_a["empty_stars"] == 4
    assert report_a["punch"].endswith("installments.")
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
