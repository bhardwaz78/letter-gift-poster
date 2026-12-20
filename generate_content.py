"""Pick today's Letter Gift post from content_bank.json (free), or generate one with the Claude API if the bank is empty and a key is set."""
import json
import os
import random
from datetime import date
from pathlib import Path

import config

HISTORY = Path("history.json")

SAMPLE = {
    "pre": "Some feelings deserve",
    "emph": "more than a text.",
    "post": "",
    "greeting": "Dear you,",
    "body": [
        "I've typed this a hundred times and deleted it every time.",
        "You made the hard days softer, and I never told you properly.",
        "So this one, I'm writing down.",
    ],
    "signoff": "Always, me",
    "caption": "Some words are too special to disappear in a chat. Write yours and send it as a little gift box that opens line by line. Link in bio.",
    "pillar": "sample",
}


def load_history():
    if HISTORY.exists():
        return json.loads(HISTORY.read_text(encoding="utf-8"))
    return []


def save_history(history):
    HISTORY.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")


def pick_pillar(history):
    used = [h.get("pillar") for h in history[-len(config.CONTENT_PILLARS):]]
    fresh = [p for p in config.CONTENT_PILLARS if p not in used]
    return random.choice(fresh or config.CONTENT_PILLARS)


def headline_of(data):
    return " ".join(p for p in (data["pre"], data["emph"], data["post"]) if p)


def generate(dry_run=False):
    history = load_history()
    bank_path = Path("content_bank.json")
    if bank_path.exists():
        bank = json.loads(bank_path.read_text(encoding="utf-8"))
        done = {h.get("headline") for h in history}
        for item in bank:
            if headline_of(item) not in done:
                return dict(item)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        if dry_run:
            return dict(SAMPLE)
        raise SystemExit("Content bank is empty and no ANTHROPIC_API_KEY set. Add more posts to content_bank.json.")

    import anthropic

    client = anthropic.Anthropic()
    pillar = pick_pillar(history)
    recent = [h["headline"] for h in history[-30:]]

    prompt = f"""You write Instagram posts for "Letter Gift" (lettergifts.in), a small Indian gift service. A person writes a short personal letter, pays Rs 19, and the receiver opens it from an animated gift box that reveals the words line by line. It is sent as a link on WhatsApp. It is digital, not a physical letter.

Brand voice: intimate, sentimental, quietly vulnerable. Short plain sentences. Real, specific, never cheesy. Core idea: a text message is not enough for the feelings that matter.

Write ONE post on this theme: "{pillar}".

Return JSON with these fields:
- "pre", "emph", "post": a headline split in three parts that read as one sentence. "emph" is shown in script, 1 to 3 words. "post" may be empty. Max 12 words in total.
- "greeting": e.g. "Dear you,".
- "body": a list of 2 to 4 short lines of the sample letter (each max 10 words).
- "signoff": e.g. "Always, me".
- "caption": 2 to 3 short sentences, warm and plain, ending with "Write yours, link in bio." At most one emoji. No hashtags.

Avoid repeating these recent headlines: {json.dumps(recent, ensure_ascii=False)}
Write in English. Return ONLY valid JSON."""

    resp = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=700,
        messages=[{"role": "user", "content": prompt}],
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    data = json.loads(text)
    data["pillar"] = pillar
    return data


def record(data):
    history = load_history()
    history.append({"date": date.today().isoformat(), "headline": headline_of(data), "pillar": data["pillar"]})
    save_history(history[-365:])
