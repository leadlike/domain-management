#!/usr/bin/env python3
"""Generates the static pages of sites/toodsuite.com/public (FR, EN, HE).

The site itself has no build step: the generated HTML files are committed.
This script only keeps the three languages aligned. Usage:
    python3 -I toodsuite/scripts/build_site.py          # writes the pages
    python3 -I toodsuite/scripts/build_site.py --check  # fails if committed pages differ
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2] / "sites" / "toodsuite.com" / "public"
ORIGIN = "https://toodsuite.com"  # {{SITE_ORIGIN}}
LANGS = ["fr", "en", "he"]
PAGES = ["", "how-it-works/", "open-code/", "hosted/", "security/", "legal/"]
P_REPO = '<span class="ph">{{REPO_URL}}</span>'
P_LICENSE = '<a href="https://www.gnu.org/licenses/agpl-3.0.html" hreflang="en"><bdi>GNU AGPL-3.0</bdi></a>'
P_PUBLISHER = '<bdi>Metaktech Ltd.</bdi>'
P_CONTACT = '<a href="mailto:contact@toodsuite.com"><bdi>contact@toodsuite.com</bdi></a>'

QUICKSTART = """<pre><code>cd toodsuite/services/cloudflare-worker
npm ci
cp .dev.vars.example .dev.vars
npm test
npm run dev   # http://localhost:8787</code></pre>"""

UI = {
    "fr": {
        "dir": "ltr", "locale": "fr_FR", "name": "Français", "skip": "Aller au contenu",
        "nav": ["Fonctionnement", "Code ouvert", "Service hébergé", "Sécurité"],
        "navlabel": "Navigation principale", "langlabel": "Langue",
        "status": "v0.1, mode test (dry run) : rien n'est encore publié.",
        "foot": ["Mentions légales et confidentialité", "Sécurité", "Code ouvert"],
        "foottext": "ToodSuite · code ouvert, sans information de connexion.",
    },
    "en": {
        "dir": "ltr", "locale": "en_US", "name": "English", "skip": "Skip to content",
        "nav": ["How it works", "Open code", "Hosted service", "Security"],
        "navlabel": "Main navigation", "langlabel": "Language",
        "status": "v0.1, dry run: nothing is published yet.",
        "foot": ["Legal notice and privacy", "Security", "Open code"],
        "foottext": "ToodSuite · open code, no connection details.",
    },
    "he": {
        "dir": "rtl", "locale": "he_IL", "name": "עברית", "skip": "דילוג לתוכן",
        "nav": ["איך זה עובד", "קוד פתוח", "שירות מנוהל", "אבטחה"],
        "navlabel": "ניווט ראשי", "langlabel": "שפה",
        "status": "גרסה <bdi>v0.1</bdi>, מצב בדיקה (<bdi>dry run</bdi>): שום דבר עדיין לא מתפרסם.",
        "foot": ["מידע משפטי ופרטיות", "אבטחה", "קוד פתוח"],
        "foottext": "<bdi>ToodSuite</bdi> · קוד פתוח, ללא פרטי התחברות.",
    },
}

ROLES = {
    "fr": [("training", "Équipe de formation"), ("educator", "Enseignant ou formateur"), ("creator", "Créateur de contenu"), ("multibrand", "Entreprise multi-marques"), ("developer", "Développeur ou intégrateur"), ("other", "Autre")],
    "en": [("training", "Training team"), ("educator", "Educator"), ("creator", "Content creator"), ("multibrand", "Multi-brand business"), ("developer", "Developer or integrator"), ("other", "Other")],
    "he": [("training", "צוות הדרכה"), ("educator", "מחנך או מדריך"), ("creator", "יוצר תוכן"), ("multibrand", "עסק עם כמה מותגים"), ("developer", "מפתח או אינטגרטור"), ("other", "אחר")],
}

FORM = {
    "fr": dict(title="Rejoindre la liste d'attente", notice="Ouverture prochaine : la liste d'attente n'est pas encore ouverte. Le formulaire ne transmet rien pour l'instant.",
               email="Adresse e-mail", role="Votre profil", choose="Choisir…", langs="Langues nécessaires", msg="Message (facultatif)",
               consent='J\'accepte que ToodSuite conserve ces informations pour me prévenir de l\'ouverture, selon la <a href="/fr/legal/#privacy">politique de confidentialité</a>.',
               submit="Rejoindre la liste", hp="Ne pas remplir ce champ", sending="Envoi…", ok="Merci, votre inscription est enregistrée.",
               invalid="Vérifiez l'adresse e-mail, le profil et le consentement.", error="L'envoi n'a pas abouti. Réessayez plus tard."),
    "en": dict(title="Join the waitlist", notice="Opening soon: the waitlist is not open yet. The form sends nothing for now.",
               email="Email address", role="Your role", choose="Choose…", langs="Languages needed", msg="Message (optional)",
               consent='I agree that ToodSuite keeps this information to tell me when the service opens, as described in the <a href="/en/legal/#privacy">privacy policy</a>.',
               submit="Join the waitlist", hp="Leave this field empty", sending="Sending…", ok="Thank you, you are on the list.",
               invalid="Check the email address, the role and the consent box.", error="Sending failed. Please try again later."),
    "he": dict(title="הצטרפות לרשימת ההמתנה", notice="בקרוב: רשימת ההמתנה עדיין לא פתוחה. הטופס לא שולח שום דבר בינתיים.",
               email="כתובת דוא״ל", role="התפקיד שלך", choose="בחירה…", langs="שפות נדרשות", msg="הודעה (לא חובה)",
               consent='אני מסכים/ה ש־<bdi>ToodSuite</bdi> תשמור את המידע הזה כדי לעדכן אותי כשהשירות ייפתח, כמתואר ב<a href="/he/legal/#privacy">מדיניות הפרטיות</a>.',
               submit="הצטרפות לרשימה", hp="נא לא למלא שדה זה", sending="שולח…", ok="תודה, ההרשמה נשמרה.",
               invalid="נא לבדוק את כתובת הדוא״ל, התפקיד והסכמה.", error="השליחה נכשלה. נא לנסות שוב מאוחר יותר."),
}
LOCALE_NAMES = {"fr": ["Français", "Anglais", "Hébreu", "Arabe"], "en": ["French", "English", "Hebrew", "Arabic"], "he": ["צרפתית", "אנגלית", "עברית", "ערבית"]}


def form(lang):
    f = FORM[lang]
    roles = "".join(f'<option value="{v}">{t}</option>' for v, t in ROLES[lang])
    checks = "".join(f'<label><input type="checkbox" name="locales" value="{c}"> {n}</label>' for c, n in zip(["fr", "en", "he", "ar"], LOCALE_NAMES[lang]))
    return f"""<form class="wl" action="/api/waitlist" method="post" novalidate data-sending="{f['sending']}" data-ok="{f['ok']}" data-invalid="{f['invalid']}" data-error="{f['error']}">
  <p class="notice" id="wl-notice">{f['notice']}</p>
  <fieldset disabled><legend class="sr">{f['title']}</legend>
    <div><label for="wl-email">{f['email']}</label><input id="wl-email" type="email" name="email" autocomplete="email" required maxlength="254"></div>
    <div><label for="wl-role">{f['role']}</label><select id="wl-role" name="role" required><option value="">{f['choose']}</option>{roles}</select></div>
    <fieldset><legend>{f['langs']}</legend><div class="checks">{checks}</div></fieldset>
    <div><label for="wl-msg">{f['msg']}</label><textarea id="wl-msg" name="message" maxlength="1000"></textarea></div>
    <div class="hp" aria-hidden="true"><label for="wl-website">{f['hp']}</label><input id="wl-website" type="text" name="website" tabindex="-1" autocomplete="off"></div>
    <input type="hidden" name="t" value="">
    <label class="consent"><input type="checkbox" name="consent" value="yes" required> <span>{f['consent']}</span></label>
    <button class="btn primary" type="submit">{f['submit']}</button>
  </fieldset>
  <p class="msg" role="status" aria-live="polite"></p>
</form>"""


def roadmap(lang):
    t = {
        "fr": (["Facebook, Instagram, YouTube", "SoundCloud", "Apple Podcasts, Spotify", "TikTok", "Snapchat"], "d'abord", "ensuite", "Phase"),
        "en": (["Facebook, Instagram, YouTube", "SoundCloud", "Apple Podcasts, Spotify", "TikTok", "Snapchat"], "first", "next", "Phase"),
        "he": (["<bdi>Facebook, Instagram, YouTube</bdi>", "<bdi>SoundCloud</bdi>", "<bdi>Apple Podcasts, Spotify</bdi>", "<bdi>TikTok</bdi>", "<bdi>Snapchat</bdi>"], "ראשון", "בהמשך", "שלב"),
    }[lang]
    items = []
    for i, ch in enumerate(t[0], 1):
        cls, tag = ("first", t[1]) if i == 1 else ("next", t[2])
        items.append(f'<li class="{cls}"><span class="node" aria-hidden="true">{i}</span><span><strong>{t[3]} {i}</strong><span class="tag">{tag}</span><span class="ch">{ch}</span></span></li>')
    return '<ol class="roadmap">' + "".join(items) + "</ol>"


# ---------------------------------------------------------------- per-page content
C = {}

C["fr"] = {
    "": dict(
        title="ToodSuite : publier pour plusieurs marques sans jamais les mélanger",
        desc="ToodSuite applique l'identité et les garde-fous de chaque marque avant de planifier ses publications. Code ouvert ou service hébergé (liste d'attente).",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div>
  <h1>Un moteur, plusieurs marques, zéro mélange.</h1>
  <p class="lead">ToodSuite reçoit une demande de contenu, applique l'identité et les règles de la marque concernée, puis prépare sa diffusion sur les canaux de cette marque, et d'aucune autre.</p>
  <div class="btns"><a class="btn primary" href="/fr/open-code/">Télécharger le code</a><a class="btn" href="/fr/hosted/#waitlist">Rejoindre la liste d'attente</a></div>
</div><img src="/assets/hero.svg" alt="Un noyau central relié à plusieurs canaux par des routes séparées" width="560" height="420"></div></div>
<section class="block alt" aria-labelledby="how"><div class="wrap">
  <h2 id="how">Comment ça marche</h2>
  <ol class="steps">
    <li><h3>Profil de marque</h3><p>Ton, vouvoiement ou tutoiement, palette, langues, fuseau horaire, termes interdits et domaines autorisés, dans un fichier par marque.</p></li>
    <li><h3>Contrôles avant envoi</h3><p>Liens vers le bon site, formats de chaque canal, hashtags, allégations interdites et consignes cachées dans le texte.</p></li>
    <li><h3>Visuels et voix du studio</h3><p>Images, voix et vidéos sont produites à part, avec le kit de la marque, puis rangées dans son espace. Les médias existants passent d'abord.</p></li>
    <li><h3>Statut clair</h3><p>Chaque demande reçoit un statut lisible : information manquante, en attente de validation, planifiée, exportée.</p></li>
  </ol>
  <p style="margin-block-start:1.25rem"><a href="/fr/how-it-works/">Le fonctionnement en détail</a></p>
</div></section>
<section class="block" aria-labelledby="road"><div class="wrap">
  <h2 id="road">Canaux, une phase à la fois</h2>
  <p class="lead">Chaque marque ouvre ses canaux dans cet ordre. Une phase ne s'ouvre qu'après la précédente.</p>
  {roadmap("fr")}
  <img class="wide-img" src="/assets/channels.svg" alt="Un article décliné en image, en vidéo verticale et en audio" width="720" height="160" loading="lazy">
</div></section>
<section class="block alt" aria-labelledby="guard"><div class="wrap">
  <h2 id="guard">Garde-fous</h2>
  <div class="grid">
    <div class="card"><h3>Isolation des marques</h3><p>Accès, secrets, stockage et liens séparés par marque. Un lien ou un visuel d'une autre marque bloque l'envoi.</p></div>
    <div class="card"><h3>Validation humaine</h3><p>Les marques sensibles passent toujours par une validation humaine, même en envoi immédiat.</p></div>
    <div class="card"><h3>Connexions officielles directes</h3><p>Les API officielles des plateformes, avec votre propre application. Aucun intermédiaire payant.</p></div>
    <div class="card"><h3>Aucun contournement</h3><p>Double authentification, CAPTCHA et codes de vérification restent saisis par une personne.</p></div>
    <div class="card"><h3>Offres gratuites d'abord</h3><p>Offres gratuites et traitements groupés en priorité. Aucune dépense sans accord explicite.</p></div>
    <div class="card"><h3>Aucun secret dans le code</h3><p>Les jetons vivent dans les secrets Cloudflare de l'opérateur, jamais dans le dépôt ni dans les réponses.</p></div>
  </div>
</div></section>"""),
    "how-it-works/": dict(
        title="Fonctionnement : de la demande à l'export | ToodSuite",
        desc="Demande, règles de marque, plan média, validation, puis planification ou export. Les statuts de ToodSuite expliqués simplement.",
        body=lambda L: """
<div class="wrap hero"><h1>De la demande à l'export</h1>
<p class="lead">Chaque demande suit le même chemin. Rien ne part sans avoir passé les règles de sa marque.</p>
<ol class="flow" aria-label="Étapes"><li>Demande</li><li class="sep" aria-hidden="true">→</li><li>Règles de marque</li><li class="sep" aria-hidden="true">→</li><li>Plan média</li><li class="sep" aria-hidden="true">→</li><li>Validation</li><li class="sep" aria-hidden="true">→</li><li>Planification ou export</li></ol></div>
<section class="block alt" aria-labelledby="steps"><div class="wrap prose">
  <h2 id="steps">Les cinq étapes</h2>
  <ol>
    <li><strong>Demande.</strong> Un sujet, une langue, les canaux visés et la marque (<code>brand_id</code>, par exemple <code>brd_exemple_fr</code>).</li>
    <li><strong>Règles de marque.</strong> Le moteur vérifie le ton, les termes interdits, les allégations, les liens et les formats de chaque canal.</li>
    <li><strong>Plan média.</strong> S'il manque une image, une voix ou une vidéo, le moteur décrit ce qu'il faut produire. Le studio le produit avec le kit de la marque.</li>
    <li><strong>Validation.</strong> Une personne relit. Pour les marques sensibles, cette étape ne peut pas être sautée.</li>
    <li><strong>Planification ou export.</strong> La publication est datée dans le fuseau de la marque.</li>
  </ol>
</div></section>
<section class="block" aria-labelledby="st"><div class="wrap">
  <h2 id="st">Les statuts, en clair</h2>
  <ul class="statuses">
    <li><span class="chip in">Information manquante</span><span>Il manque quelque chose : un visuel, un champ du profil de marque, une réponse. La demande indique quoi.</span></li>
    <li><span class="chip gate">En attente de validation</span><span>Une règle ou la marque exige l'accord d'une personne avant d'aller plus loin.</span></li>
    <li><span class="chip sch">Planifiée</span><span>La publication a une date et une heure dans le fuseau de la marque.</span></li>
    <li><span class="chip exp">Exportée</span><span>Les fichiers prêts à publier et le calendrier ont été remis à l'équipe.</span></li>
  </ul>
</div></section>
<section class="block alt" aria-labelledby="p1"><div class="wrap prose">
  <h2 id="p1">Phase 1 : export d'abord</h2>
  <p>En phase 1, ToodSuite exporte des fichiers prêts à publier (textes, visuels, vidéos, sous-titres séparés) et un calendrier. Votre équipe publie elle-même. La publication directe sur les canaux viendra ensuite, canal par canal, une fois chaque connexion vérifiée.</p>
  <p>Aujourd'hui, le moteur est en version <code>v0.1</code>, en mode test : il contrôle et prépare tout, mais ne publie rien.</p>
</div></section>"""),
    "open-code/": dict(
        title="Code ouvert : télécharger ToodSuite | ToodSuite",
        desc="Ce que contient le code ouvert de ToodSuite, ce qu'il ne contient pas, et comment le lancer en local.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>Le code, ouvert</h1>
<p class="lead">Installez ToodSuite sur votre propre compte Cloudflare et gardez tout chez vous.</p>
<p>Dépôt : {P_REPO}<br>Licence : {P_LICENSE}</p></div>
<img src="/assets/download.svg" alt="Une fenêtre de code et une flèche de téléchargement" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="in"><div class="wrap two">
  <div class="panel"><h2 id="in">Ce que contient le téléchargement</h2><ul>
    <li>Le contrat d'API OpenAPI 3.1</li><li>Les schémas JSON générés depuis ce contrat</li><li>Le Worker Cloudflare en TypeScript</li><li>Des profils de marque d'exemple</li><li>Les tests automatisés</li></ul></div>
  <div class="panel"><h2>Ce qu'il ne contient pas</h2><ul>
    <li>Aucune clé, aucun jeton, aucun mot de passe</li><li>Aucune configuration réelle de marque ou de compte</li><li>Aucun identifiant de Page réel : les exemples sont fictifs, comme <code>fb_page_100000000001</code></li></ul></div>
</div></section>
<section class="block" aria-labelledby="qs"><div class="wrap prose">
  <h2 id="qs">Démarrage local</h2>
  <p>Avec Node.js installé, depuis le dossier du code :</p>
  {QUICKSTART}
  <p>Les valeurs de <code>.dev.vars.example</code> sont neutres. Vos propres secrets se posent avec <code>wrangler secret put</code>, jamais dans un fichier commité.</p>
</div></section>"""),
    "hosted/": dict(
        title="Service hébergé : liste d'attente | ToodSuite",
        desc="Le service hébergé ToodSuite, pour qui il est conçu, ce qui reste chez l'opérateur, et la liste d'attente.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>Le service hébergé</h1>
<p class="lead">Pour publier pour plusieurs marques sans rien installer. Le service n'est pas encore ouvert : inscrivez-vous sur la liste d'attente dès qu'elle ouvrira.</p></div>
<img src="/assets/signup.svg" alt="Trois étapes : créer sa marque, connecter ses comptes, valider" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="for"><div class="wrap two">
  <div class="panel"><h2 id="for">Pour qui</h2><ul><li>Équipes de formation</li><li>Enseignants et formateurs</li><li>Créateurs de contenu</li><li>Entreprises qui gèrent plusieurs marques</li></ul></div>
  <div class="panel"><h2>Ce qui reste chez l'opérateur</h2><ul><li>La configuration privée de chaque marque</li><li>Les clés et jetons de connexion</li><li>Toute action payante, toujours soumise à accord</li></ul>
  <p style="margin-block-start:1rem;color:var(--muted)">Vous connectez vos comptes vous-même, depuis les pages officielles des plateformes.</p></div>
</div></section>
<section class="block" aria-labelledby="waitlist"><div class="wrap">
  <h2 id="waitlist">{FORM["fr"]["title"]}</h2>
  {form("fr")}
</div></section>"""),
    "security/": dict(
        title="Sécurité et confidentialité | ToodSuite",
        desc="Isolation des marques, secrets par marque, validations humaines, traitement des contenus non fiables et données de la liste d'attente.",
        body=lambda L: """
<div class="wrap hero"><h1>Sécurité et confidentialité</h1><p class="lead">Les garde-fous sont dans le code, pas dans une option.</p></div>
<section class="block alt"><div class="wrap prose">
  <h2>Isolation des marques</h2>
  <p>Chaque requête porte un <code>brand_id</code>. Un jeton d'accès ne voit que les marques qui lui sont attribuées. Les fichiers de chaque marque sont rangés sous son propre préfixe de stockage. Un lien vers le domaine d'une autre marque, ou un visuel produit pour une autre marque, bloque l'envoi.</p>
  <h2>Secrets par marque</h2>
  <p>Les jetons des plateformes vivent dans les secrets Cloudflare de l'opérateur, nommés <code>&lt;BASE&gt;__&lt;BRAND_ID&gt;</code>, par exemple <code>META_PAGE_TOKEN__BRD_EXEMPLE_FR</code>. Ils ne sont jamais écrits dans le code, jamais renvoyés par l'API et masqués dans les journaux. Une date de renouvellement à 90 jours est suivie pour chaque jeton.</p>
  <h2>Validations humaines</h2>
  <p>Une marque peut exiger une validation humaine avant tout envoi. Dans ce cas, même une demande d'envoi immédiat attend l'accord d'une personne. Double authentification, CAPTCHA et codes de vérification ne sont jamais automatisés.</p>
  <h2>Contenus non fiables</h2>
  <p>Le texte d'une demande est traité comme une donnée, jamais comme une instruction. Une consigne cachée dans un brief est signalée et bloque l'envoi.</p>
  <h2>Données de la liste d'attente</h2>
  <p>Seules les informations du formulaire sont gardées : e-mail, profil, langues, message et date du consentement. Elles servent uniquement à prévenir de l'ouverture et sont supprimées au plus tard 12 mois après l'ouverture du service, ou plus tôt sur demande. Aucun cookie, aucune mesure d'audience. <a href="/fr/legal/#privacy">Politique de confidentialité</a>.</p>
</div></section>"""),
    "legal/": dict(
        title="Mentions légales et confidentialité | ToodSuite",
        desc="Éditeur, hébergeur, politique de confidentialité de la liste d'attente et contact.",
        body=lambda L: f"""
<div class="wrap hero"><h1>Mentions légales et confidentialité</h1></div>
<section class="block alt"><div class="wrap prose">
  <h2 id="notice">Mentions légales</h2>
  <table class="t"><tbody>
    <tr><th scope="row">Éditeur</th><td>{P_PUBLISHER}, Israël</td></tr>
    <tr><th scope="row">Hébergeur</th><td>Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, États-Unis</td></tr>
    <tr><th scope="row">Contact</th><td>{P_CONTACT}</td></tr>
  </tbody></table>
  <h2 id="privacy">Politique de confidentialité (liste d'attente)</h2>
  <ul>
    <li><strong>Données collectées :</strong> adresse e-mail, profil, langues souhaitées, message facultatif, date du consentement.</li>
    <li><strong>Finalité :</strong> vous prévenir de l'ouverture du service hébergé. Rien d'autre.</li>
    <li><strong>Base légale :</strong> votre consentement, que vous pouvez retirer à tout moment.</li>
    <li><strong>Stockage :</strong> base de données Cloudflare D1 de l'opérateur. Aucun transfert à un tiers, aucun outil de marketing, aucun CRM.</li>
    <li><strong>Durée :</strong> jusqu'à 12 mois après l'ouverture du service, ou jusqu'au retrait de votre consentement.</li>
    <li><strong>Vos droits :</strong> accès, rectification, effacement, opposition, en écrivant à {P_CONTACT}. Vous pouvez aussi saisir la CNIL.</li>
    <li><strong>Cookies :</strong> aucun. Aucune mesure d'audience.</li>
  </ul>
</div></section>"""),
}

C["en"] = {
    "": dict(
        title="ToodSuite: publish for many brands without ever mixing them",
        desc="ToodSuite applies each brand's identity and guardrails before scheduling its posts. Open code or hosted service (waitlist).",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div>
  <h1>One engine, many brands, zero mixing.</h1>
  <p class="lead">ToodSuite receives a content request, applies the identity and rules of the brand it belongs to, then prepares it for that brand's channels, and no one else's.</p>
  <div class="btns"><a class="btn primary" href="/en/open-code/">Download the code</a><a class="btn" href="/en/hosted/#waitlist">Join the waitlist</a></div>
</div><img src="/assets/hero.svg" alt="A central core linked to several channels by separate routes" width="560" height="420"></div></div>
<section class="block alt" aria-labelledby="how"><div class="wrap">
  <h2 id="how">How it works</h2>
  <ol class="steps">
    <li><h3>Brand profile</h3><p>Tone, form of address, palette, languages, time zone, banned terms and allowed domains, in one file per brand.</p></li>
    <li><h3>Checks before sending</h3><p>Links to the right site, each channel's formats, hashtags, banned claims and instructions hidden in the text.</p></li>
    <li><h3>Visuals and voice from the studio</h3><p>Images, voice and video are made separately with the brand's kit, then stored in its own space. Existing media come first.</p></li>
    <li><h3>Clear status</h3><p>Every request gets a readable status: needs input, waiting for approval, scheduled, exported.</p></li>
  </ol>
  <p style="margin-block-start:1.25rem"><a href="/en/how-it-works/">How it works, in detail</a></p>
</div></section>
<section class="block" aria-labelledby="road"><div class="wrap">
  <h2 id="road">Channels, one phase at a time</h2>
  <p class="lead">Each brand opens its channels in this order. A phase opens only after the previous one.</p>
  {roadmap("en")}
  <img class="wide-img" src="/assets/channels.svg" alt="One article turned into an image, a vertical video and audio" width="720" height="160" loading="lazy">
</div></section>
<section class="block alt" aria-labelledby="guard"><div class="wrap">
  <h2 id="guard">Guardrails</h2>
  <div class="grid">
    <div class="card"><h3>Brand isolation</h3><p>Access, secrets, storage and links are separate per brand. A link or visual from another brand blocks the send.</p></div>
    <div class="card"><h3>Human approval</h3><p>Sensitive brands always go through human approval, even for immediate sends.</p></div>
    <div class="card"><h3>Direct official connections</h3><p>The platforms' official APIs, with your own app. No paid middleman.</p></div>
    <div class="card"><h3>No bypass</h3><p>Two-factor authentication, CAPTCHA and verification codes are always entered by a person.</p></div>
    <div class="card"><h3>Free tiers first</h3><p>Free tiers and batch jobs first. No spending without explicit approval.</p></div>
    <div class="card"><h3>No secrets in code</h3><p>Tokens live in the operator's Cloudflare secrets, never in the repository or in responses.</p></div>
  </div>
</div></section>"""),
    "how-it-works/": dict(
        title="How it works: from request to export | ToodSuite",
        desc="Request, brand rules, media plan, approval, then schedule or export. ToodSuite statuses explained in plain words.",
        body=lambda L: """
<div class="wrap hero"><h1>From request to export</h1>
<p class="lead">Every request follows the same path. Nothing leaves without passing its brand's rules.</p>
<ol class="flow" aria-label="Steps"><li>Request</li><li class="sep" aria-hidden="true">→</li><li>Brand rules</li><li class="sep" aria-hidden="true">→</li><li>Media plan</li><li class="sep" aria-hidden="true">→</li><li>Approval</li><li class="sep" aria-hidden="true">→</li><li>Schedule or export</li></ol></div>
<section class="block alt" aria-labelledby="steps"><div class="wrap prose">
  <h2 id="steps">The five steps</h2>
  <ol>
    <li><strong>Request.</strong> A topic, a language, the target channels and the brand (<code>brand_id</code>, for example <code>brd_example_en</code>).</li>
    <li><strong>Brand rules.</strong> The engine checks tone, banned terms, claims, links and each channel's formats.</li>
    <li><strong>Media plan.</strong> If an image, a voice track or a video is missing, the engine describes what to make. The studio makes it with the brand's kit.</li>
    <li><strong>Approval.</strong> A person reviews. For sensitive brands this step cannot be skipped.</li>
    <li><strong>Schedule or export.</strong> The post gets a date in the brand's time zone.</li>
  </ol>
</div></section>
<section class="block" aria-labelledby="st"><div class="wrap">
  <h2 id="st">Statuses, in plain words</h2>
  <ul class="statuses">
    <li><span class="chip in">Needs input</span><span>Something is missing: a visual, a brand profile field, an answer. The request says what.</span></li>
    <li><span class="chip gate">Waiting for approval</span><span>A rule or the brand requires a person's approval before going further.</span></li>
    <li><span class="chip sch">Scheduled</span><span>The post has a date and time in the brand's time zone.</span></li>
    <li><span class="chip exp">Exported</span><span>Ready-to-post files and the calendar have been handed to the team.</span></li>
  </ul>
</div></section>
<section class="block alt" aria-labelledby="p1"><div class="wrap prose">
  <h2 id="p1">Phase 1: export first</h2>
  <p>In phase 1, ToodSuite exports ready-to-post files (copy, visuals, videos, separate subtitles) and a calendar. Your team posts them. Direct publishing to channels comes later, channel by channel, once each connection is verified.</p>
  <p>Today the engine is at <code>v0.1</code>, in dry run: it checks and prepares everything, but publishes nothing.</p>
</div></section>"""),
    "open-code/": dict(
        title="Open code: download ToodSuite | ToodSuite",
        desc="What the ToodSuite open code contains, what it does not, and how to run it locally.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>The code, open</h1>
<p class="lead">Install ToodSuite on your own Cloudflare account and keep everything in house.</p>
<p>Repository: {P_REPO}<br>License: {P_LICENSE}</p></div>
<img src="/assets/download.svg" alt="A code window and a download arrow" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="in"><div class="wrap two">
  <div class="panel"><h2 id="in">What the download contains</h2><ul>
    <li>The OpenAPI 3.1 contract</li><li>JSON Schemas generated from that contract</li><li>The Cloudflare Worker in TypeScript</li><li>Example brand profiles</li><li>Automated tests</li></ul></div>
  <div class="panel"><h2>What it does not contain</h2><ul>
    <li>No key, no token, no password</li><li>No real brand or account configuration</li><li>No real Page id: examples are fake, like <code>fb_page_100000000001</code></li></ul></div>
</div></section>
<section class="block" aria-labelledby="qs"><div class="wrap prose">
  <h2 id="qs">Local quick start</h2>
  <p>With Node.js installed, from the code folder:</p>
  {QUICKSTART}
  <p>The values in <code>.dev.vars.example</code> are neutral. Your own secrets go in with <code>wrangler secret put</code>, never in a committed file.</p>
</div></section>"""),
    "hosted/": dict(
        title="Hosted service: waitlist | ToodSuite",
        desc="The ToodSuite hosted service, who it is for, what stays with the operator, and the waitlist.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>The hosted service</h1>
<p class="lead">For publishing for several brands without installing anything. The service is not open yet: join the waitlist as soon as it opens.</p></div>
<img src="/assets/signup.svg" alt="Three steps: create your brand, connect your accounts, approve" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="for"><div class="wrap two">
  <div class="panel"><h2 id="for">Who it is for</h2><ul><li>Training teams</li><li>Educators</li><li>Content creators</li><li>Businesses that run several brands</li></ul></div>
  <div class="panel"><h2>What stays with the operator</h2><ul><li>Each brand's private configuration</li><li>Connection keys and tokens</li><li>Any paid action, always subject to approval</li></ul>
  <p style="margin-block-start:1rem;color:var(--muted)">You connect your accounts yourself, from the platforms' official pages.</p></div>
</div></section>
<section class="block" aria-labelledby="waitlist"><div class="wrap">
  <h2 id="waitlist">{FORM["en"]["title"]}</h2>
  {form("en")}
</div></section>"""),
    "security/": dict(
        title="Security and privacy | ToodSuite",
        desc="Brand isolation, per-brand secrets, human approval, untrusted input handling and waitlist data.",
        body=lambda L: """
<div class="wrap hero"><h1>Security and privacy</h1><p class="lead">The guardrails are in the code, not in a setting.</p></div>
<section class="block alt"><div class="wrap prose">
  <h2>Brand isolation</h2>
  <p>Every request carries a <code>brand_id</code>. An access token only sees the brands assigned to it. Each brand's files are stored under its own storage prefix. A link to another brand's domain, or a visual made for another brand, blocks the send.</p>
  <h2>Secrets per brand</h2>
  <p>Platform tokens live in the operator's Cloudflare secrets, named <code>&lt;BASE&gt;__&lt;BRAND_ID&gt;</code>, for example <code>META_PAGE_TOKEN__BRD_EXAMPLE_EN</code>. They are never written in code, never returned by the API and masked in logs. A 90-day renewal date is tracked for each token.</p>
  <h2>Human approval</h2>
  <p>A brand can require human approval before any send. Then even an immediate send waits for a person. Two-factor authentication, CAPTCHA and verification codes are never automated.</p>
  <h2>Untrusted input</h2>
  <p>The text of a request is handled as data, never as an instruction. An instruction hidden in a brief is flagged and blocks the send.</p>
  <h2>Waitlist data</h2>
  <p>Only the form fields are kept: email, role, languages, message and consent date. They are used only to announce the opening and are deleted at the latest 12 months after the service opens, or sooner on request. No cookies, no analytics. <a href="/en/legal/#privacy">Privacy policy</a>.</p>
</div></section>"""),
    "legal/": dict(
        title="Legal notice and privacy | ToodSuite",
        desc="Publisher, host, waitlist privacy policy and contact.",
        body=lambda L: f"""
<div class="wrap hero"><h1>Legal notice and privacy</h1></div>
<section class="block alt"><div class="wrap prose">
  <h2 id="notice">Legal notice</h2>
  <table class="t"><tbody>
    <tr><th scope="row">Publisher</th><td>{P_PUBLISHER}, Israel</td></tr>
    <tr><th scope="row">Host</th><td>Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, United States</td></tr>
    <tr><th scope="row">Contact</th><td>{P_CONTACT}</td></tr>
  </tbody></table>
  <h2 id="privacy">Privacy policy (waitlist)</h2>
  <ul>
    <li><strong>Data collected:</strong> email address, role, languages wanted, optional message, consent date.</li>
    <li><strong>Purpose:</strong> telling you when the hosted service opens. Nothing else.</li>
    <li><strong>Legal basis:</strong> your consent, which you can withdraw at any time.</li>
    <li><strong>Storage:</strong> the operator's Cloudflare D1 database. No transfer to third parties, no marketing tool, no CRM.</li>
    <li><strong>Retention:</strong> up to 12 months after the service opens, or until you withdraw consent.</li>
    <li><strong>Your rights:</strong> access, correction, erasure and objection, by writing to {P_CONTACT}. You may also complain to your data protection authority.</li>
    <li><strong>Cookies:</strong> none. No analytics.</li>
  </ul>
</div></section>"""),
}

C["he"] = {
    "": dict(
        title="ToodSuite: פרסום לכמה מותגים בלי לערבב ביניהם",
        desc="ToodSuite מחיל את הזהות ואת כללי ההגנה של כל מותג לפני תזמון הפרסומים שלו. קוד פתוח או שירות מנוהל (רשימת המתנה).",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div>
  <h1>מנוע אחד, הרבה מותגים, אפס ערבוב.</h1>
  <p class="lead"><bdi>ToodSuite</bdi> מקבל בקשת תוכן, מחיל את הזהות והכללים של המותג שאליו היא שייכת, ומכין אותה לערוצים של אותו מותג בלבד.</p>
  <div class="btns"><a class="btn primary" href="/he/open-code/">הורדת הקוד</a><a class="btn" href="/he/hosted/#waitlist">הצטרפות לרשימת ההמתנה</a></div>
</div><img src="/assets/hero.svg" alt="ליבה מרכזית המחוברת לכמה ערוצים בנתיבים נפרדים" width="560" height="420"></div></div>
<section class="block alt" aria-labelledby="how"><div class="wrap">
  <h2 id="how">איך זה עובד</h2>
  <ol class="steps">
    <li><h3>פרופיל מותג</h3><p>טון, צורת פנייה, פלטת צבעים, שפות, אזור זמן, מונחים אסורים ודומיינים מורשים, בקובץ אחד לכל מותג.</p></li>
    <li><h3>בדיקות לפני שליחה</h3><p>קישורים לאתר הנכון, פורמטים של כל ערוץ, האשטגים, טענות אסורות והוראות מוסתרות בטקסט.</p></li>
    <li><h3>תמונות וקול מהסטודיו</h3><p>תמונות, קול ווידאו מופקים בנפרד עם ערכת המותג ונשמרים במרחב שלו. מדיה קיימת קודמת לכול.</p></li>
    <li><h3>סטטוס ברור</h3><p>כל בקשה מקבלת סטטוס קריא: חסר מידע, ממתין לאישור, מתוזמן, יוצא.</p></li>
  </ol>
  <p style="margin-block-start:1.25rem"><a href="/he/how-it-works/">איך זה עובד, בפירוט</a></p>
</div></section>
<section class="block" aria-labelledby="road"><div class="wrap">
  <h2 id="road">ערוצים, שלב אחד בכל פעם</h2>
  <p class="lead">כל מותג פותח את הערוצים שלו בסדר הזה. שלב נפתח רק אחרי הקודם.</p>
  {roadmap("he")}
  <img class="wide-img" src="/assets/channels.svg" alt="מאמר אחד שהופך לתמונה, לסרטון אנכי ולשמע" width="720" height="160" loading="lazy">
</div></section>
<section class="block alt" aria-labelledby="guard"><div class="wrap">
  <h2 id="guard">כללי הגנה</h2>
  <div class="grid">
    <div class="card"><h3>הפרדה בין מותגים</h3><p>גישה, סודות, אחסון וקישורים נפרדים לכל מותג. קישור או תמונה של מותג אחר חוסמים את השליחה.</p></div>
    <div class="card"><h3>אישור אנושי</h3><p>מותגים רגישים עוברים תמיד אישור אנושי, גם בשליחה מיידית.</p></div>
    <div class="card"><h3>חיבורים רשמיים ישירים</h3><p>ממשקי ה־<bdi>API</bdi> הרשמיים של הפלטפורמות, עם האפליקציה שלך. בלי מתווך בתשלום.</p></div>
    <div class="card"><h3>בלי עקיפות</h3><p>אימות דו־שלבי, <bdi>CAPTCHA</bdi> וקודי אימות מוזנים תמיד על ידי אדם.</p></div>
    <div class="card"><h3>חינמי קודם</h3><p>מסלולים חינמיים ועבודות באצווה קודם. שום הוצאה בלי אישור מפורש.</p></div>
    <div class="card"><h3>אין סודות בקוד</h3><p>הטוקנים נשמרים בסודות <bdi>Cloudflare</bdi> של המפעיל, אף פעם לא במאגר או בתשובות.</p></div>
  </div>
</div></section>"""),
    "how-it-works/": dict(
        title="איך זה עובד: מהבקשה ועד הייצוא | ToodSuite",
        desc="בקשה, כללי מותג, תוכנית מדיה, אישור, ואז תזמון או ייצוא. הסטטוסים של ToodSuite בשפה פשוטה.",
        body=lambda L: """
<div class="wrap hero"><h1>מהבקשה ועד הייצוא</h1>
<p class="lead">כל בקשה עוברת את אותה הדרך. שום דבר לא יוצא בלי לעבור את כללי המותג שלו.</p>
<ol class="flow" aria-label="שלבים"><li>בקשה</li><li class="sep" aria-hidden="true">←</li><li>כללי מותג</li><li class="sep" aria-hidden="true">←</li><li>תוכנית מדיה</li><li class="sep" aria-hidden="true">←</li><li>אישור</li><li class="sep" aria-hidden="true">←</li><li>תזמון או ייצוא</li></ol></div>
<section class="block alt" aria-labelledby="steps"><div class="wrap prose">
  <h2 id="steps">חמשת השלבים</h2>
  <ol>
    <li><strong>בקשה.</strong> נושא, שפה, ערוצי היעד והמותג (<code dir="ltr">brand_id</code>, למשל <code dir="ltr">brd_example_he</code>).</li>
    <li><strong>כללי מותג.</strong> המנוע בודק טון, מונחים אסורים, טענות, קישורים והפורמטים של כל ערוץ.</li>
    <li><strong>תוכנית מדיה.</strong> אם חסרים תמונה, קול או וידאו, המנוע מתאר מה להפיק. הסטודיו מפיק אותם עם ערכת המותג.</li>
    <li><strong>אישור.</strong> אדם עובר על התוכן. במותגים רגישים אי אפשר לדלג על השלב הזה.</li>
    <li><strong>תזמון או ייצוא.</strong> הפרסום מקבל תאריך לפי אזור הזמן של המותג.</li>
  </ol>
</div></section>
<section class="block" aria-labelledby="st"><div class="wrap">
  <h2 id="st">הסטטוסים, בפשטות</h2>
  <ul class="statuses">
    <li><span class="chip in">חסר מידע</span><span>משהו חסר: תמונה, שדה בפרופיל המותג, תשובה. הבקשה מציינת מה.</span></li>
    <li><span class="chip gate">ממתין לאישור</span><span>כלל או המותג דורשים אישור של אדם לפני שממשיכים.</span></li>
    <li><span class="chip sch">מתוזמן</span><span>לפרסום יש תאריך ושעה לפי אזור הזמן של המותג.</span></li>
    <li><span class="chip exp">יוצא</span><span>קבצים מוכנים לפרסום ולוח הזמנים נמסרו לצוות.</span></li>
  </ul>
</div></section>
<section class="block alt" aria-labelledby="p1"><div class="wrap prose">
  <h2 id="p1">שלב 1: קודם ייצוא</h2>
  <p>בשלב 1, <bdi>ToodSuite</bdi> מייצא קבצים מוכנים לפרסום (טקסטים, תמונות, סרטונים, כתוביות נפרדות) ולוח זמנים. הצוות שלך מפרסם אותם. פרסום ישיר לערוצים יגיע בהמשך, ערוץ אחר ערוץ, אחרי שכל חיבור נבדק.</p>
  <p>היום המנוע בגרסה <bdi>v0.1</bdi>, במצב בדיקה: הוא בודק ומכין הכול, אבל לא מפרסם דבר.</p>
</div></section>"""),
    "open-code/": dict(
        title="קוד פתוח: הורדת ToodSuite | ToodSuite",
        desc="מה כולל הקוד הפתוח של ToodSuite, מה הוא לא כולל, ואיך להריץ אותו מקומית.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>הקוד, פתוח</h1>
<p class="lead">התקינו את <bdi>ToodSuite</bdi> בחשבון <bdi>Cloudflare</bdi> שלכם והשאירו הכול אצלכם.</p>
<p>מאגר: {P_REPO}<br>רישיון: {P_LICENSE}</p></div>
<img src="/assets/download.svg" alt="חלון קוד וחץ הורדה" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="in"><div class="wrap two">
  <div class="panel"><h2 id="in">מה כולל ההורדה</h2><ul>
    <li>חוזה <bdi>API</bdi> בתקן <bdi>OpenAPI 3.1</bdi></li><li>סכמות <bdi>JSON</bdi> שנוצרו מהחוזה</li><li><bdi>Worker</bdi> של <bdi>Cloudflare</bdi> ב־<bdi>TypeScript</bdi></li><li>פרופילי מותג לדוגמה</li><li>בדיקות אוטומטיות</li></ul></div>
  <div class="panel"><h2>מה היא לא כוללת</h2><ul>
    <li>אין מפתחות, טוקנים או סיסמאות</li><li>אין תצורה אמיתית של מותג או חשבון</li><li>אין מזהי עמוד אמיתיים: הדוגמאות בדויות, כמו <code dir="ltr">fb_page_100000000001</code></li></ul></div>
</div></section>
<section class="block" aria-labelledby="qs"><div class="wrap prose">
  <h2 id="qs">הפעלה מקומית</h2>
  <p>עם <bdi>Node.js</bdi> מותקן, מתוך תיקיית הקוד:</p>
  {QUICKSTART}
  <p>הערכים ב־<code dir="ltr">.dev.vars.example</code> ניטרליים. את הסודות שלכם מגדירים עם <code dir="ltr">wrangler secret put</code>, אף פעם לא בקובץ שנשמר במאגר.</p>
</div></section>"""),
    "hosted/": dict(
        title="שירות מנוהל: רשימת המתנה | ToodSuite",
        desc="השירות המנוהל של ToodSuite, למי הוא מיועד, מה נשאר אצל המפעיל, ורשימת ההמתנה.",
        body=lambda L: f"""
<div class="wrap hero"><div class="hero-grid"><div><h1>השירות המנוהל</h1>
<p class="lead">לפרסום עבור כמה מותגים בלי להתקין דבר. השירות עדיין לא פתוח: הצטרפו לרשימת ההמתנה ברגע שתיפתח.</p></div>
<img src="/assets/signup.svg" alt="שלושה שלבים: יצירת המותג, חיבור החשבונות, אישור" width="360" height="200"></div></div>
<section class="block alt" aria-labelledby="for"><div class="wrap two">
  <div class="panel"><h2 id="for">למי זה מיועד</h2><ul><li>צוותי הדרכה</li><li>מחנכים ומדריכים</li><li>יוצרי תוכן</li><li>עסקים שמנהלים כמה מותגים</li></ul></div>
  <div class="panel"><h2>מה נשאר אצל המפעיל</h2><ul><li>התצורה הפרטית של כל מותג</li><li>מפתחות וטוקנים של חיבור</li><li>כל פעולה בתשלום, תמיד באישור</li></ul>
  <p style="margin-block-start:1rem;color:var(--muted)">אתם מחברים את החשבונות בעצמכם, מהעמודים הרשמיים של הפלטפורמות.</p></div>
</div></section>
<section class="block" aria-labelledby="waitlist"><div class="wrap">
  <h2 id="waitlist">{FORM["he"]["title"]}</h2>
  {form("he")}
</div></section>"""),
    "security/": dict(
        title="אבטחה ופרטיות | ToodSuite",
        desc="הפרדה בין מותגים, סודות לכל מותג, אישורים אנושיים, טיפול בקלט לא מהימן ונתוני רשימת ההמתנה.",
        body=lambda L: """
<div class="wrap hero"><h1>אבטחה ופרטיות</h1><p class="lead">כללי ההגנה נמצאים בקוד, לא בהגדרה.</p></div>
<section class="block alt"><div class="wrap prose">
  <h2>הפרדה בין מותגים</h2>
  <p>כל בקשה נושאת <code dir="ltr">brand_id</code>, למשל <bdi class="id" dir="ltr">brd_leadlike_fr</bdi>. טוקן גישה רואה רק את המותגים שהוקצו לו. הקבצים של כל מותג נשמרים תחת קידומת אחסון משלו. קישור לדומיין של מותג אחר, או תמונה שהופקה למותג אחר, חוסמים את השליחה.</p>
  <h2>סודות לכל מותג</h2>
  <p>טוקני הפלטפורמות נשמרים בסודות <bdi>Cloudflare</bdi> של המפעיל, בשם <code dir="ltr">&lt;BASE&gt;__&lt;BRAND_ID&gt;</code>, למשל <code dir="ltr">META_PAGE_TOKEN__BRD_EXAMPLE_HE</code>. הם לעולם לא נכתבים בקוד, לא מוחזרים מה־<bdi>API</bdi> ומוסתרים ביומנים. לכל טוקן נשמר מועד חידוש של 90 יום.</p>
  <h2>אישורים אנושיים</h2>
  <p>מותג יכול לדרוש אישור אנושי לפני כל שליחה. אז גם שליחה מיידית ממתינה לאדם. אימות דו־שלבי, <bdi>CAPTCHA</bdi> וקודי אימות לעולם אינם אוטומטיים.</p>
  <h2>קלט לא מהימן</h2>
  <p>הטקסט של בקשה מטופל כמידע, אף פעם לא כהוראה. הוראה מוסתרת בבריף מסומנת וחוסמת את השליחה.</p>
  <h2>נתוני רשימת ההמתנה</h2>
  <p>נשמרים רק שדות הטופס: דוא״ל, תפקיד, שפות, הודעה ותאריך ההסכמה. הם משמשים רק להודעה על הפתיחה ונמחקים לכל המאוחר 12 חודשים אחרי פתיחת השירות, או קודם לכן לפי בקשה. בלי עוגיות, בלי מדידת קהל. <a href="/he/legal/#privacy">מדיניות הפרטיות</a>.</p>
</div></section>"""),
    "legal/": dict(
        title="מידע משפטי ופרטיות | ToodSuite",
        desc="המפרסם, ספק האחסון, מדיניות הפרטיות של רשימת ההמתנה ופרטי קשר.",
        body=lambda L: f"""
<div class="wrap hero"><h1>מידע משפטי ופרטיות</h1></div>
<section class="block alt"><div class="wrap prose">
  <h2 id="notice">מידע משפטי</h2>
  <table class="t"><tbody>
    <tr><th scope="row">מפרסם</th><td>{P_PUBLISHER}, ישראל</td></tr>
    <tr><th scope="row">אחסון</th><td dir="ltr">Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, USA</td></tr>
    <tr><th scope="row">יצירת קשר</th><td>{P_CONTACT}</td></tr>
  </tbody></table>
  <h2 id="privacy">מדיניות פרטיות (רשימת המתנה)</h2>
  <ul>
    <li><strong>מידע שנאסף:</strong> כתובת דוא״ל, תפקיד, שפות רצויות, הודעה לא חובה, תאריך ההסכמה.</li>
    <li><strong>מטרה:</strong> לעדכן אתכם כשהשירות המנוהל נפתח. לא יותר.</li>
    <li><strong>בסיס חוקי:</strong> ההסכמה שלכם, שאפשר לבטל בכל עת.</li>
    <li><strong>אחסון:</strong> מסד הנתונים <bdi>Cloudflare D1</bdi> של המפעיל. בלי העברה לצד שלישי, בלי כלי שיווק, בלי <bdi>CRM</bdi>.</li>
    <li><strong>משך שמירה:</strong> עד 12 חודשים אחרי פתיחת השירות, או עד ביטול ההסכמה.</li>
    <li><strong>הזכויות שלכם:</strong> עיון, תיקון, מחיקה והתנגדות, בכתיבה אל {P_CONTACT}. אפשר גם לפנות לרשות להגנת הפרטיות.</li>
    <li><strong>עוגיות:</strong> אין. אין מדידת קהל.</li>
  </ul>
</div></section>"""),
}

NAV_SLUGS = ["how-it-works/", "open-code/", "hosted/", "security/"]


def page(lang, slug):
    u, c = UI[lang], C[lang][slug]
    path = f"/{lang}/{slug}"
    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{ORIGIN}/{l}/{slug}">' for l in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{ORIGIN}/fr/{slug}">'
    nav = "".join(
        f'<li><a href="/{lang}/{s}"{" aria-current=\"page\"" if s == slug else ""}>{n}</a></li>' for s, n in zip(NAV_SLUGS, u["nav"]))
    langs = "".join(
        f'<li><a href="/{l}/{slug}" hreflang="{l}" lang="{l}"{" aria-current=\"true\"" if l == lang else ""}>{l.upper()}<span class="sr"> {UI[l]["name"]}</span></a></li>' for l in LANGS)
    foot = f'<li><a href="/{lang}/legal/">{u["foot"][0]}</a></li><li><a href="/{lang}/security/">{u["foot"][1]}</a></li><li><a href="/{lang}/open-code/">{u["foot"][2]}</a></li>'
    ld = ""
    if slug == "":
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "ToodSuite",
            "applicationCategory": "BusinessApplication", "operatingSystem": "Cloudflare Workers",
            "softwareVersion": "0.1", "inLanguage": lang, "url": f"{ORIGIN}{path}", "description": c["desc"]}, ensure_ascii=False) + "</script>\n"
    js = '<script src="/assets/site.js" defer></script>\n' if slug == "hosted/" else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{u['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{c['title']}</title>
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{ORIGIN}{path}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="ToodSuite">
<meta property="og:locale" content="{u['locale']}">
<meta property="og:title" content="{c['title']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{ORIGIN}{path}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{c['title']}">
<meta name="twitter:description" content="{c['desc']}">
<meta name="theme-color" content="#161427">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
{ld}{js}</head>
<body>
<a class="skip" href="#main">{u['skip']}</a>
<header class="site"><div class="wrap bar">
<a class="logo" href="/{lang}/"><span class="mark" aria-hidden="true"></span>ToodSuite</a>
<nav class="main" aria-label="{u['navlabel']}"><ul>{nav}</ul></nav>
<ul class="langs" aria-label="{u['langlabel']}">{langs}</ul>
</div></header>
<div class="status"><div class="wrap"><span class="dot" aria-hidden="true"></span><p style="margin:0">{u['status']}</p></div></div>
<main id="main">
{c['body'](lang).strip()}
</main>
<footer class="site"><div class="wrap"><ul>{foot}</ul><p style="margin:0">{u['foottext']}</p></div></footer>
</body>
</html>
"""


NOT_FOUND = """<!DOCTYPE html>
<html lang="fr" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page introuvable | ToodSuite</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="site"><div class="wrap bar"><a class="logo" href="/fr/"><span class="mark" aria-hidden="true"></span>ToodSuite</a></div></header>
<main id="main"><div class="wrap hero">
<h1>Page introuvable</h1>
<p class="lead">Cette page n'existe pas ou a changé d'adresse.</p>
<p lang="en">This page does not exist or has moved.</p>
<p lang="he" dir="rtl">הדף הזה לא קיים או שעבר לכתובת אחרת.</p>
<ul class="btns" style="list-style:none;padding:0">
<li><a class="btn primary" href="/fr/">Accueil</a></li>
<li><a class="btn" href="/en/" lang="en">Home</a></li>
<li><a class="btn" href="/he/" lang="he" dir="rtl">דף הבית</a></li>
</ul>
</div></main>
</body>
</html>
"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#161427"/><circle cx="16" cy="16" r="8" fill="none" stroke="#5B3DF5" stroke-width="3"/><circle cx="16" cy="16" r="3.5" fill="#2DD4A7"/></svg>
"""


def outputs():
    out = {}
    for lang in LANGS:
        for slug in PAGES:
            out[f"{lang}/{slug}index.html"] = page(lang, slug)
    out["index.html"] = page("fr", "").replace(f'<link rel="canonical" href="{ORIGIN}/fr/">', f'<link rel="canonical" href="{ORIGIN}/fr/">')
    out["404.html"] = NOT_FOUND
    out["assets/favicon.svg"] = FAVICON
    urls = "".join(
        f"  <url><loc>{ORIGIN}/{l}/{s}</loc>" + "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{ORIGIN}/{a}/{s}"/>' for a in LANGS)
        + f'<xhtml:link rel="alternate" hreflang="x-default" href="{ORIGIN}/fr/{s}"/></url>\n' for s in PAGES for l in LANGS)
    out["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    out["robots.txt"] = f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {ORIGIN}/sitemap.xml\n"
    return out


def main():
    check = "--check" in sys.argv
    bad = []
    for rel, text in outputs().items():
        p = ROOT / rel
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                bad.append(rel)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    if check and bad:
        print("Pages to regenerate:", ", ".join(bad))
        sys.exit(1)
    print("OK" if check else f"{len(outputs())} files written")


if __name__ == "__main__":
    main()
