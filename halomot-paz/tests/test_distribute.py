import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from scripts import distribute

CHANNELS = ["youtube", "facebook", "instagram", "telegram", "pinterest", "tiktok"]


def iso(delta_hours: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=delta_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_state(**over):
    state = {
        "story_id": "003",
        "language": "fr",
        "title": "Velou et le petit pont de bois",
        "description": "Une histoire du soir.",
        "production_status": "ready",
        "scheduled_publish_utc": iso(-1),  # heure déjà passée par défaut
        "teaser_mp4_url": "https://media.example/fr/003/teaser.mp4",
        "channels": {c: {"status": "pending", "id": None} for c in CHANNELS},
    }
    state.update(over)
    return state


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state_file = Path(self.tmp.name) / "003.json"

    def write(self, state):
        self.state_file.write_text(json.dumps(state), encoding="utf-8")

    def read(self):
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def run_engine(self, **kw):
        kw.setdefault("publish_enabled", True)
        distribute.process_story_state(self.state_file, **kw)


class TestSafety(Base):
    def test_dry_run_publishes_nothing(self):
        self.write(make_state())
        with mock.patch.object(distribute, "publish_youtube") as yt, \
             mock.patch.object(distribute, "publish_facebook_reel") as fb, \
             mock.patch.object(distribute, "publish_instagram_reel") as ig, \
             mock.patch.object(distribute, "publish_telegram") as tg:
            self.run_engine(publish_enabled=False)
        for m in (yt, fb, ig, tg):
            m.assert_not_called()

    def test_test_mode_uploads_private_only(self):
        self.write(make_state(test_mode=True))
        with mock.patch.object(distribute, "publish_youtube", return_value="vid1") as yt, \
             mock.patch.object(distribute, "publish_facebook_reel") as fb:
            self.run_engine(publish_enabled=False)
        self.assertTrue(yt.call_args.kwargs["test_private"])
        self.assertIsNone(yt.call_args.kwargs["publish_at_utc"])
        fb.assert_not_called()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "test_uploaded")

    def test_not_ready_story_is_skipped(self):
        self.write(make_state(production_status="pending"))
        with mock.patch.object(distribute, "publish_youtube") as yt:
            self.run_engine()
        yt.assert_not_called()


class TestYoutube(Base):
    def test_upload_sets_scheduled_not_published(self):
        self.write(make_state(scheduled_publish_utc=iso(+5)))
        with mock.patch.object(distribute, "publish_youtube", return_value="vid1"):
            self.run_engine()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "scheduled")

    def test_confirmation_error_keeps_scheduled_and_never_reuploads(self):
        state = make_state()
        state["channels"]["youtube"] = {"status": "scheduled", "id": "vid1", "url": "https://youtu.be/vid1"}
        self.write(state)
        with mock.patch.object(distribute, "is_youtube_public", side_effect=RuntimeError("réseau")), \
             mock.patch.object(distribute, "publish_youtube") as yt:
            self.run_engine()
            self.run_engine()
        yt.assert_not_called()
        yt_state = self.read()["channels"]["youtube"]
        self.assertEqual(yt_state["status"], "scheduled")
        self.assertIn("réseau", yt_state["last_error"])

    def test_published_only_when_public_confirmed(self):
        state = make_state()
        state["channels"]["youtube"] = {"status": "scheduled", "id": "vid1", "url": "https://youtu.be/vid1"}
        self.write(state)
        with mock.patch.object(distribute, "is_youtube_public", return_value=False):
            self.run_engine()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "scheduled")
        with mock.patch.object(distribute, "is_youtube_public", return_value=True):
            self.run_engine()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "published")


class TestMetaAndTelegram(Base):
    def test_nothing_before_publish_time(self):
        self.write(make_state(scheduled_publish_utc=iso(+5)))
        with mock.patch.object(distribute, "publish_youtube", return_value="vid1"), \
             mock.patch.object(distribute, "publish_facebook_reel") as fb, \
             mock.patch.object(distribute, "publish_instagram_reel") as ig, \
             mock.patch.object(distribute, "publish_telegram") as tg:
            self.run_engine()
        for m in (fb, ig, tg):
            m.assert_not_called()

    def test_telegram_waits_for_confirmed_public_youtube(self):
        state = make_state()
        state["channels"]["youtube"] = {"status": "scheduled", "id": "vid1", "url": "https://youtu.be/vid1"}
        self.write(state)
        with mock.patch.object(distribute, "is_youtube_public", return_value=False), \
             mock.patch.object(distribute, "publish_facebook_reel", return_value="fb1"), \
             mock.patch.object(distribute, "publish_instagram_reel", return_value="ig1"), \
             mock.patch.object(distribute, "publish_telegram", return_value="9") as tg:
            self.run_engine()
        tg.assert_not_called()

    def test_facebook_resumes_without_republishing(self):
        state = make_state()
        state["channels"]["youtube"] = {"status": "published", "id": "vid1", "url": "https://youtu.be/vid1"}
        self.write(state)

        calls = []

        def fake_fb(mp4_url, description, existing_video_id=None, on_published=None):
            calls.append(existing_video_id)
            if existing_video_id is None:
                on_published("fb1")  # Reel publié, puis la vérification expire
                raise TimeoutError("vérification trop longue")
            return existing_video_id

        with mock.patch.object(distribute, "publish_facebook_reel", side_effect=fake_fb), \
             mock.patch.object(distribute, "publish_instagram_reel", return_value="ig1"), \
             mock.patch.object(distribute, "publish_telegram", return_value="9"):
            self.run_engine()
            self.assertEqual(self.read()["channels"]["facebook"]["status"], "error")
            self.assertEqual(self.read()["channels"]["facebook"]["id"], "fb1")
            self.run_engine()
        self.assertEqual(calls, [None, "fb1"])  # le 2e passage ne republie pas
        self.assertEqual(self.read()["channels"]["facebook"]["status"], "published")

    def test_published_channels_are_never_rerun(self):
        state = make_state()
        for c in ("youtube", "facebook", "instagram", "telegram"):
            state["channels"][c] = {"status": "published", "id": "x", "url": "https://youtu.be/x"}
        self.write(state)
        with mock.patch.object(distribute, "publish_youtube") as yt, \
             mock.patch.object(distribute, "publish_facebook_reel") as fb, \
             mock.patch.object(distribute, "publish_instagram_reel") as ig, \
             mock.patch.object(distribute, "publish_telegram") as tg:
            self.run_engine()
        for m in (yt, fb, ig, tg):
            m.assert_not_called()


class TestNoDuplicates(Base):
    def test_interruption_after_publication_never_republishes(self):
        """Le job est coupé juste après l'envoi YouTube : l'état reste in_progress."""
        self.write(make_state(scheduled_publish_utc=iso(+5)))

        def killed(*a, **k):
            raise KeyboardInterrupt  # simule l'arrêt brutal du runner

        with mock.patch.object(distribute, "publish_youtube", side_effect=killed):
            with self.assertRaises(KeyboardInterrupt):
                self.run_engine()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "in_progress")

        with mock.patch.object(distribute, "publish_youtube", return_value="vid2") as yt:
            self.run_engine()
        yt.assert_not_called()  # aucune relance automatique
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "in_progress")

    def test_timeout_error_after_claim_is_retryable_only_via_error_status(self):
        self.write(make_state(scheduled_publish_utc=iso(+5)))
        with mock.patch.object(distribute, "publish_youtube", side_effect=TimeoutError("timeout")):
            self.run_engine()
        self.assertEqual(self.read()["channels"]["youtube"]["status"], "error")

    def test_concurrent_runner_that_lost_the_claim_aborts(self):
        self.write(make_state(scheduled_publish_utc=iso(+5)))
        other = make_state(scheduled_publish_utc=iso(+5))
        other["channels"]["youtube"] = {"status": "in_progress", "claimed_by": "autre-run-1"}
        with mock.patch.object(distribute, "publish_youtube") as yt:
            self.run_engine(reload=lambda: other)
        yt.assert_not_called()

    def test_two_simultaneous_runs_publish_once(self):
        """Deux exécuteurs sur le même état partagé : un seul envoie."""
        shared = {"state": make_state(scheduled_publish_utc=iso(+5))}
        dirs = []
        for _ in range(2):
            d = tempfile.TemporaryDirectory()
            self.addCleanup(d.cleanup)
            dirs.append(Path(d.name) / "003.json")

        def run(idx, run_id, sync_after_claim):
            f = dirs[idx]
            f.write_text(json.dumps(shared["state"]), encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_RUN_ID": run_id}):
                distribute.process_story_state(
                    f, publish_enabled=True,
                    on_save=lambda: shared.update(state=json.loads(f.read_text(encoding="utf-8"))),
                    reload=lambda: shared["state"],
                )

        with mock.patch.object(distribute, "publish_youtube", return_value="vid1") as yt:
            run(0, "A", True)   # A réserve, publie, sauvegarde
            run(1, "B", True)   # B relit l'état partagé : youtube déjà scheduled
        self.assertEqual(yt.call_count, 1)


class TestStatePersistence(Base):
    def test_on_save_called_after_each_channel(self):
        state = make_state()
        state["channels"]["youtube"] = {"status": "published", "id": "vid1", "url": "https://youtu.be/vid1"}
        self.write(state)
        saved = []
        with mock.patch.object(distribute, "publish_facebook_reel", return_value="fb1"), \
             mock.patch.object(distribute, "publish_instagram_reel", return_value="ig1"), \
             mock.patch.object(distribute, "publish_telegram", return_value="9"):
            self.run_engine(on_save=lambda: saved.append(self.read()["channels"]["facebook"]["status"]))
        self.assertGreaterEqual(len(saved), 3)  # facebook, instagram, telegram

    def test_atomic_write_leaves_no_tmp_and_survives_interruption(self):
        self.write({"a": 1})
        distribute.save_state_atomic(self.state_file, {"a": 2})
        self.assertEqual(self.read(), {"a": 2})
        self.assertFalse(self.state_file.with_name("003.json.tmp").exists())

        with mock.patch.object(os, "replace", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                distribute.save_state_atomic(self.state_file, {"a": 3})
        self.assertEqual(self.read(), {"a": 2})  # l'ancien fichier reste intact


if __name__ == "__main__":
    unittest.main()
