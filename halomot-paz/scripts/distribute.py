import os
import json
import time
import requests
from pathlib import Path
from datetime import datetime, timezone
from typing import Callable, Optional

GRAPH_API_VERSION = "v21.0"


def save_state_atomic(state_file: Path, state: dict) -> None:
    """Écriture atomique : fichier temporaire, puis os.replace()."""
    tmp_path = state_file.with_name(state_file.name + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(state, indent=2, ensure_ascii=False))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, state_file)


def is_publish_time_reached(state: dict) -> bool:
    scheduled = datetime.fromisoformat(state["scheduled_publish_utc"].replace("Z", "+00:00"))
    return datetime.now(timezone.utc) >= scheduled


def is_youtube_public(video_id: str) -> bool:
    """Confirmation réelle : l'endpoint oEmbed ne répond 200 que si la vidéo est publique."""
    r = requests.get(
        "https://www.youtube.com/oembed",
        params={"url": f"https://youtu.be/{video_id}", "format": "json"},
        timeout=15,
    )
    return r.status_code == 200


# --- PUBLISHER YOUTUBE (PROGRAMMATION PUBLIQUE + ENFANTS + VOIX SYNTHÉTIQUE) ---
def publish_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    lang: str,
    publish_at_utc: Optional[str],
    has_synthetic_voice: bool = True,
    test_private: bool = False,
) -> str:
    # Imports tardifs : les tests n'ont pas besoin des bibliothèques Google.
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    token_json = os.getenv(f"YT_TOKEN_JSON_{lang.upper()}")
    if not token_json:
        raise RuntimeError(f"Secret YT_TOKEN_JSON_{lang.upper()} manquant.")

    creds = Credentials.from_authorized_user_info(
        json.loads(token_json),
        ["https://www.googleapis.com/auth/youtube.upload"],
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    status = {
        "privacyStatus": "private",
        "selfDeclaredMadeForKids": True,
        # Si l'API refuse ce champ (erreur 400), supprimer cette ligne et prévenir le propriétaire.
        "containsSyntheticMedia": has_synthetic_voice,
        "license": "youtube",
    }
    if not test_private:
        status["publishAt"] = publish_at_utc  # ISO 8601 UTC, ex. "2026-12-08T17:30:00Z"

    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "24",
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": status,
    }
    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = req.next_chunk()
    return response["id"]


# --- PUBLISHER FACEBOOK REELS (REPRISE SANS DOUBLON) ---
def publish_facebook_reel(
    mp4_url: str,
    description: str,
    existing_video_id: Optional[str] = None,
    on_published: Optional[Callable[[str], None]] = None,
) -> str:
    page_id = os.getenv("FACEBOOK_PAGE_ID")
    token = os.getenv("META_FACEBOOK_TOKEN") or os.getenv("META_ACCESS_TOKEN")
    base = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/video_reels"

    if existing_video_id:
        # Reprise : le Reel est déjà publié, on ne refait que la vérification.
        video_id = existing_video_id
    else:
        init_r = requests.post(base, data={"upload_phase": "start", "access_token": token}, timeout=30)
        init_r.raise_for_status()
        video_id = init_r.json()["video_id"]

        up_r = requests.post(
            f"https://rupload.facebook.com/video-upload/{GRAPH_API_VERSION}/{video_id}",
            headers={"Authorization": f"OAuth {token}", "file_url": mp4_url},
            timeout=120,
        )
        up_r.raise_for_status()

        fin_r = requests.post(
            base,
            data={
                "upload_phase": "finish",
                "video_id": video_id,
                "video_state": "PUBLISHED",
                "description": description,
                "access_token": token,
            },
            timeout=30,
        )
        fin_r.raise_for_status()
        if on_published:
            on_published(video_id)  # enregistre l'identifiant AVANT la vérification

    # Vérification effective du traitement sur les serveurs Facebook
    for _ in range(15):
        chk = requests.get(
            f"https://graph.facebook.com/{GRAPH_API_VERSION}/{video_id}",
            params={"fields": "status", "access_token": token},
            timeout=15,
        )
        chk.raise_for_status()
        v_status = chk.json().get("status", {}).get("video_status")
        if v_status == "ready":
            return video_id
        if v_status == "error":
            raise RuntimeError(f"Échec encodage Facebook Reel {video_id}: {chk.json()}")
        time.sleep(4)

    raise TimeoutError(f"Délai dépassé lors de la vérification du Reel Facebook {video_id}")


# --- PUBLISHER INSTAGRAM REELS ---
def publish_instagram_reel(mp4_url: str, caption: str) -> str:
    ig_id = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID")
    token = os.getenv("META_INSTAGRAM_TOKEN") or os.getenv("META_ACCESS_TOKEN")
    base = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_id}"

    c_r = requests.post(
        f"{base}/media",
        data={
            "media_type": "REELS",
            "video_url": mp4_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": token,
        },
        timeout=30,
    )
    c_r.raise_for_status()
    creation_id = c_r.json()["id"]

    for _ in range(20):
        s_r = requests.get(
            f"https://graph.facebook.com/{GRAPH_API_VERSION}/{creation_id}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=15,
        )
        s_r.raise_for_status()
        payload = s_r.json()
        code = payload.get("status_code")
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise RuntimeError(f"Erreur encodage Instagram ({creation_id}): {payload}")
        time.sleep(5)
    else:
        raise TimeoutError(f"Délai dépassé sur le conteneur Instagram {creation_id}")

    p_r = requests.post(
        f"{base}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=30,
    )
    p_r.raise_for_status()
    return p_r.json()["id"]


# --- PUBLISHER TELEGRAM ---
def publish_telegram(text_message: str) -> str:
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHANNEL_ID")
    resp = requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        json={"chat_id": chat_id, "text": text_message, "disable_web_page_preview": False},
        timeout=20,
    )
    resp.raise_for_status()
    return str(resp.json()["result"]["message_id"])


# --- MOTEUR CENTRAL D'EXÉCUTION IDEMPOTENT ---
def process_story_state(
    state_file: Path,
    target_channel: Optional[str] = None,
    publish_enabled: bool = False,
    video_provider: Optional[Callable[[], Path]] = None,
    on_save: Optional[Callable[[], None]] = None,
    reload: Optional[Callable[[], dict]] = None,
) -> None:
    """Traite un épisode.

    publish_enabled : False par défaut. Sans lui, aucune publication n'est tentée
                      (sauf un envoi YouTube PRIVÉ si state["test_mode"] est vrai).
    video_provider  : fonction qui renvoie le chemin local de la vidéo complète.
    on_save         : appelée après chaque écriture locale (envoi de l'état vers R2).
    """
    state = json.loads(state_file.read_text(encoding="utf-8"))
    if state.get("production_status") != "ready":
        return

    channels = state["channels"]
    lang = state["language"]
    story_dir = state_file.parent

    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def save() -> None:
        save_state_atomic(state_file, state)
        if on_save:
            on_save()

    def should_run(ch: str, statuses=("pending", "error")) -> bool:
        if target_channel and ch != target_channel:
            return False
        return channels.get(ch, {}).get("status") in statuses

    def fail(ch: str, exc: Exception) -> None:
        channels.setdefault(ch, {})["status"] = "error"
        channels[ch]["last_error"] = str(exc)
        save()

    def video_path() -> Path:
        return video_provider() if video_provider else story_dir / "video.mp4"

    run_id = os.getenv("GITHUB_RUN_ID", "local") + "-" + os.getenv("GITHUB_RUN_ATTEMPT", "1")

    def claim(ch: str) -> bool:
        """Réserve l'action AVANT de l'exécuter (au plus une fois).

        Le statut "in_progress" est écrit (et envoyé vers R2) avant l'appel externe.
        Si le job est coupé (timeout, interruption) juste après la publication, le statut
        reste "in_progress" : le canal n'est JAMAIS relancé automatiquement, il faut le
        vérifier à la main. Si `reload` est fourni, on relit l'état partagé pour détecter
        un autre exécuteur qui aurait réservé le même canal.
        """
        channels[ch] = {**channels.get(ch, {}), "status": "in_progress",
                        "claimed_by": run_id, "claimed_at": now_iso()}
        save()
        if reload:
            fresh = reload().get("channels", {}).get(ch, {})
            if fresh.get("claimed_by") != run_id:
                print(f"[abandon] {ch} réservé par un autre exécuteur ({fresh.get('claimed_by')}).")
                return False
        return True

    for _ch, _info in channels.items():
        if _info.get("status") == "in_progress":
            print(f"[à vérifier à la main] {state_file.name} : {_ch} est resté 'in_progress' "
                  f"depuis {_info.get('claimed_at')} (aucune relance automatique).")

    # --- Mode test : un seul envoi YouTube PRIVÉ, rien d'autre, jamais public ---
    if state.get("test_mode"):
        if should_run("youtube"):
            try:
                yt_id = publish_youtube(
                    video_path=video_path(),
                    title=state["title"],
                    description=state["description"],
                    tags=state.get("tags", []),
                    lang=lang,
                    publish_at_utc=None,
                    has_synthetic_voice=state.get("synthetic_voice", True),
                    test_private=True,
                )
                channels["youtube"] = {
                    "status": "test_uploaded",
                    "id": yt_id,
                    "url": f"https://youtu.be/{yt_id}",
                    "updated_at": now_iso(),
                }
                save()
            except Exception as exc:
                fail("youtube", exc)
        return

    if not publish_enabled:
        print(f"[dry-run] {state_file.name} : PUBLISH_ENABLED n'est pas activé, aucune publication.")
        return

    due = is_publish_time_reached(state)
    teaser_url = state.get("teaser_mp4_url")
    teaser_caption = state.get("teaser_description", state["description"])

    # 1. YouTube : envoi programmé (statut "scheduled", pas encore "published")
    if should_run("youtube") and claim("youtube"):
        try:
            yt_id = publish_youtube(
                video_path=video_path(),
                title=state["title"],
                description=state["description"],
                tags=state.get("tags", []),
                lang=lang,
                publish_at_utc=state["scheduled_publish_utc"],
                has_synthetic_voice=state.get("synthetic_voice", True),
            )
            channels["youtube"] = {
                "status": "scheduled",
                "id": yt_id,
                "url": f"https://youtu.be/{yt_id}",
                "updated_at": now_iso(),
            }
            save()
        except Exception as exc:
            fail("youtube", exc)

    # 2. YouTube : confirmation publique après l'heure programmée
    if due and should_run("youtube", ("scheduled",)):
        try:
            if is_youtube_public(channels["youtube"]["id"]):
                channels["youtube"]["status"] = "published"
                channels["youtube"]["updated_at"] = now_iso()
                save()
        except Exception as exc:
            # Le statut reste "scheduled" : jamais de ré-envoi de la vidéo.
            channels["youtube"]["last_error"] = str(exc)
            save()

    # 3. Facebook Reels (teaser, après l'heure de publication, reprise sans doublon)
    if due and should_run("facebook", ("pending", "error", "publishing")):
        try:
            if not teaser_url:
                raise RuntimeError("teaser_mp4_url manquant")
            fb_state = channels.get("facebook", {})

            def remember_facebook(video_id: str) -> None:
                channels["facebook"] = {"status": "publishing", "id": video_id, "updated_at": now_iso()}
                save()

            fb_id = publish_facebook_reel(
                teaser_url,
                teaser_caption,
                existing_video_id=fb_state.get("id"),
                on_published=remember_facebook,
            )
            channels["facebook"] = {"status": "published", "id": fb_id, "updated_at": now_iso()}
            save()
        except Exception as exc:
            fail("facebook", exc)

    # 4. Instagram Reels (teaser, après l'heure de publication)
    if due and should_run("instagram") and claim("instagram"):
        try:
            if not teaser_url:
                raise RuntimeError("teaser_mp4_url manquant")
            ig_id = publish_instagram_reel(teaser_url, teaser_caption)
            channels["instagram"] = {"status": "published", "id": ig_id, "updated_at": now_iso()}
            save()
        except Exception as exc:
            fail("instagram", exc)

    # 5. Telegram : seulement quand YouTube est confirmé public
    if (due and should_run("telegram")
            and channels.get("youtube", {}).get("status") == "published"
            and claim("telegram")):
        try:
            yt_url = channels["youtube"]["url"]
            msg = f"🌙 {state['title']}\n\nL'histoire du soir est disponible :\n{yt_url}"
            msg_id = publish_telegram(msg)
            channels["telegram"] = {"status": "published", "id": msg_id, "updated_at": now_iso()}
            save()
        except Exception as exc:
            fail("telegram", exc)
