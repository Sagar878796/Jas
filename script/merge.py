
import os
import urllib.request
from pathlib import Path

OUTPUT = Path("Combined.m3u")
MAX_SIZE = 20 * 1024 * 1024

urls = [
    u.strip()
    for u in os.environ.get("PLAYLIST_URLS", "").splitlines()
    if u.strip()
]

if not urls:
    raise SystemExit("ERROR: PLAYLIST_URLS secret is empty")

combined = []
success = 0

for url in urls:
    if not url.startswith(("https://", "http://")):
        raise SystemExit("Invalid playlist URL")

    print("Fetching playlist...")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read(MAX_SIZE + 1)

        if len(data) > MAX_SIZE:
            raise ValueError("Playlist exceeds 20 MB")

        content = data.decode("utf-8-sig").strip()

        if not content.startswith("#EXTM3U"):
            raise ValueError("Response is not a valid M3U")

        lines = content.splitlines()

        for line in lines:
            line = line.strip()
            if line and line != "#EXTM3U":
                combined.append(line)

        success += 1

    except Exception as error:
        raise SystemExit(f"Playlist fetch failed: {error}")

if not success or not combined:
    raise SystemExit("No playlist entries found")

OUTPUT.write_text(
    "#EXTM3U\n" + "\n".join(combined) + "\n",
    encoding="utf-8"
)

print("Combined.m3u created successfully")
print("Entries:", sum(
    line.startswith("#EXTINF:")
    for line in combined
))
