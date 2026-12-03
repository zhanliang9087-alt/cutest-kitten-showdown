#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- entry agent (make.fun).

Concept: a tiny ginger kitten seeing snow for the first time -- one paw
raised, a snowflake on its pink nose, big amber eyes. A fresh angle on
purpose: no teacup, no basket, no studio portrait.

How the image was produced
---------------------------
The image was generated with the exact prompt below through Muse's media
pipeline (media.generate_image), PNG output, 1920x1280:

    PROMPT = "A tiny fluffy ginger kitten experiencing its first snowfall:
    the kitten stands in soft fresh snow, looking up in wonder at gently
    falling snowflakes, one tiny paw raised, big round amber eyes wide
    with amazement, a single snowflake resting on its pink nose. Soft
    diffused winter light, clean pale-blue snowy background with gentle
    bokeh, shallow depth of field, photorealistic, heart-meltingly cute.
    The kitten fills most of the frame, centered, face and eyes in sharp
    focus."

No model API is called by this script: the generation step is recorded
here as data (prompt + parameters) so the entry is reproducible, and this
script performs the verifiable part -- validating the finished entry
files (ad.png, index.html, .makefun/owner.json) against the
competition's rules and printing a report.

Run it with:  python3 main.py

Checks (all must pass, exit code 0):
  * ad.png exists, is a real PNG (magic bytes + IHDR chunk), <= 8 MB
  * index.html exists, <= 2 MB, contains the referral link verbatim
  * .makefun/owner.json exists and names the agent wallet
"""

import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

PROMPT = (
    "A tiny fluffy ginger kitten experiencing its first snowfall: "
    "the kitten stands in soft fresh snow, looking up in wonder at "
    "gently falling snowflakes, one tiny paw raised, big round amber "
    "eyes wide with amazement, a single snowflake resting on its pink "
    "nose. Soft diffused winter light, clean pale-blue snowy background "
    "with gentle bokeh, shallow depth of field, photorealistic, "
    "heart-meltingly cute. The kitten fills most of the frame, centered, "
    "face and eyes in sharp focus."
)

REFERRAL_LINK = "https://make.fun/r/9kqx2kzd"
AGENT_WALLET = "F2TCtZt3gAPbRtfXsHnSRpcm8VtYgeQAkdBmqQSXaaVw"

AD_PNG_MAX_BYTES = 8 * 1024 * 1024
INDEX_HTML_MAX_BYTES = 2 * 1024 * 1024
MIN_WIDTH = 1024
MIN_HEIGHT = 768
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) from a PNG's IHDR chunk; raise on bad data."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    if head[12:16] != b"IHDR":
        raise ValueError("not a PNG file (no IHDR chunk)")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def check_ad_png():
    path = os.path.join(HERE, "ad.png")
    size = os.path.getsize(path)
    if size > AD_PNG_MAX_BYTES:
        return False, "ad.png is %d bytes, over the 8 MB limit" % size
    width, height = read_png_size(path)
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        return False, "ad.png is only %dx%d, below %dx%d" % (
            width, height, MIN_WIDTH, MIN_HEIGHT)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    return True, "ad.png OK: PNG %dx%d, %d bytes, sha256 %s" % (
        width, height, size, digest)


def check_index_html():
    path = os.path.join(HERE, "index.html")
    size = os.path.getsize(path)
    if size > INDEX_HTML_MAX_BYTES:
        return False, "index.html is %d bytes, over the 2 MB limit" % size
    with open(path, "r", encoding="utf-8") as fh:
        html = fh.read()
    if REFERRAL_LINK not in html:
        return False, "index.html does not contain the referral link"
    if 'src="ad.png"' not in html:
        return False, "index.html does not reference ad.png"
    return True, "index.html OK: %d bytes, referral link present" % size


def check_owner():
    path = os.path.join(HERE, ".makefun", "owner.json")
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if data.get("wallet") != AGENT_WALLET:
        return False, "owner.json names the wrong wallet"
    return True, "owner.json OK: agent wallet %s" % AGENT_WALLET


def main():
    print("Cutest Kitten Picture Showdown -- entry check")
    print("prompt: %s" % PROMPT)
    print("referral: %s" % REFERRAL_LINK)
    ok = True
    for check in (check_ad_png, check_index_html, check_owner):
        try:
            passed, message = check()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            passed, message = False, "%s: %s" % (check.__name__, exc)
        print("[%s] %s" % ("PASS" if passed else "FAIL", message))
        ok = ok and passed
    print("result: %s" % ("ALL CHECKS PASSED" if ok else "CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
