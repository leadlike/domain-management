"""Point d'entrée : synchronise l'état depuis R2, traite chaque épisode, renvoie l'état vers R2.

Disposition dans R2 (tout est hors de public/) :
  private/state/fr/<story_id>.json        état de chaque épisode
  private/stories/fr/<story_id>/video.mp4 vidéo complète (envoi YouTube)
Le teaser Meta, lui, est public : public/fr/<story_id>/teaser.mp4
"""
import json
import os
import sys
from pathlib import Path

from scripts.distribute import process_story_state
from scripts.r2_store import R2Store

STATE_PREFIX = "private/state/fr/"
VIDEO_KEY = "private/stories/fr/{story_id}/video.mp4"


def run(store, workdir: Path, publish_enabled: bool, target_channel: str | None = None) -> None:
    for key in sorted(store.list_keys(STATE_PREFIX)):
        if not key.endswith(".json"):
            continue
        local_state = workdir / "state" / Path(key).name
        store.download(key, local_state)
        story_id = json.loads(local_state.read_text(encoding="utf-8")).get("story_id", Path(key).stem)

        def provide_video(story_id=story_id) -> Path:
            return store.download(
                VIDEO_KEY.format(story_id=story_id),
                workdir / "videos" / story_id / "video.mp4",
            )

        def push_state(key=key, local_state=local_state) -> None:
            store.upload_state(local_state, key)

        def reload_state(key=key) -> dict:
            # Relecture de l'état partagé dans R2 (détection d'un autre exécuteur).
            return json.loads(
                store.download(key, workdir / "state_check" / Path(key).name).read_text(encoding="utf-8")
            )

        process_story_state(
            local_state,
            target_channel=target_channel,
            publish_enabled=publish_enabled,
            video_provider=provide_video,
            on_save=push_state,
            reload=reload_state,
        )


if __name__ == "__main__":
    enabled = os.getenv("PUBLISH_ENABLED", "false").strip().lower() == "true"
    channel = os.getenv("TARGET_CHANNEL", "").strip() or None
    run(R2Store.from_env(), Path("work"), enabled, channel)
    sys.exit(0)
