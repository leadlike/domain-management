import os
from pathlib import Path
from datetime import datetime, timezone
from email.utils import format_datetime
import xml.etree.ElementTree as ET

DEFAULT_OWNER_EMAIL = "halomotpaz@leadlike.fr"
ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM_NS = "http://www.w3.org/2005/Atom"

# Français uniquement pour l'instant (he / en désactivés).
CHANNEL_META = {
    "fr": {
        "title": "Halomot Paz — Histoires du soir",
        "link": "https://www.youtube.com/@Halomotpaz",
        "description": "Des histoires douces pour de beaux rêves. Contes courts et apaisants en français pour accompagner les enfants de 3 à 7 ans vers le sommeil.",
        "author": "Halomot Paz",
    },
}


def upsert_rss_episode(
    feed_path: Path,
    lang: str,
    story_id: str,
    title: str,
    description: str,
    mp3_url: str,
    file_size_bytes: int,
    duration_sec: int,
    cover_url: str,
    pub_dt: datetime | None = None,
) -> str:
    """Insère ou met à jour un épisode de manière déterministe en préservant pubDate."""
    # Adresse officielle du podcast (Apple y envoie le code de vérification).
    owner_email = os.getenv("PODCAST_OWNER_EMAIL", "").strip() or DEFAULT_OWNER_EMAIL

    feed_path.parent.mkdir(parents=True, exist_ok=True)
    ET.register_namespace("itunes", ITUNES_NS)
    ET.register_namespace("atom", ATOM_NS)

    guid_value = f"halomot-paz-{lang}-{story_id.zfill(3)}"
    meta = CHANNEL_META[lang]

    if feed_path.exists():
        tree = ET.parse(feed_path)
        root = tree.getroot()
        channel = root.find("channel")
    else:
        root = ET.Element("rss", {"version": "2.0"})
        channel = ET.SubElement(root, "channel")
        ET.SubElement(channel, "title").text = meta["title"]
        ET.SubElement(channel, "link").text = meta["link"]
        ET.SubElement(channel, "language").text = lang
        ET.SubElement(channel, "description").text = meta["description"]
        ET.SubElement(channel, f"{{{ITUNES_NS}}}author").text = meta["author"]
        ET.SubElement(channel, f"{{{ITUNES_NS}}}explicit").text = "false"
        ET.SubElement(channel, f"{{{ITUNES_NS}}}type").text = "episodic"

        owner = ET.SubElement(channel, f"{{{ITUNES_NS}}}owner")
        ET.SubElement(owner, f"{{{ITUNES_NS}}}name").text = meta["author"]
        ET.SubElement(owner, f"{{{ITUNES_NS}}}email").text = owner_email

        ET.SubElement(channel, f"{{{ITUNES_NS}}}image", {"href": cover_url})
        cat = ET.SubElement(channel, f"{{{ITUNES_NS}}}category", {"text": "Kids & Family"})
        ET.SubElement(cat, f"{{{ITUNES_NS}}}category", {"text": "Stories for Kids"})

    previous_pub_date = None
    existing_item = None
    for item in channel.findall("item"):
        g = item.find("guid")
        if g is not None and g.text == guid_value:
            existing_item = item
            break

    if existing_item is not None:
        old_pub = existing_item.find("pubDate")
        if old_pub is not None and old_pub.text:
            previous_pub_date = old_pub.text
        channel.remove(existing_item)

    item = ET.Element("item")
    ET.SubElement(item, "title").text = title
    ET.SubElement(item, "description").text = description
    if previous_pub_date and pub_dt is None:
        pub_date_str = previous_pub_date
    else:
        pub_date_str = format_datetime((pub_dt or datetime.now(timezone.utc)).astimezone(timezone.utc))
    ET.SubElement(item, "pubDate").text = pub_date_str

    guid_el = ET.SubElement(item, "guid", {"isPermaLink": "false"})
    guid_el.text = guid_value

    ET.SubElement(item, "enclosure", {
        "url": mp3_url,
        "length": str(file_size_bytes),
        "type": "audio/mpeg",
    })
    ET.SubElement(item, f"{{{ITUNES_NS}}}duration").text = str(duration_sec)
    ET.SubElement(item, f"{{{ITUNES_NS}}}explicit").text = "false"
    ET.SubElement(item, f"{{{ITUNES_NS}}}episodeType").text = "full"

    channel.append(item)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ", level=0)
    tree.write(feed_path, encoding="utf-8", xml_declaration=True)
    return guid_value
