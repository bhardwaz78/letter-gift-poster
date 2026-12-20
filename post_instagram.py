"""Publish an image to Instagram through the official Graph API (lettergifts.in only: the token belongs to that page)."""
import os
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"


def _check(resp):
    if not resp.ok:
        raise RuntimeError(f"Instagram API error {resp.status_code}: {resp.text}")
    return resp.json()


def publish(image_url, caption):
    ig_id = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]

    container = _check(requests.post(
        f"{GRAPH}/{ig_id}/media",
        data={"image_url": image_url, "caption": caption, "access_token": token},
        timeout=60,
    ))["id"]

    for _ in range(20):
        status = _check(requests.get(
            f"{GRAPH}/{container}",
            params={"fields": "status_code", "access_token": token},
            timeout=30,
        ))["status_code"]
        if status == "FINISHED":
            break
        if status == "ERROR":
            raise RuntimeError("Instagram could not process the image")
        time.sleep(5)

    return _check(requests.post(
        f"{GRAPH}/{ig_id}/media_publish",
        data={"creation_id": container, "access_token": token},
        timeout=60,
    ))["id"]
