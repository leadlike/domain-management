# Generates sites/leadlike.fr/{index,en/index,he/index}.html and style.css
import os
ROOT=os.path.join(os.path.dirname(__file__),"..","sites","leadlike.fr")
CSS='''
:root{--sky:#dcecff;--sky2:#c6e0ff;--ink:#0f1f3d;--mut:#4a5b7a;--sun:#ffc531;--paper:#fff;--ok:#0f8a4b;--ko:#c0352b;--r:18px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--sky);color:var(--ink);font:18px/1.6 "Hanken Grotesk","Heebo",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
h1,h2,.logo{font-family:"Bricolage Grotesque","Heebo",system-ui,sans-serif;letter-spacing:-.02em}
a{color:inherit}.wrap{max-width:1040px;margin:0 auto;padding:0 24px}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:22px 0}
.logo{font-weight:800;font-size:26px;text-decoration:none}.logo i{font-style:normal;background:var(--sun);padding:0 6px;border-radius:8px;margin-inline-start:1px}
nav{display:flex;gap:22px;align-items:center;font-size:16px}nav a{text-decoration:none;color:var(--mut)}nav a:hover{color:var(--ink)}
.lang{display:flex;gap:2px;background:var(--paper);border-radius:999px;padding:3px}.lang a{padding:3px 11px;border-radius:999px;color:var(--ink)}.lang a[aria-current]{background:var(--ink);color:#fff}
h1{font-size:clamp(40px,6.4vw,76px);line-height:1.02;font-weight:800;margin:36px 0 18px;max-width:14em}
.sub{font-size:21px;color:var(--mut);max-width:30em;margin:0 0 34px}
.browser{background:var(--paper);border-radius:var(--r);box-shadow:0 30px 60px -28px rgba(15,31,61,.45);overflow:hidden;border:1px solid rgba(15,31,61,.08)}
.bar{display:flex;align-items:center;gap:12px;padding:12px 14px;background:#eef4fc;border-bottom:1px solid #dbe5f2}
.dots{display:flex;gap:6px}.dots b{width:11px;height:11px;border-radius:50%;background:#c9d5e6}
.addr{flex:1;display:flex;align-items:center;gap:8px;background:var(--paper);border:2px solid transparent;border-radius:999px;padding:4px 6px 4px 16px;min-width:0}
.addr:focus-within{border-color:var(--ink)}
.addr input{flex:1;min-width:0;border:0;outline:0;background:none;font:600 19px/1.4 "Hanken Grotesk",sans-serif;color:var(--ink);padding:8px 0}
.addr input::placeholder{color:#8a99b3;font-weight:500}
.addr button{border:0;cursor:pointer;background:var(--sun);color:var(--ink);font:700 16px "Hanken Grotesk","Heebo",sans-serif;padding:11px 20px;border-radius:999px;white-space:nowrap}
.addr button:hover{filter:brightness(.96)}.addr button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
.status{display:flex;align-items:center;gap:10px;min-height:44px;padding:0 18px;font-weight:600;font-size:16px;background:#eef4fc}
.status:before{content:"";width:10px;height:10px;border-radius:50%;background:#aab8d0}.status.ok:before{background:var(--ok)}.status.ko:before{background:var(--ko)}
.status.ok{color:var(--ok)}.status.ko{color:var(--ko)}
.view{--h:222;padding:26px 28px 30px;background:hsl(var(--h) 80% 97%);transition:background .5s}
.v-nav{display:flex;align-items:center;justify-content:space-between;margin-bottom:34px}
.v-logo{font:800 20px "Bricolage Grotesque",sans-serif;color:hsl(var(--h) 60% 22%)}
.v-links{display:flex;gap:8px}.v-links s{display:block;width:44px;height:8px;border-radius:9px;background:hsl(var(--h) 40% 80%)}
.v-title{font:800 clamp(30px,5vw,54px)/1.05 "Bricolage Grotesque","Heebo",sans-serif;color:hsl(var(--h) 60% 18%);margin:0 0 14px;word-break:break-word}
.v-line{height:10px;border-radius:9px;background:hsl(var(--h) 40% 82%);margin:9px 0;width:62%}.v-line.s{width:44%}
.v-btn{display:inline-block;margin-top:18px;padding:11px 22px;border-radius:999px;background:hsl(var(--h) 75% 48%);color:#fff;font-weight:700;font-size:15px}
.v-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:30px}.v-grid div{height:78px;border-radius:12px;background:hsl(var(--h) 60% 91%)}
h2{font-size:clamp(28px,3.6vw,42px);line-height:1.1;font-weight:800;margin:0 0 22px}
section.blk{padding:84px 0 0}
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:0;counter-reset:s;border-top:3px solid var(--ink)}
.steps li{counter-increment:s;padding:20px 22px 8px 0;position:relative;font-weight:600}
.steps li:before{content:counter(s);display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--sun);font:800 17px "Bricolage Grotesque",sans-serif;margin-bottom:12px}
[dir=rtl] .steps li{padding:20px 0 8px 22px}
.about{font:500 clamp(24px,3vw,34px)/1.3 "Bricolage Grotesque","Heebo",sans-serif;max-width:25em;letter-spacing:-.015em}
details{border-top:1px solid rgba(15,31,61,.25);padding:18px 0}details:last-of-type{border-bottom:1px solid rgba(15,31,61,.25)}
summary{cursor:pointer;font-weight:700;font-size:19px;list-style:none;display:flex;justify-content:space-between;gap:20px}
summary::-webkit-details-marker{display:none}summary:after{content:"+";font-size:24px;line-height:1;transition:transform .2s}details[open] summary:after{transform:rotate(45deg)}
details p{margin:10px 0 0;color:var(--mut);max-width:38em}
footer{margin-top:90px;padding:28px 0 40px;border-top:1px solid rgba(15,31,61,.2);color:var(--mut);font-size:15px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}
@media(max-width:760px){.steps{grid-template-columns:1fr 1fr}.addr{padding-left:12px}.addr button{padding:10px 14px}.dots{display:none}nav .hide{display:none}.view{padding:20px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
'''
L={
"fr":dict(dir="ltr",path="/",title="Leadlike – Votre site web sur votre nom de domaine",desc="Tapez votre nom de domaine : Leadlike crée votre site et gère le domaine, le DNS, le design et le renouvellement.",
 h1="Tapez votre nom de domaine. Votre site apparaît.",sub="Nous gérons le domaine, le DNS, l'hébergement, le design et le renouvellement. Vous gardez la main sur vos textes.",ph="monsite.fr",btn="Créer mon site",idle="Entrez le nom de domaine que vous voulez",
 av="est disponible : nous pouvons l'enregistrer et créer votre site",tk="est déjà pris. S'il est à vous, nous branchons votre site dessus ; sinon essayez un autre nom",un="Vérification impossible pour le moment, réessayez",vt="Votre activité en une phrase",vb="Nous contacter",
 how="Comment ça marche",steps=["Vous entrez votre nom de domaine","Nous vérifions qu'il est libre ou qu'il est à vous","Nous concevons le design et rédigeons le contenu","Votre site est en ligne, HTTPS actif, domaine renouvelé automatiquement"],
 about="À propos",abt="Leadlike, c'est Maxime Seligman, à Jérusalem : plus de quinze ans dans le numérique, un seul interlocuteur, en français, hébreu et anglais.",
 faq="Questions fréquentes",qa=[("Le domaine m'appartient-il ?","Oui. Il est enregistré à votre nom et vous pouvez le transférer quand vous voulez."),("Qui s'occupe du renouvellement ?","Nous. Renouvellement automatique du domaine, HTTPS et DNS sont inclus."),("En quelle langue sera mon site ?","En français, en hébreu ou en anglais, avec l'écriture de droite à gauche pour l'hébreu."),("Puis-je modifier mon site ensuite ?","Oui. Dites-nous ce que vous voulez changer et nous mettons le site à jour.")],ft="Code sur GitHub",how2="Comment ça marche"),
"en":dict(dir="ltr",path="/en/",title="Leadlike – Your website on your own domain",desc="Type your domain name: Leadlike builds your site and handles the domain, DNS, design and renewals.",
 h1="Type your domain name. Your site appears.",sub="We handle the domain, DNS, hosting, design and renewals. You stay in control of your text.",ph="mysite.com",btn="Create my site",idle="Enter the domain name you want",
 av="is available: we can register it and build your site",tk="is already taken. If it is yours, we connect your site to it; otherwise try another name",un="Cannot check right now, please retry",vt="Your business in one sentence",vb="Contact us",
 how="How it works",steps=["You enter your domain name","We check it is free, or that it is yours","We design the site and write the content","Your site is live, HTTPS on, domain renewed automatically"],
 about="About",abt="Leadlike is Maxime Seligman, in Jerusalem: over fifteen years in digital, one single contact, in French, Hebrew and English.",
 faq="FAQ",qa=[("Do I own the domain?","Yes. It is registered in your name and you can transfer it any time."),("Who handles renewals?","We do. Automatic domain renewal, HTTPS and DNS are included."),("Which languages?","French, Hebrew or English, with proper right-to-left layout for Hebrew."),("Can I change my site later?","Yes. Tell us what to change and we update the site.")],ft="Code on GitHub",how2="How it works"),
"he":dict(dir="rtl",path="/he/",title="Leadlike – האתר שלכם על שם הדומיין שלכם",desc="הקלידו את שם הדומיין: Leadlike בונה את האתר ומטפלת בדומיין, ב-DNS, בעיצוב ובחידושים.",
 h1="מקלידים שם דומיין. האתר שלכם מופיע.",sub="אנחנו מטפלים בדומיין, ב-DNS, באחסון, בעיצוב ובחידושים. התוכן נשאר בשליטתכם.",ph="mysite.co.il",btn="צרו את האתר שלי",idle="הקלידו את שם הדומיין שאתם רוצים",
 av="פנוי: אפשר לרשום אותו ולבנות לכם אתר",tk="תפוס. אם הוא שלכם, נחבר אליו את האתר; אחרת נסו שם אחר",un="לא ניתן לבדוק כרגע, נסו שוב",vt="העסק שלכם במשפט אחד",vb="צרו קשר",
 how="איך זה עובד",steps=["מקלידים את שם הדומיין","בודקים שהוא פנוי או שהוא שלכם","מעצבים את האתר וכותבים את התוכן","האתר באוויר, HTTPS פעיל והדומיין מתחדש אוטומטית"],
 about="אודות",abt="Leadlike זה מקסים סליגמן, מירושלים: למעלה מחמש עשרה שנה בעולם הדיגיטלי, איש קשר אחד, בצרפתית, עברית ואנגלית.",
 faq="שאלות נפוצות",qa=[("האם הדומיין שלי?","כן. הוא רשום על שמכם וניתן להעבירו בכל עת."),("מי מטפל בחידוש?","אנחנו. חידוש אוטומטי של הדומיין, HTTPS ו-DNS כלולים."),("באילו שפות?","צרפתית, עברית או אנגלית, כולל פריסה מימין לשמאל לעברית."),("אפשר לשנות את האתר אחר כך?","כן. ספרו לנו מה לשנות ונעדכן את האתר.")],ft="הקוד ב-GitHub",how2="איך זה עובד"),
}
FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Hanken+Grotesk:wght@500;600;700&family=Heebo:wght@500;700;800&display=swap" rel="stylesheet">'
def lang(k):
    return '<div class="lang" dir="ltr">'+"".join(f'<a href="{p}"{" aria-current=\"page\"" if c==k else ""}>{n}</a>' for c,p,n in [("fr","/","FR"),("en","/en/","EN"),("he","/he/","עב")])+'</div>'
for k,t in L.items():
    out={"fr":"index.html","en":"en/index.html","he":"he/index.html"}[k]
    steps="".join(f"<li>{s}</li>" for s in t["steps"])
    faq="".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in t["qa"])
    ph=t["ph"]
    html=f'''<!doctype html><html lang="{k}" dir="{t['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title><meta name="description" content="{t['desc']}">
<link rel="canonical" href="https://leadlike.fr{t['path']}"><link rel="alternate" hreflang="fr" href="https://leadlike.fr/"><link rel="alternate" hreflang="en" href="https://leadlike.fr/en/"><link rel="alternate" hreflang="he" href="https://leadlike.fr/he/">
{FONTS}<link rel="stylesheet" href="/style.css"></head><body>
<div class="wrap"><header><a class="logo" href="{t['path']}" dir="ltr">lead<i>like</i></a><nav><a class="hide" href="#how">{t['how']}</a><a class="hide" href="#faq">{t['faq']}</a>{lang(k)}</nav></header>
<main><h1>{t['h1']}</h1><p class="sub">{t['sub']}</p>
<form class="browser" id="f" autocomplete="off" novalidate>
<div class="bar" dir="ltr"><div class="dots"><b></b><b></b><b></b></div>
<div class="addr"><input id="d" name="d" placeholder="{ph}" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="{t['idle']}"><button type="submit">{t['btn']}</button></div></div>
<div class="status" id="res" role="status" aria-live="polite">{t['idle']}</div>
<div class="view" id="view" aria-hidden="true"><div class="v-nav"><span class="v-logo" id="vl">{ph.split('.')[0]}</span><div class="v-links"><s></s><s></s><s></s></div></div>
<p class="v-title" id="vt">{t['vt']}</p><div class="v-line"></div><div class="v-line s"></div><span class="v-btn">{t['vb']}</span><div class="v-grid"><div></div><div></div><div></div></div></div>
</form>
<section class="blk" id="how"><h2>{t['how']}</h2><ol class="steps">{steps}</ol></section>
<section class="blk"><h2>{t['about']}</h2><p class="about">{t['abt']}</p></section>
<section class="blk" id="faq"><h2>{t['faq']}</h2>{faq}</section></main>
<footer><span>© 2026 Leadlike</span><a href="https://github.com/leadlike">{t['ft']}</a></footer></div>
<script>
var f=document.getElementById('f'),d=document.getElementById('d'),r=document.getElementById('res'),v=document.getElementById('view'),vl=document.getElementById('vl'),vt=document.getElementById('vt'),T0=vt.textContent;
function clean(s){{return s.trim().toLowerCase().replace(/^https?:\\/\\//,'').replace(/^www\\./,'').replace(/\\/.*$/,'')}}
function hue(s){{var h=0;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))%360;return h}}
d.addEventListener('input',function(){{var s=clean(d.value);r.className='status';r.textContent='{t['idle']}';
if(!s){{vl.textContent='{ph.split('.')[0]}';vt.textContent=T0;v.style.setProperty('--h',222);return}}
var n=s.split('.')[0];vl.textContent=n;vt.textContent=n.charAt(0).toUpperCase()+n.slice(1);v.style.setProperty('--h',hue(n))}});
f.addEventListener('submit',function(e){{e.preventDefault();var s=clean(d.value);if(!s)return;r.className='status';r.textContent='…';
fetch('/api/check?d='+encodeURIComponent(s)).then(function(x){{return x.json()}}).then(function(j){{
if(j.status==='available'){{r.className='status ok';r.textContent=s+' {t['av']}'}}else if(j.status==='taken'){{r.className='status ko';r.textContent=s+' {t['tk']}'}}else{{r.className='status';r.textContent='{t['un']}'}}}}).catch(function(){{r.textContent='{t['un']}'}})}});
</script></body></html>'''
    open(os.path.join(ROOT,out),"w").write(html)
open(os.path.join(ROOT,"style.css"),"w").write(CSS)
