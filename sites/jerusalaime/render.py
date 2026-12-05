import json,html,os,re,shutil,datetime
from PIL import Image
from tr_en import EN
from tr_he import HE
B.sort(key=lambda b:(b["date"],b.get("t","")))
SITE="https://jerusalaime.pages.dev"
TODAY="2026-12-04"
LANGS=["fr","en","he"]
GROUPS={"nuits":["mur-occidental-de-nuit-janvier-2012","juin-2023-ma-tentative-ratee-de-quitter-jerusalem","shuk-mahane-yehuda-la-nuit","lion-de-lumieres","le-pont-des-cordes","gare-yitzhak-navon","la-premiere-gare-jerusalem"],
"pierres":["tramway-de-jerusalem","rue-hillel","jerusalem-en-fauteuil-roulant","emek-refaim-german-colony","mamilla-un-soir-d-hiver","dejeuners-equipe-web-school-mamilla"],
"jardins":["zurich-garden-jerusalem","jardin-de-lumieres-en-hiver"],
"culture":["ma-subaru-rouge-cadeau-des-40-ans","blue-hall-music-concert","musee-de-la-musique-hebraique","concert-a-la-piscine-du-sultan","le-jerusalem-post-une-institution"],
"tables":["table-six-chaises-lumiere-du-matin","berlin-burger-mamilla","fresque-vegetale-cafe-mamilla","soiree-entre-amis-houmous"]}
GKEY={s:k for k,l in GROUPS.items() for s in l}
ZONE={"mur-occidental-de-nuit-janvier-2012":"centre","table-six-chaises-lumiere-du-matin":"sud",**{s:"ouest" for s in ["ma-subaru-rouge-cadeau-des-40-ans","le-pont-des-cordes","gare-yitzhak-navon"]}}
TAGS={"mur-occidental-de-nuit-janvier-2012":["Jérusalem","VieilleVille","Lumières","Histoire"],"table-six-chaises-lumiere-du-matin":["Jérusalem","Maison","Souvenirs"],"ma-subaru-rouge-cadeau-des-40-ans":["Jérusalem","Voiture","Souvenirs"],"juin-2023-ma-tentative-ratee-de-quitter-jerusalem":["Jérusalem","Netanya","Souvenirs"],"tramway-de-jerusalem":["Jérusalem","Tramway","CentreVille"],"zurich-garden-jerusalem":["Jérusalem","Jardin","MontSion"],"emek-refaim-german-colony":["Jérusalem","EmekRefaim","ColonieAllemande","Gastronomie"],
"blue-hall-music-concert":["Jérusalem","Musique","Concert"],"jerusalem-en-fauteuil-roulant":["Jérusalem","Accessibilité","CentreVille"],"dejeuners-equipe-web-school-mamilla":["Jérusalem","Mamilla","Gastronomie"],
"le-jerusalem-post-une-institution":["Jérusalem","Culture","Histoire"],"la-premiere-gare-jerusalem":["Jérusalem","PremièreGare","Gastronomie","Soirée"],"soiree-entre-amis-houmous":["Jérusalem","Gastronomie","Amis"],
"musee-de-la-musique-hebraique":["Jérusalem","Musique","Musée"],"jardin-de-lumieres-en-hiver":["Jérusalem","Jardin","Lumières","Hiver"],"shuk-mahane-yehuda-la-nuit":["Jérusalem","Shuk","Lumières","Gastronomie"],
"lion-de-lumieres":["Jérusalem","Lumières","Art","VieilleVille"],"concert-a-la-piscine-du-sultan":["Jérusalem","Musique","Concert","VieilleVille"],"le-pont-des-cordes":["Jérusalem","Architecture","Lumières"],
"berlin-burger-mamilla":["Jérusalem","Mamilla","Gastronomie"],"fresque-vegetale-cafe-mamilla":["Jérusalem","Mamilla","Art"],"gare-yitzhak-navon":["Jérusalem","Architecture","Train"],"mamilla-un-soir-d-hiver":["Jérusalem","Mamilla","Lumières","Hiver"],"rue-hillel":["Jérusalem","CentreVille","Architecture"]}
TAGTR={"Maison":("Maison","Home","בית"),"Voiture":("Voiture","Car","מכונית"),"Netanya":("Netanya","Netanya","נתניה"),"Souvenirs":("Souvenirs","Memories","זכרונות"),"Jérusalem":("Jérusalem","Jerusalem","ירושלים"),"Tramway":("Tramway","LightRail","רכבתקלה"),"CentreVille":("CentreVille","Downtown","מרכזהעיר"),"Jardin":("Jardin","Garden","גן"),"MontSion":("MontSion","MountZion","הרציון"),
"EmekRefaim":("EmekRefaim","EmekRefaim","עמקרפאים"),"ColonieAllemande":("ColonieAllemande","GermanColony","המושבההגרמנית"),"Gastronomie":("Gastronomie","Food","אוכל"),"Musique":("Musique","Music","מוזיקה"),"Concert":("Concert","Concert","הופעה"),
"Accessibilité":("Accessibilité","Accessibility","נגישות"),"Mamilla":("Mamilla","Mamilla","ממילא"),"Culture":("Culture","Culture","תרבות"),"Histoire":("Histoire","History","היסטוריה"),"PremièreGare":("PremièreGare","FirstStation","התחנההראשונה"),
"Soirée":("Soirée","Evening","ערב"),"Amis":("Amis","Friends","חברים"),"Musée":("Musée","Museum","מוזיאון"),"Lumières":("Lumières","Lights","אורות"),"Hiver":("Hiver","Winter","חורף"),"Shuk":("Shuk","Shuk","שוק"),"Art":("Art","Art","אמנות"),
"VieilleVille":("VieilleVille","OldCity","העירהעתיקה"),"Architecture":("Architecture","Architecture","אדריכלות"),"Train":("Train","Train","רכבת")}
QUART={"mur-occidental-de-nuit-janvier-2012":("Place du Mur occidental, Vieille Ville (d'après le GPS de la photo)","Western Wall plaza, Old City (from the photo GPS)","רחבת הכותל המערבי, העיר העתיקה (לפי ה-GPS של התמונה)"),"table-six-chaises-lumiere-du-matin":("Jérusalem (d'après le GPS de la photo)","Jerusalem (from the photo GPS)","ירושלים (לפי ה-GPS של התמונה)"),"ma-subaru-rouge-cadeau-des-40-ans":("Région de Latroun (d'après le GPS de la photo)","Latrun area (from the photo GPS)","אזור לטרון (לפי ה-GPS של התמונה)"),"juin-2023-ma-tentative-ratee-de-quitter-jerusalem":("Terrasses du centre de Jérusalem","Terraces in central Jerusalem","מרפסות במרכז ירושלים"),"emek-refaim-german-colony":("Emek Refaim (Colonie allemande)","Emek Refaim (German Colony)","עמק רפאים (המושבה הגרמנית)"),"rue-hillel":("Rue Hillel, centre-ville","Hillel Street, downtown","רחוב הלל, מרכז העיר"),
"mamilla-un-soir-d-hiver":("Avenue Mamilla","Mamilla Avenue","שדרות ממילא"),"dejeuners-equipe-web-school-mamilla":("Mamilla","Mamilla","ממילא"),"berlin-burger-mamilla":("Mamilla","Mamilla","ממילא"),"fresque-vegetale-cafe-mamilla":("Mamilla","Mamilla","ממילא"),
"shuk-mahane-yehuda-la-nuit":("Marché Mahane Yehuda","Mahane Yehuda Market","שוק מחנה יהודה"),"gare-yitzhak-navon":("Près de la gare routière centrale","Near the Central Bus Station","ליד התחנה המרכזית"),
"le-pont-des-cordes":("Entrée ouest de Jérusalem","Western entrance to Jerusalem","הכניסה המערבית לירושלים"),"la-premiere-gare-jerusalem":("La Première Gare","The First Station","התחנה הראשונה"),"tramway-de-jerusalem":("Centre-ville","Downtown","מרכז העיר")}
MONTHS={"fr":["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"],"en":["January","February","March","April","May","June","July","August","September","October","November","December"],
"he":["בינואר","בפברואר","במרץ","באפריל","במאי","ביוני","ביולי","באוגוסט","בספטמבר","באוקטובר","בנובמבר","בדצמבר"]}
UI={
"fr":dict(name="Maxime",dir="ltr",loc="fr_FR",hl="Français",
 h1="Lumières de Jérusalem : mes plans, mes photos, mes coups de cœur",intro="Je suis Maxime. Je me promène à Jérusalem téléphone à la main et sourire aux lèvres. Voici mes billets, avec les vraies photos et les vraies dates.",
 home="Accueil",themes="Thématiques",about="À propos",rss="Flux RSS",today="Billet du jour",read="Lire le billet",all="Tout",zones="Zones",moods="Ambiances",billets="Tous les billets, du plus ancien au plus récent",
 min="min de lecture",rep="Repères du jour",rep_date="Date de ma photo",rep_mood="Ambiance",rep_zone="Zone",rep_where="Lieu",share="Partager :",copy="Copier le lien",copied="Lien copié",
 also="À lire aussi, échos d'autres jours",prev="Billet précédent",next="Billet suivant",ap_h="À propos de l'auteur",
 ap_p="Jérusalem. Dans ce nom, moi, j’entends aussi « aime ». C’est peut-être mon français qui prend quelques libertés avec l’hébreu, mais pour une fois je le laisse faire.</p><p>Je suis Maxime, père de quatre enfants, olé hadash, professionnel de la technologie et assez occupé pour avoir décidé de créer un site en plus. בסדר, chacun sa manière de se reposer.</p><p>Je vis aussi avec un handicap. Mon divorce en 2022 puis mon accident du 20 juin 2024 ont changé différentes choses dans ma vie : il a fallu s’adapter encore, avec des journées plus faciles que d’autres.</p><p>Ici, je partage mes photos et mon regard sur Jérusalem : musique, bonnes tables, découvertes, intégration et accessibilité. Ces premières photos s’arrêtent au début de juin 2024, et je les regarde aujourd’hui sans oublier qu’au moment de les prendre, je ne connaissais pas la suite. Bienvenue dans ma Jérusalem.",
 eeat=[("Expérience","chaque billet part d'une vraie photo, datée du jour réel où je l'ai prise."),("Expertise","je connais la ville de l'intérieur, y compris son accessibilité au quotidien."),("Autorité","un carnet qui prolonge ma page Facebook Jerusalaime."),("Fiabilité","les faits sont vérifiés, aucun visage n'est publié, aucune politique.")],
 com_h="Commentaires",com_p="Un mot, un souvenir, un conseil ? Les commentaires sont prêts pour Giscus (sans pub ni pistage). En attendant, ce formulaire fonctionne en local, en démo.",com_n="Ton prénom",com_c="Ton commentaire",com_b="Publier (démo locale)",com_ok="Commentaire ajouté (démo locale)",
 same="Dans le même esprit : ",count1="billet",countn="billets",pour="pour",desc_sfx=" Récit et photo datés du {d}, par Maxime, à Jérusalem.",
 site_desc="Carnet photo de Jérusalem par Maxime : plans, lumières, musique, tables et récits intimes, chacun daté du jour réel de sa photo. Sans politique.",
 zones_n={"centre":"Centre historique","ouest":"Ouest","nord":"Nord","sud":"Sud"},groups_n={"nuits":"Lumières & nuits","pierres":"Pierres & quartiers","jardins":"Jardins","culture":"Événements & culture","tables":"Tables & bonnes adresses"},
 foot="Les meilleurs plans de Jérusalem"),
"en":dict(name="Maxime",dir="ltr",loc="en_US",hl="English",
 h1="Lights of Jerusalem: my plans, my photos, my favourites",intro="I am Maxime. I wander around Jerusalem with my phone in hand and a smile on my face. Here are my posts, with real photos and real dates.",
 home="Home",themes="Themes",about="About",rss="RSS feed",today="Post of the day",read="Read the post",all="All",zones="Areas",moods="Moods",billets="All posts, from oldest to newest",
 min="min read",rep="Notes of the day",rep_date="Date of my photo",rep_mood="Mood",rep_zone="Area",rep_where="Place",share="Share:",copy="Copy link",copied="Link copied",
 also="Read also, echoes of other days",prev="Previous post",next="Next post",ap_h="About the author",
 ap_p="Jerusalem. In that name, I also hear “love” (aime, in French). Maybe it's my French taking liberties with Hebrew, but for once I let it.</p><p>I'm Maxime, father of four, an olé hadash, a technology professional and busy enough to decide to build a website on top of it all. בסדר, everyone rests in their own way.</p><p>I also live with a disability. My divorce in 2022 and then my accident on 20 June 2024 changed several things in my life: I had to adapt again, with some days easier than others.</p><p>Here I share my photos and my view of Jerusalem: music, good tables, discoveries, integration and accessibility. These first photos stop in early June 2024, and I look at them today remembering that when I took them, I didn't know what came next. Welcome to my Jerusalem.",
 eeat=[("Experience","every post starts from a real photo, dated the real day I took it."),("Expertise","I know the city from the inside, including its everyday accessibility."),("Authority","a notebook that continues my Jerusalaime Facebook page."),("Trust","facts are checked, no face is published, no politics.")],
 com_h="Comments",com_p="A word, a memory, a tip? Comments are ready for Giscus (no ads, no tracking). Meanwhile, this form works locally, as a demo.",com_n="Your first name",com_c="Your comment",com_b="Post (local demo)",com_ok="Comment added (local demo)",
 same="In the same spirit: ",count1="post",countn="posts",pour="for",desc_sfx=" Story and photo dated {d}, by Maxime, in Jerusalem.",
 site_desc="A photo notebook of Jerusalem by Maxime: plans, lights, music, tables and intimate stories, each dated the real day of its photo. No politics.",
 zones_n={"centre":"Historic centre","ouest":"West","nord":"North","sud":"South"},groups_n={"nuits":"Lights & nights","pierres":"Stones & neighbourhoods","jardins":"Gardens","culture":"Events & culture","tables":"Tables & good addresses"},
 foot="The best plans in Jerusalem"),
"he":dict(name="מקסים",dir="rtl",loc="he_IL",hl="עברית",
 h1="אורות ירושלים: התוכניות שלי, התמונות שלי, האהבות שלי",intro="אני מקסים. אני מטייל בירושלים עם הטלפון ביד וחיוך על הפנים. הנה הפוסטים שלי, עם תמונות אמיתיות ותאריכים אמיתיים.",
 home="דף הבית",themes="נושאים",about="אודות",rss="עדכוני RSS",today="הפוסט של היום",read="לקריאת הפוסט",all="הכול",zones="אזורים",moods="אווירות",billets="כל הפוסטים, מהישן לחדש",
 min="דקות קריאה",rep="נקודות היום",rep_date="תאריך התמונה שלי",rep_mood="אווירה",rep_zone="אזור",rep_where="מקום",share="שיתוף:",copy="העתקת קישור",copied="הקישור הועתק",
 also="עוד לקריאה, הדים מימים אחרים",prev="הפוסט הקודם",next="הפוסט הבא",ap_h="אודות הכותב",
 ap_p="ירושלים. בשם הזה אני שומע גם את המילה «אוהב» (aime בצרפתית). אולי זו הצרפתית שלי שלוקחת חירויות עם העברית, אבל הפעם אני נותן לה.</p><p>אני מקסים, אב לארבעה, עולה חדש, איש טכנולוגיה, ועסוק מספיק כדי להחליט לבנות גם אתר. בסדר, כל אחד נח בדרכו.</p><p>אני חי גם עם מוגבלות. הגירושים שלי ב-2022 ואחר כך התאונה ב-20 ביוני 2024 שינו כמה דברים בחיי: הייתי צריך להסתגל שוב, עם ימים קלים יותר ופחות.</p><p>כאן אני משתף את התמונות שלי ואת המבט שלי על ירושלים: מוזיקה, שולחנות טובים, גילויים, השתלבות ונגישות. התמונות הראשונות האלה מסתיימות בתחילת יוני 2024, ואני מביט בהן היום בלי לשכוח שברגע שצילמתי לא ידעתי מה יבוא. ברוכים הבאים לירושלים שלי.",
 eeat=[("ניסיון","כל פוסט יוצא מתמונה אמיתית, מתוארכת ליום שבו צילמתי אותה."),("מומחיות","אני מכיר את העיר מבפנים, כולל הנגישות שלה ביום-יום."),("סמכות","מחברת שממשיכה את עמוד הפייסבוק Jerusalaime שלי."),("אמינות","העובדות נבדקות, לא מפורסמים פנים ואין פוליטיקה.")],
 com_h="תגובות",com_p="מילה, זיכרון, עצה? התגובות מוכנות ל-Giscus (בלי פרסומות ובלי מעקב). בינתיים הטופס הזה פועל מקומית, כהדגמה.",com_n="השם הפרטי שלך",com_c="התגובה שלך",com_b="פרסום (הדגמה מקומית)",com_ok="התגובה נוספה (הדגמה מקומית)",
 same="באותה רוח: ",count1="פוסט",countn="פוסטים",pour="עבור",desc_sfx=" סיפור ותמונה מתאריך {d}, מאת מקסים, בירושלים.",
 site_desc="מחברת צילום של ירושלים מאת מקסים: תוכניות, אורות, מוזיקה, שולחנות וסיפורים אישיים, כל אחד מתוארך ליום האמיתי של התמונה. בלי פוליטיקה.",
 zones_n={"centre":"מרכז היסטורי","ouest":"מערב","nord":"צפון","sud":"דרום"},groups_n={"nuits":"אורות ולילות","pierres":"אבנים ושכונות","jardins":"גנים","culture":"אירועים ותרבות","tables":"שולחנות וכתובות טובות"},
 foot="התוכניות הטובות ביותר בירושלים")}
def esc(x):return html.escape(x,quote=True)
def fdate(d,l):
    y,m,j=d.split("-");m=int(m)-1;j=int(j)
    return f"{j} {MONTHS[l][m]} {y}" if l!="en" else f"{j} {MONTHS[l][m]} {y}"
def trim(t,n):return t if len(t)<=n else t[:n-1].rsplit(" ",1)[0]+"…"
# ---- localised content
for b in B:
    s=b["slug"];b["g"]=GKEY.get(s,"culture");b["z"]=ZONE.get(s,"centre");b["tg"]=TAGS.get(s,["Jérusalem"])
    for l in LANGS:
        if l=="fr":c=dict(slug=s,title=b["title"],lead=b["lead"],body=b["body"],alt=b["alt"],alt2=b.get("alt2",""))
        else:
            t=(EN if l=="en" else HE)[s];c=dict(slug=t["slug"],title=t["title"],lead=t["lead"],body=t["body"],alt=t["alt"],alt2=t.get("alt2",""))
        c["min"]=max(1,round(sum(len(p.split()) for p in c["body"]+[c["lead"]])/200))
        b[l]=c
bys={b["slug"]:b for b in B}
def url(l,b):return f"/{l}/articles/{b[l]['slug']}.html"
def home(l):return f"/{l}/"
# ---- assets
os.makedirs("assets",exist_ok=True)
if os.path.isdir("img") and not os.path.isdir("assets/img"):shutil.move("img","assets/img")
for f in os.listdir("assets/img"):
    if f.endswith(".jpg"):
        im=Image.open("assets/img/"+f).convert("RGB");im.thumbnail((1200,1200));im.save("assets/img/"+f[:-4]+".webp","WEBP",quality=78)
def W(n):return "/assets/img/"+n[:-4]+".webp"
def WH(n):return Image.open("assets/img/"+n[:-4]+".webp").size
def tagname(t,l):return TAGTR[t][LANGS.index(l)]
def related(b):
    sc=[]
    for o in B:
        if o is b:continue
        sc.append((-(len(set(o["tg"])&set(b["tg"]))-1+(2 if o["g"]==b["g"] else 0)),abs((datetime.date.fromisoformat(o["date"])-datetime.date.fromisoformat(b["date"])).days),o["slug"]))
    sc.sort();return [bys[x[2]] for x in sc[:3]]
def alternates(path_for):
    out="".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{path_for(l)}">' for l in LANGS)
    return out+f'<link rel="alternate" hreflang="x-default" href="{SITE}{path_for("fr")}">'
def head(l,title,desc,path,path_for,img,ld,og="website"):
    u=UI[l];im=f'<meta property="og:image" content="{SITE}{img}"><meta name="twitter:image" content="{SITE}{img}">' if img else ""
    alt="".join(f'<meta property="og:locale:alternate" content="{UI[x]["loc"]}">' for x in LANGS if x!=l)
    return (f'<!doctype html><html lang="{l}" dir="{u["dir"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{SITE}{path}">'
     +alternates(path_for)+f'<link rel="alternate" type="application/rss+xml" title="Jerusalaime ({l})" href="/{l}/feed.xml"><link rel="stylesheet" href="/assets/style.css"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="{og}"><meta property="og:url" content="{SITE}{path}"><meta property="og:locale" content="{u["loc"]}">{alt}{im}<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head>')
def nav(l,path_for):
    u=UI[l];sw="".join((f'<a class="cur" hreflang="{x}" lang="{x}" href="{path_for(x)}" aria-current="true">{lab}</a>' if x==l else f'<a hreflang="{x}" lang="{x}" href="{path_for(x)}">{lab}</a>') for x,lab in [("fr","FR"),("en","EN"),("he","עב")])
    return f'<header class="site"><nav aria-label="{esc(u["home"])}"><a class="logo" href="{home(l)}">Jerusalaime</a><ul><li><a href="{home(l)}">{u["home"]}</a></li><li><a href="{home(l)}#annees">{U2[l]["ay"]}</a></li><li><a href="{about_path(l)}">{U2[l]["about"]}</a></li><li><a href="/{l}/feed.xml">{u["rss"]}</a></li></ul><div class="lang" role="group" aria-label="Language">{sw}</div></nav></header>'
def foot(l):
    u=UI[l];return f'<footer class="site"><p>© {u["name"]} — Jerusalaime · {u["foot"]} · <a href="/{l}/feed.xml">RSS</a> · <a href="https://www.facebook.com/jerusalaime">Facebook</a></p></footer><div id="toast" role="status" aria-live="polite"></div><script src="/assets/giscus-config.js"></script><script src="/assets/app.js" defer></script>'
def card(l,b,first=False):
    u=UI[l];c=b[l];w,h=WH(b["img"])
    tg=" ".join(f'<span>#{tagname(t,l)}</span>' for t in b["tg"][:3])
    return (f'<article class="card" data-g="{b["g"]}" data-z="{b["z"]}" data-tags="{esc(" ".join(tagname(t,l) for t in b["tg"]))}"><a class="thumb" href="{url(l,b)}"><img {"" if first else "loading=\"lazy\" "}src="{W(b["img"])}" width="{w}" height="{h}" alt="{esc(c["alt"])}"></a>'
     f'<div class="cb"><p class="meta"><time datetime="{b["date"]}">{fdate(b["date"],l)}</time> · {u["zones_n"][b["z"]]} · {c["min"]} {u["min"]}</p><h3><a href="{url(l,b)}">{esc(c["title"])}</a></h3><p>{esc(trim(c["lead"],140))}</p><p class="tags">{tg}</p></div></article>')
# ---- editorial home, pagination, years, about
PER=9
YSEG={"fr":"annee","en":"year","he":"year"}
ABOUT_SLUG={"fr":"qui-suis-je","en":"about","he":"about"}
def about_path(l):return f"/{l}/{ABOUT_SLUG[l]}/"
def page_path(l,n):return home(l) if n==1 else f"/{l}/page/{n}/"
def year_path(l,y):return f"/{l}/{YSEG[l]}/{y}/"
U2={
"fr":dict(h1="Jérusalaime, chronique photographique de Jérusalem",
 hero="Une chronique intime de Jérusalem, reconstituée mois par mois à travers mes archives personnelles, de 2010 à 2024. Chaque billet part d'une vraie photo, datée du jour où je l'ai prise.",
 feat="À la une",recent="Les billets, du plus récent au plus ancien",years="Naviguer par année",ay="Archives",
 pag="Pagination",prev="Page précédente",next="Page suivante",pg="Page",pgof="Page {n} sur {t}",
 about="Qui suis-je ?",yh="Billets de {y}",yd="Tous les billets de l'année {y} sur Jerusalaime : photos d'archives et récits de Jérusalem.",
 ph="Billets de Jérusalem, page {n}",pd="Page {n} sur {t} des billets de Jerusalaime : photos d'archives de Jérusalem, du plus récent au plus ancien.",
 hd="Jerusalaime : chronique photographique et intime de Jérusalem, reconstituée mois par mois à partir d'archives personnelles. Photos réelles, récits datés.",
 social="Retrouver Jerusalaime sur Facebook",
 ah="Qui suis-je ?",ad="Maxime, un amoureux de Jérusalem qui rouvre ses archives photographiques pour raconter la ville au fil des saisons, des années et des lumières.",
 aimg="La place du Mur occidental à Jérusalem, de nuit, vue d'en haut",
 ap=["Je m'appelle Maxime et je vis à Jérusalem. Dans ce nom, Jérusalaime, j'entends aussi « aime ». C'est peut-être mon français qui prend des libertés avec l'hébreu, mais pour une fois je le laisse faire.",
 "Ce site n'est ni un guide ni un journal d'actualité. C'est un carnet. J'y rouvre mes propres archives photographiques, une image à la fois, et je raconte ce qu'elles montrent : une table vide un matin d'hiver, un mur éclairé la nuit, une rue, un concert, une lumière sur la pierre. Chaque billet est daté du jour réel de la photo, pas du jour où je l'écris.",
 "Je n'ajoute rien qui ne soit sur l'image, dans sa date ou dans sa localisation. Quand je ne sais plus ce qui s'est passé ce jour-là, je le dis, et je décris simplement ce que je vois et ce que je ressens aujourd'hui en la regardant. Loin du bruit médiatique, il reste des instants vécus et des fragments de mémoire.",
 "Je ne publie ni visage, ni adresse, ni lieu privé. Les lieux que je nomme sont ceux qu'on voit ou qu'on peut lire sur la photo.",
 "Bienvenue dans ma Jérusalem, au fil des saisons, des années et des lumières. Yalla, on y va. Maxime"]),
"en":dict(h1="Jerusalaime, a photographic chronicle of Jerusalem",
 hero="An intimate chronicle of Jerusalem, rebuilt month by month from my personal archives, from 2010 to 2024. Every post starts from a real photo, dated the day I took it.",
 feat="Featured",recent="Posts, newest first",years="Browse by year",ay="Archives",
 pag="Pagination",prev="Previous page",next="Next page",pg="Page",pgof="Page {n} of {t}",
 about="About",yh="Posts from {y}",yd="All Jerusalaime posts from {y}: archive photos and stories from Jerusalem.",
 ph="Jerusalem posts, page {n}",pd="Page {n} of {t} of Jerusalaime posts: archive photos of Jerusalem, newest first.",
 hd="Jerusalaime: an intimate photographic chronicle of Jerusalem, rebuilt month by month from personal archives. Real photos, dated stories.",
 social="Find Jerusalaime on Facebook",
 ah="About me",ad="Maxime, a lover of Jerusalem who reopens his photo archives to tell the city through seasons, years and lights.",
 aimg="The Western Wall plaza in Jerusalem at night, seen from above",
 ap=["My name is Maxime and I live in Jerusalem. In the name Jerusalaime I also hear “aime”, French for “loves”. Maybe it is my French taking liberties with Hebrew, but for once I let it.",
 "This site is neither a guide nor a news diary. It is a notebook. I reopen my own photo archives, one image at a time, and tell what they show: an empty table on a winter morning, a wall lit at night, a street, a concert, light on stone. Each post is dated the real day of the photo, not the day I write it.",
 "I add nothing that is not in the picture, in its date or in its location. When I no longer remember what happened that day, I say so, and simply describe what I see and what I feel today looking at it. Away from the media noise, what is left is lived moments and fragments of memory.",
 "I publish no face, no address and no private place. The places I name are the ones you can see or read in the photo.",
 "Welcome to my Jerusalem, through seasons, years and lights. Yalla, let's go. Maxime"]),
"he":dict(h1="Jerusalaime, כרוניקה צילומית של ירושלים",
 hero="כרוניקה אישית של ירושלים, שנבנית חודש אחר חודש מתוך הארכיון הפרטי שלי, מ-2010 עד 2024. כל פוסט יוצא מתמונה אמיתית, מתוארכת ליום שבו צילמתי אותה.",
 feat="מומלץ",recent="הפוסטים, מהחדש לישן",years="לפי שנה",ay="ארכיון",
 pag="דפדוף בין עמודים",prev="העמוד הקודם",next="העמוד הבא",pg="עמוד",pgof="עמוד {n} מתוך {t}",
 about="מי אני?",yh="פוסטים מ-{y}",yd="כל הפוסטים של Jerusalaime משנת {y}: תמונות ארכיון וסיפורים מירושלים.",
 ph="פוסטים מירושלים, עמוד {n}",pd="עמוד {n} מתוך {t} של הפוסטים ב-Jerusalaime: תמונות ארכיון מירושלים, מהחדש לישן.",
 hd="Jerusalaime: כרוניקה צילומית ואישית של ירושלים, חודש אחר חודש מתוך ארכיון פרטי. תמונות אמיתיות, סיפורים מתוארכים.",
 social="Jerusalaime בפייסבוק",
 ah="מי אני?",ad="מקסים, אוהב ירושלים, שפותח מחדש את ארכיון התמונות שלו כדי לספר את העיר דרך עונות, שנים ואורות.",
 aimg="רחבת הכותל המערבי בירושלים בלילה, מבט מלמעלה",
 ap=["קוראים לי מקסים ואני גר בירושלים. בשם Jerusalaime אני שומע גם את המילה aime, «אוהב» בצרפתית. אולי זו הצרפתית שלי שלוקחת חירויות עם העברית, אבל הפעם אני נותן לה.",
 "האתר הזה הוא לא מדריך ולא יומן חדשות. זה מחברת. אני פותח מחדש את ארכיון התמונות שלי, תמונה אחת בכל פעם, ומספר מה שהן מראות: שולחן ריק בבוקר חורפי, חומה מוארת בלילה, רחוב, קונצרט, אור על אבן. כל פוסט מתוארך ליום האמיתי של התמונה, לא ליום שבו אני כותב אותו.",
 "אני לא מוסיף דבר שאינו בתמונה, בתאריך שלה או במיקום שלה. כשאני כבר לא זוכר מה קרה באותו יום, אני אומר את זה, ופשוט מתאר מה שאני רואה ומה שאני מרגיש היום כשאני מביט בה. הרחק מרעש התקשורת, נשארים רגעים שחיינו ופירורי זיכרון.",
 "אני לא מפרסם פנים, כתובות או מקומות פרטיים. המקומות שאני מזכיר הם אלה שרואים או שאפשר לקרוא בתמונה.",
 "ברוכים הבאים לירושלים שלי, דרך עונות, שנים ואורות. יאללה, יוצאים לדרך. מקסים"])}
YEARS=sorted({b["date"][:4] for b in B})
ABYY={y:[b for b in B if b["date"][:4]==y] for y in YEARS}
LATEST=B[::-1]
NP=-(-(len(LATEST)-1)//PER)
# ---- articles
for l in LANGS:
    u=UI[l];os.makedirs(f"{l}/articles",exist_ok=True)
    for i,b in enumerate(B):
        c=b[l];prv=B[i-1] if i else None;nxt=B[i+1] if i+1<len(B) else None;rel=related(b)
        pf=lambda x,b=b:url(x,b)
        ims="".join(f'<figure><img {"" if k==0 else "loading=\"lazy\" "}src="{W(x)}" width="{WH(x)[0]}" height="{WH(x)[1]}" alt="{esc(a)}"></figure>' for k,(x,a) in enumerate([(b["img"],c["alt"])]+([(b["img2"],c["alt2"])] if b.get("img2") else [])))
        paras=[esc(p) for p in c["body"]]
        paras[-1]+=" "+u["same"]+" ; ".join(f'<a href="{url(l,r)}">{esc(r[l]["title"])}</a>' for r in rel[:2])+("." if l!="he" else ".")
        txt="".join(f"<p>{p}</p>" for p in paras[:2])+("<h2>"+{"fr":"Ce que j'en retiens","en":"What I take from it","he":"מה שאני לוקח מזה"}[l]+"</h2>" if len(paras)>2 else "")+"".join(f"<p>{p}</p>" for p in paras[2:])
        q=QUART.get(b["slug"]);rep=[f'{u["rep_date"]} : {fdate(b["date"],l)}' if l!="en" else f'{u["rep_date"]}: {fdate(b["date"],l)}',f'{u["rep_zone"]} : {u["zones_n"][b["z"]]}',f'{u["rep_mood"]} : {u["groups_n"][b["g"]]}']
        if q:rep.append(f'{u["rep_where"]} : {q[LANGS.index(l)]}')
        rep=[r.replace(" : ",": ") if l=="en" else r for r in rep]
        aside=f'<aside class="rep"><h2>{u["rep"]}</h2><ul>'+"".join(f"<li>{esc(r)}</li>" for r in rep)+'</ul></aside>'
        uu=SITE+url(l,b);t=esc(c["title"])
        share=f'<div class="share"><span>{u["share"]}</span><a rel="noopener" target="_blank" href="https://twitter.com/intent/tweet?url={uu}&amp;text={t}">X</a><a rel="noopener" target="_blank" href="https://www.facebook.com/sharer/sharer.php?u={uu}">Facebook</a><a rel="noopener" target="_blank" href="https://www.linkedin.com/sharing/share-offsite/?url={uu}">LinkedIn</a><a rel="noopener" target="_blank" href="https://wa.me/?text={t}%20{uu}">WhatsApp</a><a href="mailto:?subject={t}&amp;body={uu}">Email</a><button type="button" data-copy="{uu}" data-ok="{u["copied"]}">{u["copy"]}</button></div>'
        tags='<p class="tags">'+" ".join(f'<span>#{tagname(x,l)}</span>' for x in b["tg"])+'</p>'
        relh=f'<section class="related"><h2>{u["also"]}</h2><div class="grid">'+"".join(card(l,r) for r in rel)+'</div></section>'
        ar_p,ar_n=("←","→") if u["dir"]=="ltr" else ("→","←")
        pn=f'<nav class="pn">'+(f'<a href="{url(l,prv)}">{ar_p} {u["prev"]}<br><small>{esc(prv[l]["title"])}</small></a>' if prv else "<span></span>")+(f'<a class="r" href="{url(l,nxt)}">{u["next"]} {ar_n}<br><small>{esc(nxt[l]["title"])}</small></a>' if nxt else "<span></span>")+'</nav>'
        com=f'<section class="comments" id="commentaires" data-page="{l}-{b["slug"]}"><h2>{u["com_h"]}</h2><p class="muted">{u["com_p"]}</p><div id="giscus-slot"></div><form id="cform" data-ok="{esc(u["com_ok"])}"><label>{u["com_n"]}<input name="n" required maxlength="40"></label><label>{u["com_c"]}<textarea name="c" required maxlength="800" rows="4"></textarea></label><button type="submit">{u["com_b"]}</button></form><ul id="clist"></ul></section>'
        bc=f'<nav class="bc" aria-label="Breadcrumb"><a href="{home(l)}">{u["home"]}</a> › <a href="{year_path(l,b["date"][:4])}">{b["date"][:4]}</a> › <span aria-current="page">{esc(c["title"])}</span></nav>'
        w,h=WH(b["img"])
        ld=[{"@context":"https://schema.org","@type":"BlogPosting","headline":c["title"],"description":c["lead"],"datePublished":b["date"],"dateModified":TODAY,"inLanguage":l,"mainEntityOfPage":uu,"author":{"@type":"Person","name":u["name"],"url":SITE+about_path(l)},"publisher":{"@type":"Person","name":u["name"]},
           "image":{"@type":"ImageObject","url":SITE+W(b["img"]),"width":w,"height":h,"caption":c["alt"],"inLanguage":l},"keywords":", ".join(tagname(x,l) for x in b["tg"]),"articleSection":u["groups_n"][b["g"]]},
          {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":u["home"],"item":SITE+home(l)},{"@type":"ListItem","position":2,"name":b["date"][:4],"item":SITE+year_path(l,b["date"][:4])},{"@type":"ListItem","position":3,"name":c["title"],"item":uu}]}]
        ttl=c["title"] if len(c["title"])+14>60 else c["title"]+" | Jerusalaime"
        desc=c["lead"]+(u["desc_sfx"].format(d=fdate(b["date"],l)) if len(c["lead"])<125 else "")
        body=f'{nav(l,pf)}<main>{bc}<article class="post"><header><p class="meta"><time datetime="{b["date"]}">{fdate(b["date"],l)}</time> · {u["zones_n"][b["z"]]} · {c["min"]} {u["min"]}</p><h1>{t}</h1><p class="lead">{esc(c["lead"])}</p></header>{ims}<div class="txt">{txt}<p class="sign">{u["name"]}</p></div>{aside}{tags}{share}{pn}</article>{relh}{com}</main>{foot(l)}'
        open(f'{l}/articles/{c["slug"]}.html','w').write(head(l,ttl,trim(desc,155),url(l,b),pf,W(b["img"]),ld,"article")+"<body>"+body+"</body></html>")
def pager(l,n):
    t=U2[l];h=f'<nav class="pager" aria-label="{esc(t["pag"])}"><ul>'
    if n>1:h+=f'<li><a rel="prev" href="{page_path(l,n-1)}" aria-label="{esc(t["prev"])}">{"←" if UI[l]["dir"]=="ltr" else "→"} {esc(t["prev"])}</a></li>'
    for k in range(1,NP+1):
        h+=f'<li><a href="{page_path(l,k)}" aria-label="{esc(t["pg"])} {k}"'+(' aria-current="page"' if k==n else '')+f'>{k}</a></li>'
    if n<NP:h+=f'<li><a rel="next" href="{page_path(l,n+1)}" aria-label="{esc(t["next"])}">{esc(t["next"])} {"→" if UI[l]["dir"]=="ltr" else "←"}</a></li>'
    return h+'</ul></nav>'
def yearbar(l):
    t=U2[l];return f'<section class="years" id="annees"><h2>{t["years"]}</h2><ul>'+"".join(f'<li><a href="{year_path(l,y)}">{y}</a> <span class="muted">({len(ABYY[y])})</span></li>' for y in YEARS)+'</ul></section>'
def addpn(doc,l,n):
    ex=(f'<link rel="prev" href="{SITE}{page_path(l,n-1)}">' if n>1 else '')+(f'<link rel="next" href="{SITE}{page_path(l,n+1)}">' if n<NP else '')
    return doc.replace('<link rel="stylesheet"',ex+'<link rel="stylesheet"',1)
sitemap_extra=[]
for l in LANGS:
    u=UI[l];t=U2[l];last=B[-1];lc=last[l]
    for n in range(1,NP+1):
        pf=lambda x,n=n:page_path(x,n)
        start=1+PER*(n-1);items=LATEST[start:start+PER]
        grid='<div class="grid" id="grid">'+"".join(card(l,b) for b in items)+'</div>'
        pg=pager(l,n)
        if n==1:
            w,h=WH(last["img"])
            hero=f'<section class="hero"><div class="ht"><h1>{t["h1"]}</h1><p>{t["hero"]}</p><p class="meta">{t["feat"]} · <time datetime="{last["date"]}">{fdate(last["date"],l)}</time></p><h2><a href="{url(l,last)}">{esc(lc["title"])}</a></h2><p>{esc(lc["lead"])}</p><p><a class="btn" href="{url(l,last)}">{u["read"]}</a></p></div><a class="hi" href="{url(l,last)}"><img src="{W(last["img"])}" width="{w}" height="{h}" alt="{esc(lc["alt"])}"></a></section>'
            body=f'{nav(l,pf)}<main>{hero}<div class="wrap"><h2 id="billets">{t["recent"]}</h2>{grid}{pg}{yearbar(l)}<p class="soc"><a rel="me noopener" href="https://www.facebook.com/jerusalaime">{t["social"]}</a> · <a href="{about_path(l)}">{t["about"]}</a></p></div></main>{foot(l)}'
            ttl={"fr":"Jerusalaime — chronique photographique de Jérusalem","en":"Jerusalaime — a photographic chronicle of Jerusalem","he":"Jerusalaime — כרוניקה צילומית של ירושלים"}[l]
            ld=[{"@context":"https://schema.org","@type":"WebSite","name":"Jerusalaime","url":SITE+home(l),"inLanguage":l,"description":t["hd"]},
                {"@context":"https://schema.org","@type":"Blog","name":"Jerusalaime","url":SITE+home(l),"inLanguage":l,"description":t["hd"],"author":{"@type":"Person","name":u["name"],"url":SITE+about_path(l)},
                 "blogPost":[{"@type":"BlogPosting","headline":b[l]["title"],"datePublished":b["date"],"url":SITE+url(l,b)} for b in LATEST[:PER]]}]
            desc=t["hd"]
        else:
            body=f'{nav(l,pf)}<main><div class="wrap"><h1>{t["ph"].format(n=n)}</h1><p class="muted">{t["pgof"].format(n=n,t=NP)}</p>{grid}{pg}{yearbar(l)}</div></main>{foot(l)}'
            ttl=t["ph"].format(n=n)+" | Jerusalaime";desc=t["pd"].format(n=n,t=NP)
            ld=[{"@context":"https://schema.org","@type":"CollectionPage","name":t["ph"].format(n=n),"url":SITE+page_path(l,n),"inLanguage":l,"isPartOf":{"@type":"WebSite","name":"Jerusalaime","url":SITE+home(l)}}]
            os.makedirs(f"{l}/page/{n}",exist_ok=True)
        doc=addpn(head(l,ttl,trim(desc,155),page_path(l,n),pf,W(last["img"]),ld)+"<body>"+body+"</body></html>",l,n)
        open(f"{page_path(l,n)[1:]}index.html","w").write(doc)
        sitemap_extra.append((pf,"1.0" if n==1 else "0.6"))
    for y in YEARS:
        pf=lambda x,y=y:year_path(x,y)
        os.makedirs(year_path(l,y)[1:],exist_ok=True)
        items=ABYY[y]
        body=f'{nav(l,pf)}<main><div class="wrap"><nav class="bc2" aria-label="Breadcrumb"><a href="{home(l)}">{u["home"]}</a> › <span aria-current="page">{y}</span></nav><h1>{t["yh"].format(y=y)}</h1><div class="grid">'+"".join(card(l,b) for b in items)+f'</div>{yearbar(l)}</div></main>{foot(l)}'
        ld=[{"@context":"https://schema.org","@type":"CollectionPage","name":t["yh"].format(y=y),"url":SITE+year_path(l,y),"inLanguage":l}]
        open(year_path(l,y)[1:]+"index.html","w").write(head(l,t["yh"].format(y=y)+" | Jerusalaime",trim(t["yd"].format(y=y),155),year_path(l,y),pf,W(items[0]["img"]),ld)+"<body>"+body+"</body></html>")
    # about
    os.makedirs(about_path(l)[1:],exist_ok=True)
    pf=about_path
    ps="".join(f"<p>{esc(p)}</p>" for p in t["ap"])
    img="mur-occidental-nuit.jpg";w,h=WH(img)
    body=f'{nav(l,pf)}<main><article class="post"><header><h1>{t["ah"]}</h1></header><figure><img src="{W(img)}" width="{w}" height="{h}" alt="{esc(t["aimg"])}"></figure><div class="txt">{ps}</div><p class="soc"><a rel="me noopener" href="https://www.facebook.com/jerusalaime">{t["social"]}</a> · <a href="{home(l)}">{u["home"]}</a></p></article></main>{foot(l)}'
    ld=[{"@context":"https://schema.org","@type":"AboutPage","name":t["ah"],"url":SITE+about_path(l),"inLanguage":l,"description":t["ad"],"mainEntity":{"@type":"Person","name":u["name"],"url":SITE+about_path(l),"sameAs":["https://www.facebook.com/jerusalaime"],"description":t["ad"]}}]
    open(about_path(l)[1:]+"index.html","w").write(head(l,t["ah"]+" | Jerusalaime",trim(t["ad"],155),about_path(l),pf,W(img),ld)+"<body>"+body+"</body></html>")
    sitemap_extra.append((pf,"0.7"))
    items="".join(f'<item><title>{esc(b[l]["title"])}</title><link>{SITE}{url(l,b)}</link><guid>{SITE}{url(l,b)}</guid><pubDate>{datetime.datetime.fromisoformat(b["date"]+"T08:00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate><description>{esc(b[l]["lead"])}</description><enclosure url="{SITE}{W(b["img"])}" type="image/webp" length="0"/></item>' for b in reversed(B))
    open(f"{l}/feed.xml","w").write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Jerusalaime ({l})</title><link>{SITE}{home(l)}</link><description>{esc(t["hd"])}</description><language>{l}</language>{items}</channel></rss>')
for y in YEARS:sitemap_extra.append((lambda x,y=y:year_path(x,y),"0.5"))
# ---- root, sitemap, robots, redirects
open("index.html","w").write(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Jerusalaime</title><meta name="description" content="{esc(UI["fr"]["site_desc"])}"><link rel="canonical" href="{SITE}/fr/">{alternates(home)}<meta http-equiv="refresh" content="0; url=/fr/"><script>var l=(navigator.language||"fr").slice(0,2);location.replace(l==="he"?"/he/":l==="en"?"/en/":"/fr/")</script></head><body><p><a href="/fr/">Français</a> · <a href="/en/">English</a> · <a href="/he/">עברית</a></p></body></html>')
def sm(pf,pr,d):
    alts="".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE}{pf(x)}"/>' for x in LANGS)+f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{pf("fr")}"/>'
    return "".join(f'<url><loc>{SITE}{pf(x)}</loc><lastmod>{d}</lastmod><priority>{pr}</priority>{alts}</url>' for x in LANGS)
smx='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+sm(home,"1.0",TODAY)+"".join(sm(pf,pr,TODAY) for pf,pr in sitemap_extra)+"".join(sm(lambda x,b=b:url(x,b),"0.8",TODAY) for b in B)+'</urlset>'
open("sitemap.xml","w").write(smx)
open("robots.txt","w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
red="/feed.xml /fr/feed.xml 301\n"+"".join(f'/articles/{b["slug"]}.html {url("fr",b)} 301\n/{b["slug"]}/ {url("fr",b)} 301\n' for b in B)
open("_redirects","w").write(red)
if not os.path.exists("assets/giscus-config.js"):open("assets/giscus-config.js","w").write("// Pour activer Giscus : remplacer null par {repo:'leadlike/domain-management',repoId:'...',category:'Commentaires',categoryId:'...'}\nwindow.JLM_GISCUS=null;\n")
json.dump(B,open("posts.json","w"),ensure_ascii=False,indent=1)
print(len(B),"billets x 3 langues")
