import html, os
B=[
dict(slug="jerusalem-en-fauteuil-roulant",date="2018-02-12",dl="12 février 2018",title="Jérusalem en fauteuil roulant : accessible sur le papier, en pente dans la vie",img="rue-pavee.jpg",alt="Une rue pavée en pente dans le centre de Jérusalem, avec passage piéton, bornes et trottoirs étroits",cat="Accessibilité",
 lead="Jérusalem a fait beaucoup d'efforts pour l'accessibilité. Et pourtant, quand on se déplace en fauteuil roulant, une chose change tout : tout est en pente.",
 body=["Le 12 février 2018, en fin de matinée, j'ai pris cette photo dans une rue du centre-ville. Elle montre ce que je rencontre souvent : des pavés, un passage piéton, des bornes sur le trottoir, et une rue qui monte ou qui descend, rarement plate.",
 "Je me déplace en fauteuil roulant, et je veux te raconter Jérusalem telle que je la vis, avec mon amour pour cette ville et sans rien cacher. Sur le papier, la ville est assez accessible : il y a des passages piétons, des trottoirs abaissés, un tramway à plancher bas et des gares équipées d'ascenseurs. Mais Jérusalem est bâtie sur des collines, à plus de 700 mètres d'altitude, et ça se sent à chaque coin de rue.",
 "Le résultat : même quand tout est techniquement accessible, la pente rend le trajet fatigant, parfois dangereux, parfois impossible sans aide. Une rampe peut exister, mais si elle est raide, elle ne sert pas à grand-chose. Les pavés, jolis à regarder, secouent le fauteuil. Les bornes rétrécissent les passages. Un trajet qui paraît court sur une carte peut devenir une vraie expédition.",
 "Ce que je te conseille si tu te déplaces comme moi : repère ton trajet à l'avance, privilégie le tramway et les grands axes, prévois plus de temps que prévu et n'hésite pas à demander de l'aide. Et ce que je souhaite à Jérusalem : que l'accessibilité ne se mesure pas seulement à la présence d'une rampe, mais à la possibilité réelle de circuler seul, en confiance.",
 "J'aime cette ville, et c'est justement pour ça que je tiens à en parler. Si tu as des astuces pour circuler en fauteuil à Jérusalem, partage-les sur la page Facebook : elles aideront d'autres lecteurs."],
 fb="Jérusalem en fauteuil roulant : accessible sur le papier, en pente dans la vie. Le 12 février 2018, cette rue pavée du centre-ville m'a rappelé que tout est en pente à Jérusalem. Même quand tout est aux normes, la pente rend le trajet fatigant, voire impossible sans aide. J'aime cette ville, et j'en parle avec franchise. Maxime"),
dict(slug="tramway-de-jerusalem",date="2013-10-31",dl="31 octobre 2013",title="Le tramway de Jérusalem, un ruban argenté dans la ville",img="tramway.jpg",alt="Le tramway de Jérusalem sur son tracé, près de la rue Jaffa, par une belle journée",
 cat="Sorties",
 lead="Il y a des moyens de transport qui font partie du paysage. À Jérusalem, c'est lui : long, argenté, silencieux, il glisse entre les façades de pierre claire.",
 body=["Le 31 octobre 2013, en fin de matinée, j'ai croisé le tramway près de la rue Jaffa, sous un grand soleil d'automne. J'ai sorti mon téléphone, parce que je trouve cette rame magnifique : un long ruban argenté qui épouse la rue et que l'on voit arriver de loin, avec ses grandes baies vitrées.",
 "La ligne rouge a été inaugurée en 2011. Elle a changé la manière de se déplacer dans la ville : on traverse Jérusalem sans voiture, sans chercher à se garer, en regardant la ville défiler par la fenêtre. Sur son trajet, elle dessert notamment la rue Jaffa, le marché Mahane Yehuda et le Pont des Cordes, trois lieux dont je te parle aussi sur ce blog.",
 "Pourquoi je te le recommande ? Parce que c'est la façon la plus simple, la plus économique et la plus agréable de découvrir le centre de Jérusalem. Pas besoin de plan compliqué : tu montes, tu t'assois, et tu laisses la ville se dérouler. Un conseil d'amoureux de Jérusalem : à l'heure de pointe, prévois un peu de patience, et surtout garde un œil sur les arrêts, car on arrive vite à destination.",
 "Et toi, quel est ton souvenir du tramway ? Raconte-moi ta première rame dans les commentaires de la page Facebook."],
 fb="Jérusalem se visite aussi en tramway ! Le 31 octobre 2013, j'ai croisé cette rame près de la rue Jaffa, sous un grand soleil. La ligne rouge, ouverte en 2011, dessert la rue Jaffa, le marché Mahane Yehuda et le Pont des Cordes. Le moyen le plus simple de traverser la ville sans voiture. Maxime"),
dict(slug="jardin-de-lumieres-en-hiver",date="2023-01-26",dl="26 janvier 2023",title="Des lumières d'hiver dans un jardin de Jérusalem",img=None,alt="",cat="Sorties",
 lead="L'hiver à Jérusalem, ce sont des nuits fraîches, un ciel limpide et, parfois, des jardins qui s'illuminent.",
 body=["Le 26 janvier 2023, en fin d'après-midi, j'ai pris une photo dans un jardin de Jérusalem : des troncs d'arbres enveloppés de guirlandes blanches, des éclairages bleus entre les branches, un muret de pierre. En plein hiver, ça donne envie de se promener.",
 "Les coordonnées de ma photo me placent près du Jardin botanique de Givat Ram, qui fait partie de l'Université hébraïque et dont le nouveau jardin a été ouvert en 1954. Chaque hiver, un festival de lumières y est organisé le soir. Je te raconte ce que montre ma photo et ce que j'ai pu vérifier, sans rien inventer de plus : si tu y vas, tu trouveras sans doute des parcours lumineux à travers les arbres.",
 "Mon conseil pour une sortie d'hiver à Jérusalem : habille-toi chaudement, arrive à la tombée de la nuit, et laisse-toi guider par les lumières. C'est une sortie qui plaît aux grands comme aux petits, et qui change complètement l'ambiance d'un jardin que l'on connaît le jour."],
 fb="Un jardin qui s'illumine en plein hiver ! Le 26 janvier 2023, j'ai pris cette photo près du Jardin botanique de Givat Ram : des troncs enveloppés de guirlandes et des éclairages bleus entre les branches. Une jolie idée de sortie pour les soirées fraîches de Jérusalem. Maxime"),
dict(slug="shuk-mahane-yehuda-la-nuit",date="2023-07-02",dl="2 juillet 2023",title="Le shuk Mahane Yehuda, la nuit tombée",img="shuk.jpg",alt="Guirlandes lumineuses au-dessus d'une allée du shuk Mahane Yehuda la nuit",cat="Gastronomie",
 lead="Le jour, on y vient pour les épices et les fruits. Le soir, le shuk change de visage et se transforme en grande fête de ruelles.",
 body=["Le 2 juillet 2023, vers 22 heures, j'étais dans les allées du shuk Mahane Yehuda. Au-dessus de ma tête, des guirlandes lumineuses tendues d'un côté à l'autre de la ruelle ; autour de moi, des étals de foulards et de chapeaux, des verres qui trinquent, du monde partout. L'ambiance était déjà à la fête.",
 "Ce marché a été ouvert en 1887 et reste le grand marché de Jérusalem. Pendant très longtemps, il n'était fait que d'étals de produits frais, et il se vidait à la nuit tombée. Depuis une dizaine d'années, une partie des échoppes est devenue bar ou restaurant, et c'est devenu l'un des cœurs de la vie nocturne de la ville. Des chiffres de 2017 comptaient plus de 400 commerces, dont une partie de bars et restaurants.",
 "Mon conseil : viens en fin de journée, au moment où la lumière change, quand les rideaux des étals se baissent et que les terrasses se remplissent. Prends le temps de te perdre dans les petites rues, et laisse-toi tenter par ce qui sent bon. Le jeudi soir est connu pour être le plus animé.",
 "Le shuk est aussi desservi par le tramway, ce qui est bien pratique pour rentrer sans voiture. Et toi, quelle est ton allée préférée ?"],
 fb="Le shuk Mahane Yehuda, la nuit tombée ! Le 2 juillet 2023, vers 22 heures, des guirlandes lumineuses au-dessus de la ruelle et une ambiance de fête. Ouvert en 1887, le marché est devenu l'un des cœurs de la vie nocturne de Jérusalem. Mon conseil : viens en fin de journée, quand la lumière change. Maxime"),
dict(slug="concert-a-la-piscine-du-sultan",date="2023-08-17",dl="17 août 2023",title="Un concert d'été à la Piscine du Sultan",img=None,alt="",cat="Culture",
 lead="Un soir d'été, une scène éclairée, et les remparts de la Vieille Ville en toile de fond : difficile de faire plus Jérusalem.",
 body=["Le 17 août 2023, en fin de soirée, j'étais au concert de la Piscine du Sultan, juste au pied des remparts de la Vieille Ville. Une soirée d'été comme on les aime à Jérusalem.",
 "Le lieu était un bassin d'eau d'époque ottomane, remis en état au XVIe siècle sous Soliman le Magnifique. Un amphithéâtre y a été aménagé en 1981, et il a été inauguré par un concert de l'Orchestre philharmonique d'Israël dirigé par Leonard Bernstein. C'est aujourd'hui l'une des grandes salles de concert en plein air de Jérusalem, surtout en été.",
 "Ce soir-là, une foule immense, une scène éclairée de violet et de rose, des guirlandes lumineuses tendues au-dessus de la vallée. Quand la musique démarre dans un tel décor, il est difficile de ne pas être ému.",
 "Mon conseil : arrive en avance pour profiter de l'atmosphère, prends une petite veste pour la fraîcheur du soir, et vérifie la programmation à l'avance, car les concerts affichent vite complet."],
 fb="Un concert d'été à la Piscine du Sultan, au pied des remparts de la Vieille Ville ! Le 17 août 2023, une scène éclairée de violet et de rose, des guirlandes au-dessus de la vallée. Un bassin ottoman devenu amphithéâtre, inauguré en 1981 avec Leonard Bernstein. Une soirée inoubliable. Maxime"),
dict(slug="le-pont-des-cordes",date="2023-11-25",dl="25 novembre 2023",title="Le Pont des Cordes, un soir de novembre",img=None,alt="",cat="Sorties",
 lead="Il y a des soirs où Jérusalem me fait simplement sourire. Celui-ci en fait partie.",
 body=["Le 25 novembre 2023, un peu après 18 heures, je suis passé devant le Pont des Cordes alors que la nuit tombait et qu'il brillait déjà de toutes ses lumières. Je ne m'en lasse pas.",
 "Ce pont suspendu a été dessiné par l'architecte espagnol Santiago Calatrava et inauguré en 2008. Son mât incliné s'élève à 118 mètres, et sa silhouette rappelle la harpe du roi David. Ses lumières LED ont été renouvelées en 2020, et le soir, c'est un vrai spectacle.",
 "Il se trouve à l'entrée ouest de Jérusalem, près de la gare routière centrale, et le tramway passe dessus. Si tu arrives à Jérusalem à la tombée de la nuit, lève les yeux : c'est la plus belle des portes d'entrée.",
 "Mon conseil : viens à l'heure bleue, juste après le coucher du soleil, pour profiter à la fois du ciel et des lumières."],
 fb="Le Pont des Cordes un soir de novembre ! Le 25 novembre 2023, juste après 18 heures, il brillait déjà de toutes ses lumières. Dessiné par Santiago Calatrava et inauguré en 2008, 118 mètres de mât. La plus belle des portes d'entrée de Jérusalem. Maxime"),
dict(slug="gare-yitzhak-navon",date="2024-01-03",dl="3 janvier 2024",title="La gare Yitzhak Navon : 80 mètres sous Jérusalem",img="gare-navon.jpg",alt="Maxime en selfie devant le grand « I ♥ JLM » lumineux de la gare Yitzhak Navon",cat="Sorties",
 lead="Il faut descendre pour arriver, et remonter pour voir le jour. Bienvenue dans la gare la plus profonde de Jérusalem.",
 body=["Le 3 janvier 2024, un peu après 22 heures, me voici devant le grand « I ♥ JLM » lumineux de la gare Yitzhak Navon. Un selfie, un grand sourire : on ne remonte pas de si profond sans avoir envie de le fêter !",
 "Ouverte le 25 septembre 2018 près de la gare routière centrale, cette gare a ses quais à 80 mètres sous le niveau de la rue. C'est la gare ferroviaire de voyageurs la plus profonde d'Israël, et l'une des plus profondes du monde. On y descend et on en remonte par des escalators et des ascenseurs rapides : la descente est un vrai petit voyage en soi.",
 "Elle porte le nom de Yitzhak Navon, cinquième président d'Israël et enfant de Jérusalem. C'est le terminus du train rapide Tel-Aviv–Jérusalem, que l'on rejoint en une grosse demi-heure.",
 "Mon conseil d'amoureux de Jérusalem : prévois quelques minutes de marge avant ton train, et profite du trajet. Quand on arrive en haut, la ville est là."],
 fb="La gare de Jérusalem la plus profonde ! Le 3 janvier 2024, devant le grand « I ♥ JLM » lumineux de la gare Yitzhak Navon, dont les quais sont à 80 mètres sous la rue. On y descend et on en remonte par escalators et ascenseurs rapides, et on arrive au bout à Jérusalem. Maxime"),
dict(slug="mamilla-un-soir-d-hiver",date="2024-01-06",dl="6 janvier 2024",title="Mamilla un soir d'hiver : girafes en pierre blanche et guirlandes",img=None,alt="",cat="Sorties",
 lead="Un samedi soir de janvier, une rue piétonne, de la pierre de Jérusalem et des guirlandes lumineuses : Mamilla en hiver est un enchantement.",
 body=["Un samedi soir de janvier, j'ai flâné dans l'avenue Mamilla, à deux pas de la porte de Jaffa. J'adore cette rue le soir, quand les guirlandes s'allument au-dessus des façades de pierre de Jérusalem.",
 "C'est une rue piétonne d'environ 600 mètres, dessinée par l'architecte Moshe Safdie et ouverte en 2007-2008, avec une centaine de boutiques, de cafés et de restaurants. Elle relie la porte de Jaffa au centre-ville.",
 "En chemin, une famille de girafes et de zèbres en statues m'a fait sourire. C'est un détour amusant à faire en famille, et une belle manière de finir la semaine.",
 "Mon conseil : promène-toi sans te presser, entre dans une boutique ou deux, et finis par un café en terrasse si le temps le permet. La vue sur les remparts n'est jamais loin."],
 fb="Mamilla un soir d'hiver ! Le 6 janvier 2024, une rue piétonne, de la pierre de Jérusalem et des guirlandes lumineuses, à deux pas de la porte de Jaffa. Et sur le chemin, des girafes et des zèbres en statues. Une jolie sortie pour finir la semaine. Maxime"),
]
B.sort(key=lambda b:b["date"])
CSS="""body{font-family:Georgia,'Times New Roman',serif;margin:0;background:#fbf7f0;color:#2b2622;line-height:1.7}
header{background:#e8c38a;padding:28px 20px;text-align:center}header a{color:#4a2f12;text-decoration:none}
h1{margin:0;font-size:2.2rem}.tag{margin:6px 0 0;font-style:italic}
main{max-width:760px;margin:0 auto;padding:24px 18px}
article.card{background:#fff;border-radius:10px;padding:18px;margin:18px 0;box-shadow:0 1px 6px rgba(0,0,0,.08)}
article.card h2{margin:4px 0 8px}.d{color:#8a5a2b;font-size:.9rem;text-transform:uppercase;letter-spacing:.06em}
img{max-width:100%;border-radius:8px}footer{text-align:center;padding:30px;color:#7a6d60}a{color:#9a5d1b}
.lead{font-size:1.15rem;font-weight:bold}.sign{font-style:italic}"""
def page(title,body,desc):
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><style>{CSS}</style></head><body><header><a href="/"><h1>Jerusalaime</h1><p class="tag">Les meilleurs plans de Jérusalem, par Maxime</p></a></header><main>{body}</main><footer>© Maxime — Jerusalaime · <a href="https://www.facebook.com/jerusalaime">Page Facebook</a></footer></body></html>"""
cards=[]
for b in B:
    im=f'<p><img src="/img/{b["img"]}" alt="{html.escape(b["alt"])}"></p>' if b["img"] else ""
    paras="".join(f"<p>{html.escape(p)}</p>" for p in b["body"])
    art=f'<p class="d">{b["dl"]} · {b["cat"]}</p><h1 style="font-size:1.9rem">{html.escape(b["title"])}</h1><p class="lead">{html.escape(b["lead"])}</p>{im}{paras}<p class="sign">Maxime</p><p><a href="/">← Tous les billets</a></p>'
    os.makedirs(b["slug"],exist_ok=True)
    open(f'{b["slug"]}/index.html','w').write(page(b["title"]+" — Jerusalaime",art,b["lead"]))
    cards.append(f'<article class="card"><p class="d">{b["dl"]} · {b["cat"]}</p><h2><a href="/{b["slug"]}/">{html.escape(b["title"])}</a></h2><p>{html.escape(b["lead"])}</p></article>')
open("index.html","w").write(page("Jerusalaime — les meilleurs plans de Jérusalem","<p>Bienvenue ! Je suis Maxime, amoureux de Jérusalem. Voici mes billets, du plus ancien au plus récent, chacun daté du jour de ma photo.</p>"+"".join(cards),"Les meilleurs plans de Jérusalem et de ses environs, racontés par Maxime."))
open("robots.txt","w").write("User-agent: *\nAllow: /\n")
import json;json.dump(B,open("posts.json","w"),ensure_ascii=False,indent=1)
print([b["slug"] for b in B])
