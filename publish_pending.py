"""Phase 2: publish the post prepared by main.py (runs after the image is pushed to GitHub)."""
import sys
import time
from pathlib import Path

import requests

import post_instagram


def wait_until_public(url, tries=20):
    for _ in range(tries):
        if requests.head(url, timeout=15).status_code == 200:
            return True
        time.sleep(6)
    return False


def main():
    pending = Path("pending_post.txt")
    if not pending.exists():
        sys.exit("Nothing to publish (pending_post.txt missing).")
    image_url, caption = pending.read_text(encoding="utf-8").split("\n", 1)

    if not wait_until_public(image_url):
        sys.exit(f"Image not publicly reachable: {image_url}. Is the repo public?")

    post_id = post_instagram.publish(image_url, caption)
    print("Published, Instagram media id:", post_id)
    pending.unlink()


if __name__ == "__main__":
    main()
