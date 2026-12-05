import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from scripts.generate_rss import upsert_rss_episode


def add(feed, story_id="1", title="Titre", pub_dt=None):
    return upsert_rss_episode(
        feed_path=feed, lang="fr", story_id=story_id, title=title, description="d",
        mp3_url="https://media.example/fr/001/audio.mp3", file_size_bytes=1000,
        duration_sec=150, cover_url="https://media.example/cover.jpg", pub_dt=pub_dt,
    )


class TestRss(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.feed = Path(self.tmp.name) / "feed.xml"
        patcher = mock.patch.dict(os.environ, {"PODCAST_OWNER_EMAIL": "owner@example.com"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_guid_is_deterministic_and_no_duplicate(self):
        self.assertEqual(add(self.feed), "halomot-paz-fr-001")
        add(self.feed, title="Titre modifié")
        items = ET.parse(self.feed).getroot().find("channel").findall("item")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].find("title").text, "Titre modifié")

    def test_pubdate_is_preserved_on_update(self):
        add(self.feed, pub_dt=datetime(2026, 12, 1, 17, 30, tzinfo=timezone.utc))
        before = ET.parse(self.feed).getroot().find("channel/item/pubDate").text
        add(self.feed, title="Autre titre")
        after = ET.parse(self.feed).getroot().find("channel/item/pubDate").text
        self.assertEqual(before, after)

    def test_official_owner_email_is_default(self):
        with mock.patch.dict(os.environ, {"PODCAST_OWNER_EMAIL": ""}):
            add(self.feed)
        xml = self.feed.read_text(encoding="utf-8")
        self.assertIn("halomotpaz@leadlike.fr", xml)
        self.assertNotIn("contact@halomotpaz.com", xml)

    def test_only_french_channel_is_active(self):
        with self.assertRaises(KeyError):
            upsert_rss_episode(
                feed_path=self.feed, lang="he", story_id="1", title="t", description="d",
                mp3_url="https://m/x.mp3", file_size_bytes=1, duration_sec=1, cover_url="https://m/c.jpg",
            )


if __name__ == "__main__":
    unittest.main()
