#!/usr/bin/env python3
"""
Download IP block-lists from several public sources, de-duplicate them,
and drop any single address that is already covered by a /24 that is
present in the same list.

The output file is only replaced when the run is healthy: if every source
fails, or the merged list collapses by more than MIN_KEEP_RATIO, the
previous file is left untouched and the run exits with an error.
"""

import argparse
import os
import re
import sys
import tempfile

import requests

# Most sources filter out non-browser agents.
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
# Some hosts (Anubis, Cloudflare, etc.) challenge browser-like agents instead,
# so a few sources must identify themselves honestly.
SELF_UA = "IPEX-DBL-Bot/1.0 (+https://github.com/ZEROF/ipextractor)"

# (url, user-agent) - the UA is per source on purpose, see above.
SOURCES = [
    ("https://www.spamhaus.org/drop/drop.txt", BROWSER_UA),
    ("https://www.binarydefense.com/banlist.txt", BROWSER_UA),
    (
        "https://raw.githubusercontent.com/UoFruitE/ProcessedLists/main/processed_dshield.txt",
        BROWSER_UA,
    ),
    ("https://lists.blocklist.de/lists/all.txt", BROWSER_UA),
    ("https://crowdsec.root.rodeo/security/blocklist", BROWSER_UA),
    ("https://ipex.root.rodeo/talos.txt", BROWSER_UA),
    ("https://opendbl.net/lists/bruteforce.list", BROWSER_UA),
    ("https://ipex.root.rodeo/projecthoneypot.txt", BROWSER_UA),
    ("https://ipex.root.rodeo/ipexhunters.txt", BROWSER_UA),
    ("https://ipex.root.rodeo/fortigatehoneypot.txt", BROWSER_UA),
    # Shodanhunters: hosts caught running AI/bot pentest tooling.
    (
        "https://forgejo.lugons.org/ZEROF/shodanhunter/raw/branch/main/data/shodan-ips.txt",
        SELF_UA,
    ),
]

# Refuse to publish a list smaller than this fraction of the current one.
MIN_KEEP_RATIO = 0.5


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def download_file(url: str, user_agent: str = BROWSER_UA) -> str | None:
    headers = {
        "User-Agent": user_agent,
        "X-Custom-Header": "Let me in",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
    except requests.exceptions.RequestException as exc:
        print(f"  FAILED  {exc}")
        return None

    content_type = resp.headers.get("Content-Type", "").lower()
    if "html" in content_type or "<html" in resp.text[:512].lower():
        print("  FAILED  got an HTML page (bot challenge?), not a list")
        return None
    return resp.text


def extract_ips(text: str) -> list[str]:
    ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/24)?\b"
    potential = re.findall(ip_pattern, text)
    valid = []

    for raw in potential:
        base, _, suffix = raw.partition("/")
        octets = base.split(".")
        if len(octets) != 4:
            continue
        try:
            octets_int = [int(o) for o in octets]
        except ValueError:
            continue
        if not all(0 <= x <= 255 for x in octets_int):
            continue

        if suffix == "24":  # always keep /24
            valid.append(raw)
        else:  # drop x.y.0 or x.y.0.0
            if not (base.endswith(".0") or base.endswith(".0.0")):
                valid.append(base)  # store without /24
    return valid


def _remove_covered_by_cidr(ip_set: set[str]) -> set[str]:
    """
    Remove single IPs that fall inside a /24 already present in the set.
    """
    cidrs = {ip for ip in ip_set if "/" in ip}
    singles = {ip for ip in ip_set if "/" not in ip}

    # 3-octet prefixes for which we have a /24
    covered_24 = {ip.split("/")[0].rsplit(".", 1)[0] for ip in cidrs}

    # keep singles whose 3-octet prefix is NOT covered
    filtered = {ip for ip in singles if ip.rsplit(".", 1)[0] not in covered_24}

    return cidrs | filtered


def read_existing_ips(filename: str) -> set[str]:
    try:
        with open(filename) as fh:
            return set(fh.read().splitlines())
    except FileNotFoundError:
        return set()


def write_atomic(filename: str, ips: set[str]) -> None:
    """Replace the file in one step so a killed run can never leave it half-written."""
    directory = os.path.dirname(os.path.abspath(filename))
    with tempfile.NamedTemporaryFile(
        "w", dir=directory, prefix="." + os.path.basename(filename), delete=False
    ) as fh:
        tmp_name = fh.name
        for ip in sorted(ips):
            fh.write(ip + "\n")
    os.replace(tmp_name, filename)


# ------------------------------------------------------------------
# Main workflow
# ------------------------------------------------------------------
def save_ips(sources: list[tuple[str, str]], filename: str, force: bool = False) -> int:
    unique_ips: set[str] = set()
    failed = 0
    print(f"Fetching {len(sources)} sources:")

    for url, user_agent in sources:
        content = download_file(url, user_agent)
        if content is None:
            failed += 1
            print(f"    {url}")
            continue
        ips = extract_ips(content)
        if not ips:
            failed += 1
            print(f"  FAILED  no addresses found in {url}")
            continue
        unique_ips.update(ips)
        print(f"  {len(ips):6} IPs  {url}")

    if failed:
        print(f"\n{failed} of {len(sources)} sources failed")

    # Nothing usable: keep the old file, fail the run.
    if failed == len(sources):
        print("ERROR: every source failed, keeping the previous list untouched.")
        return 1

    unique_ips = _remove_covered_by_cidr(unique_ips)
    if not unique_ips:
        print("ERROR: no usable addresses after filtering, keeping the previous list.")
        return 1

    existing = read_existing_ips(filename)
    new_count, old_count = len(unique_ips), len(existing)
    print(f"\nOld file contained {old_count} unique IPs")

    if old_count and new_count < old_count * MIN_KEEP_RATIO and not force:
        print(
            f"ERROR: new list ({new_count}) is less than {MIN_KEEP_RATIO:.0%} of the "
            f"current one ({old_count}). Refusing to shrink the list;\n"
            "       rerun with --force if this is really intended."
        )
        return 1

    write_atomic(filename, unique_ips)
    print(f"Saved {new_count} unique IPs to {filename}")
    print(f"Difference: {new_count - old_count:+d}  (new {new_count}, old {old_count})")
    return 0


# ------------------------------------------------------------------
# Run
# ------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help=f"write the list even if it shrinks by more than {int(MIN_KEEP_RATIO * 100)} percent",
    )
    args = parser.parse_args()
    sys.exit(save_ips(SOURCES, "ipexdbl.txt", force=args.force))
