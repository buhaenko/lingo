#!/usr/bin/env python3
"""Write the latest release's version, size and SHA-256 into the site before it's deployed.

    scripts/stamp-site.py docs/index.html latest.json

latest.json is `gh api repos/{owner}/{repo}/releases/latest`.
"""
import json
import re
import sys

page, latest_file = sys.argv[1:]
release = json.load(open(latest_file))
dmg = next(a for a in release["assets"] if a["name"].endswith(".dmg"))

version = release["tag_name"].removeprefix("v")
size = f'{dmg["size"] / 1048576:.1f} MB'
sha = (dmg.get("digest") or "").removeprefix("sha256:")

html = open(page).read()

def fill(key, value):
    global html
    html = re.sub(rf'(<(\w+)[^>]*data-v="{key}"[^>]*>).*?(</\2>)', lambda m: m[1] + value + m[3], html)

fill("version", version)
fill("size", size)
if sha:
    fill("sha", sha)
html = re.sub(r'"softwareVersion": "[^"]*"', f'"softwareVersion": "{version}"', html)
html = re.sub(r'"fileSize": "[^"]*"', f'"fileSize": "{size}"', html)

open(page, "w").write(html)
print(f"site: v{version} · {size} · {sha[:12] or 'no checksum'}")
