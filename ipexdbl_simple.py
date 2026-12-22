#!/usr/bin/env python3
"""
Spamhaus-only subset of the IPEX DBL.

Writes ipexdbl_simple.txt only when the download is healthy, otherwise the
previous file is kept and the run exits with an error.
"""

import argparse
import os
import re
import sys
import tempfile

import requests

URL = "https://www.spamhaus.org/drop/drop.txt"
FILENAME = "ipexdbl_simple.txt"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/92.0"

# Refuse to publish a list smaller than this fraction of the current one.
MIN_KEEP_RATIO = 0.5


def download_file(url):
    headers = {"User-Agent": USER_AGENT}  # Avoid download block

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()  # Raises HTTPError for bad responses
    except requests.exceptions.RequestException as e:
        print(f"Failed to download file from {url}. Error: {e}")
        return None

    content_type = response.headers.get("Content-Type", "").lower()
    if "html" in content_type or "<html" in response.text[:512].lower():
        print(f"Failed to download file from {url}. Error: got an HTML page, not a list")
        return None
    return response.text


def extract_ips(text):
    # This pattern matches IPv4 addresses but excludes those ending in .0.0 or .0.0/24
    ip_pattern = r'(?:\d{1,3}\.){3}(?!0\.0)(?:[1-9]\d*|0(?!$))(?:\/24)?'
    return re.findall(ip_pattern, text)


def read_existing_ips(filename):
    try:
        with open(filename) as fh:
            return set(fh.read().splitlines())
    except FileNotFoundError:
        return set()


def write_atomic(filename, ips):
    directory = os.path.dirname(os.path.abspath(filename))
    with tempfile.NamedTemporaryFile(
        "w", dir=directory, prefix="." + os.path.basename(filename), delete=False
    ) as fh:
        tmp_name = fh.name
        for ip in sorted(ips):
            fh.write(ip + "\n")
    os.replace(tmp_name, filename)


def save_ips(url, filename, force=False):
    file_content = download_file(url)
    if not file_content:
        print("ERROR: download failed, keeping the previous list untouched.")
        return 1

    unique_ips = set(extract_ips(file_content))
    if not unique_ips:
        print("ERROR: no addresses found, keeping the previous list untouched.")
        return 1

    existing_ips = read_existing_ips(filename)
    new_count, old_count = len(unique_ips), len(existing_ips)
    print(f"Old file has {old_count} unique IPs.")

    if old_count and new_count < old_count * MIN_KEEP_RATIO and not force:
        print(
            f"ERROR: new list ({new_count}) is less than {MIN_KEEP_RATIO:.0%} of the "
            f"current one ({old_count}). Refusing to shrink the list;\n"
            "       rerun with --force if this is really intended."
        )
        return 1

    write_atomic(filename, unique_ips)
    print(f"Saved {new_count} unique IP addresses to {filename}")
    print(f"Difference in number of IPs: {new_count - old_count:+d} (New: {new_count}, Old: {old_count})")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help=f"write the list even if it shrinks by more than {int(MIN_KEEP_RATIO * 100)} percent",
    )
    args = parser.parse_args()
    sys.exit(save_ips(URL, FILENAME, force=args.force))
