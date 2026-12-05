import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from scripts import distribute, main
from scripts.r2_store import R2Store


class FakeStore:
    """Faux R2 en mémoire."""

    def __init__(self, objects):
        self.objects = dict(objects)
        self.uploads = []

    def list_keys(self, prefix):
        return [k for k in self.objects if k.startswith(prefix)]

    def download(self, key, dest: Path):
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = self.objects[key]
        dest.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return dest

    def upload_state(self, src: Path, key: str):
        if key.startswith("public/"):
            raise ValueError("public interdit")
        self.objects[key] = src.read_text(encoding="utf-8")
        self.uploads.append(key)


def state_json():
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return json.dumps({
        "story_id": "003", "language": "fr", "title": "T", "description": "D",
        "production_status": "ready", "scheduled_publish_utc": past,
        "teaser_mp4_url": "https://media.example/fr/003/teaser.mp4",
        "channels": {c: {"status": "pending", "id": None}
                     for c in ("youtube", "facebook", "instagram", "telegram")},
    })


class TestMain(unittest.TestCase):
    def test_state_is_synced_to_r2_after_each_step(self):
        store = FakeStore({
            "private/state/fr/003.json": state_json(),
            "private/stories/fr/003/video.mp4": b"fake-video",
        })
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(distribute, "publish_youtube", return_value="vid1") as yt, \
             mock.patch.object(distribute, "is_youtube_public", return_value=True), \
             mock.patch.object(distribute, "publish_facebook_reel", return_value="fb1"), \
             mock.patch.object(distribute, "publish_instagram_reel", return_value="ig1"), \
             mock.patch.object(distribute, "publish_telegram", return_value="9"):
            main.run(store, Path(tmp), publish_enabled=True)
            self.assertTrue(yt.call_args.kwargs["video_path"].exists())
        final = json.loads(store.objects["private/state/fr/003.json"])
        self.assertEqual({c: v["status"] for c, v in final["channels"].items()},
                         {"youtube": "published", "facebook": "published",
                          "instagram": "published", "telegram": "published"})
        self.assertGreaterEqual(len(store.uploads), 4)

    def test_second_run_publishes_nothing_again(self):
        store = FakeStore({
            "private/state/fr/003.json": state_json(),
            "private/stories/fr/003/video.mp4": b"fake-video",
        })
        patches = dict(
            publish_youtube=mock.Mock(return_value="vid1"),
            is_youtube_public=mock.Mock(return_value=True),
            publish_facebook_reel=mock.Mock(return_value="fb1"),
            publish_instagram_reel=mock.Mock(return_value="ig1"),
            publish_telegram=mock.Mock(return_value="9"),
        )
        with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(distribute, **patches):
            main.run(store, Path(tmp), publish_enabled=True)
            main.run(store, Path(tmp), publish_enabled=True)
        for name in ("publish_youtube", "publish_facebook_reel", "publish_instagram_reel", "publish_telegram"):
            self.assertEqual(patches[name].call_count, 1, name)

    def test_state_can_never_be_written_under_public(self):
        store = R2Store(client=mock.Mock(), bucket="b")
        with self.assertRaises(ValueError):
            store.upload_state(Path("x.json"), "public/state.json")


if __name__ == "__main__":
    unittest.main()
