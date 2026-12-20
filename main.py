"""Phase 1 of the daily run: pick content, render the card, write pending_post.txt.

  python main.py --dry-run    # renders locally, queues nothing
  python main.py              # used by GitHub Actions; publish_pending.py runs afterwards
"""
import argparse
import os
from datetime import date

import config
import generate_content
import render_card


def build_caption(data):
    return f"{data['caption']}\n\n.\n.\n{' '.join(config.BASE_HASHTAGS)}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = generate_content.generate(dry_run=args.dry_run)
    name = f"{date.today().isoformat()}.jpg"
    path = render_card.render(data, f"images/{name}")
    caption = build_caption(data)
    print("HEADLINE:", generate_content.headline_of(data))
    print("CAPTION:\n" + caption)
    print("IMAGE:", path)

    if args.dry_run:
        print("Dry run: nothing queued.")
        return

    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    image_url = f"https://raw.githubusercontent.com/{repo}/{branch}/images/{name}"

    generate_content.record(data)
    with open("pending_post.txt", "w", encoding="utf-8") as f:
        f.write(f"{image_url}\n{caption}")


if __name__ == "__main__":
    main()
