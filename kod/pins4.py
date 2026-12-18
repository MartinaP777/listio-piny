"""Listio piny 21.–31. 12. 2026 – generator (jako pins3.py + nove designy, noviny, cedule)."""
import subprocess, os, csv
from PIL import Image
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = REPO + "/zdroje/frames/"   # snimky obrazovek pozvanek z videi
D = REPO + "/zdroje/"          # fotky planovace a rozlucky
OUT = REPO + "/out"; os.makedirs(OUT, exist_ok=True)  # vystup (neni v gitu)

TH = {
 "green": dict(bg="radial-gradient(ellipse at 50% 45%, #1f6b3f 0%, #0f3d24 70%)", fg="#fbf6ea", acc="#d9b768", pill="#d9b768", pillfg="#173d26"),
 "burg":  dict(bg="radial-gradient(ellipse at 50% 45%, #8a2b45 0%, #4a1020 75%)", fg="#fbf1ea", acc="#e3c07a", pill="#e3c07a", pillfg="#4a1020"),
 "pink":  dict(bg="radial-gradient(ellipse at 50% 45%, #fbe9ec 0%, #f2cfd6 80%)", fg="#6e2a3a", acc="#b4536b", pill="#b4536b", pillfg="#ffffff"),
 "navy":  dict(bg="radial-gradient(ellipse at 50% 45%, #1d3a66 0%, #0b1a33 75%)", fg="#f4f1ea", acc="#d6b36c", pill="#d6b36c", pillfg="#0b1a33"),
 "black": dict(bg="radial-gradient(ellipse at 50% 45%, #2b2433 0%, #0c0a10 75%)", fg="#f8f1e2", acc="#d8b25e", pill="#d8b25e", pillfg="#15110c"),
 "rose":  dict(bg="radial-gradient(ellipse at 50% 45%, #f7e6dc 0%, #e2bfae 85%)", fg="#5f3428", acc="#9a5a45", pill="#8f4e3a", pillfg="#ffffff"),
 "ivory": dict(bg="radial-gradient(ellipse at 50% 40%, #fbfaf6 0%, #e6e3d8 85%)", fg="#4a4233", acc="#8a7442", pill="#6f5d34", pillfg="#ffffff"),
 "red":   dict(bg="radial-gradient(ellipse at 50% 45%, #a3142a 0%, #560814 78%)", fg="#fff5ee", acc="#f0cd8a", pill="#f0cd8a", pillfg="#560814"),
 "gray":  dict(bg="radial-gradient(ellipse at 50% 40%, #f7f7f5 0%, #dcdbd7 85%)", fg="#262626", acc="#6b6862", pill="#262626", pillfg="#ffffff"),
 "cream": dict(bg="radial-gradient(ellipse at 50% 40%, #fbf5ee 0%, #efe2d6 85%)", fg="#5e2b36", acc="#9a5a68", pill="#8c3f52", pillfg="#ffffff"),
}

def phone(img, w, x, y, rot=0, z=1, play=False, label=None, lc="#fff", playcol="#333"):
    h = w * 2.04
    pb = (f'<div class="play" style="width:{w*.34}px;height:{w*.34}px"><div class="tri" style="border-left:{w*.11}px solid {playcol};'
          f'border-top:{w*.07}px solid transparent;border-bottom:{w*.07}px solid transparent"></div></div>') if play else ""
    lab = (f'<div style="position:absolute;left:{x}px;top:{y+h+16}px;width:{w}px;z-index:5;text-align:center;font:600 30px Poppins;'
           f'letter-spacing:4px;color:{lc}">{label}</div>') if label else ""
    return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);z-index:{z}">'
            f'<div class="scr" style="background-image:url(\'file://{F}{img}.jpg\')"></div><div class="notch"></div>{pb}</div>{lab}')

def card(path, x, y, w, h, rot=0, pos="center"):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);border-radius:28px;'
            f'background:url(\'file://{path}\') {pos}/cover;box-shadow:0 25px 55px rgba(0,0,0,.25);border:10px solid #fff"></div>')

def bubble(text, x, y):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;z-index:6;background:#fff;color:#2b2b2b;font:500 28px Poppins;'
            f'padding:18px 26px;border-radius:26px 26px 26px 6px;box-shadow:0 10px 25px rgba(0,0,0,.18)">{text}</div>')

def page(t, kicker, head, body, sub, pill, hsize=92):
    T = TH[t]
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
    @font-face{{font-family:Lora;src:url(file:///usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf)}}
    @font-face{{font-family:Lora;font-style:italic;src:url(file:///usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf)}}
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:1000px;height:1500px;overflow:hidden;background:{T['bg']};font-family:Lora,serif;color:{T['fg']};position:relative}}
    .k{{position:absolute;top:70px;width:100%;text-align:center;font:600 30px Poppins;letter-spacing:6px;color:{T['acc']}}}
    .h{{position:absolute;top:125px;left:40px;right:40px;text-align:center;font-weight:600;font-size:{hsize}px;line-height:1.08}}
    .ph{{position:absolute;background:#111;border-radius:52px;padding:13px;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
    .scr{{width:100%;height:100%;border-radius:40px;background-size:cover;background-position:center}}
    .notch{{position:absolute;top:24px;left:50%;transform:translateX(-50%);width:28%;height:22px;background:#111;border-radius:12px}}
    .play{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);border-radius:50%;background:rgba(255,255,255,.9);display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px rgba(0,0,0,.3)}}
    .tri{{width:0;height:0;margin-left:8px}}
    .sub{{position:absolute;bottom:232px;width:100%;text-align:center;font-size:50px;font-style:italic;font-weight:500}}
    .pill{{position:absolute;bottom:118px;left:50%;transform:translateX(-50%);background:{T['pill']};color:{T['pillfg']};font:600 30px Poppins;padding:16px 40px;border-radius:50px;white-space:nowrap}}
    .brand{{position:absolute;bottom:45px;width:100%;text-align:center;font:600 26px Poppins;letter-spacing:10px;color:{T['acc']}}}
    </style></head><body><div class="k">{kicker}</div><div class="h">{head}</div>{body}
    <div class="sub">{sub}</div><div class="pill">{pill}</div><div class="brand">LISTIO</div></body></html>'''

CZP = "Šablona v Canvě · pošlete přes WhatsApp"
ENP = "Canva template · send via WhatsApp"
PC = {"green": "#173d26", "burg": "#6b1a30", "pink": "#b4536b", "navy": "#0b1a33", "black": "#15110c", "rose": "#8f4e3a", "ivory": "#6f5d34", "red": "#7a0f20", "gray": "#262626"}

def three(a, b, c, t):  # 3 mobily, prostredni s play
    return phone(a, 295, 60, 470, -8, 1) + phone(b, 335, 332, 420, 0, 3, play=True, playcol=PC[t]) + phone(c, 295, 645, 470, 8, 1)
def two(a, b, la, lb, t):
    return phone(a, 330, 125, 400, -5, 2, label=la, lc=TH[t]['acc']) + phone(b, 330, 545, 400, 5, 2, label=lb, lc=TH[t]['acc'])
def pair(a, b, t, bub):
    return phone(a, 360, 95, 420, -4, 2, play=True, playcol=PC[t]) + phone(b, 330, 565, 480, 5, 1) + bubble(bub, 500, 410)
def single(a, t, items):
    li = "".join(f'<div style="margin:0 0 34px;font:600 40px Poppins">✓ {i}</div>' for i in items)
    return phone(a, 360, 560, 400, 4, 2, play=True, playcol=PC[t]) + f'<div style="position:absolute;left:60px;top:540px;width:500px;color:{TH[t]["fg"]}">{li}</div>'

def cardlist(path, t, items, rot=-3, pos="center"):  # fotka vlevo + seznam vpravo (planovac)
    li = "".join(f'<div style="margin:0 0 34px;font:600 38px Poppins">✓ {i}</div>' for i in items)
    return card(path, 55, 450, 470, 640, rot, pos) + f'<div style="position:absolute;left:575px;top:560px;width:400px;color:{TH[t]["fg"]}">{li}</div>'


E = REPO + "/etsy-fotky/"
def wide(path, rot=0, y=440): return card(path, 40, y, 920, 736, rot)          # fotka tiskovin na celou sirku
def sheets(a, b):                                                              # dve strany planovace A4
    return card(E + "k7/" + a, 90, 440, 480, 679, -4) + card(E + "k7/" + b, 440, 470, 480, 679, 4)
def sheetlist(a, t, items, rot=-3):
    li = "".join(f'<div style="margin:0 0 34px;font:600 38px Poppins">✓ {i}</div>' for i in items)
    return card(E + "k7/" + a, 55, 440, 480, 679, rot) + f'<div style="position:absolute;left:590px;top:560px;width:390px;color:{TH[t]["fg"]}">{li}</div>'
P = []
def add(*a): P.append(a)
PL = D + "Listio-planovac-foto.jpg"
PLC = "Česky · k tisku i do tabletu"; TIS = "Šablona v Canvě · upravíte a vytisknete"
SVP, PLS, MIN, RUZ, WVI = "Svatební video pozvánka", "Plánování svatby", "Minimalistický styl", "Růžová svatba inspirace", "Wedding Video Invitations"
G, BB, V, BE, N, PB, PN = "4516268309", "4612705891", "4516360870", "4516370312", "4516244917", "4610369897", "4456042662"
CZ, RG, BR, CR, CB = "4500974020", "4481299342", "4509037849", "4515155048", "4492805289"
NO, NB, CE = "4456041521", "4456618831", "4457116228"
T1, T2, T3 = "09:30", "13:30", "20:30"
IT = ["vaše fotka a hudba", "harmonogram dne", "potvrzení účasti", "vše upravíte v Canvě"]
def day(n): return f"2026-12-{n}"

add("listio-noviny-uvod", day(21), T1, PLS, NO, "noviny", 1,
    "Svatební noviny šablona Canva – 8 stran k vytištění pro hosty",
    "Svatební noviny pro hosty: 8 stran s programem, rozhovorem se snoubenci, představením svědků, hrami a menu. Texty i fotky vyměníte v Canvě a vytisknete doma nebo v copy centru. 📰 Stáhněte si šablonu na Etsy.",
    "svatební noviny, svatební noviny šablona, zábava pro hosty, svatební tiskoviny, svatba 2027",
    page("cream", "SVATEBNÍ NOVINY", "Noviny, které si<br><i>hosté nechají</i>", wide(E + "u5/noviny-fotka1.jpg"), "8 stran o vás dvou", TIS, hsize=86))
add("listio-cernozlata-elegance", day(21), T2, SVP, CZ, "cernozlata", 1,
    "Svatební video pozvánka černá a zlatá – šablona v Canvě",
    "Svatební video pozvánka v černé a zlaté pro elegantní večerní svatbu. Zlaté jiskry, vaše fotka, hudba, harmonogram i potvrzení účasti – upravíte v Canvě a pošlete přes WhatsApp. ✨ Stáhněte si šablonu na Etsy.",
    "svatební video pozvánka, černá svatba, zlatá svatba, elegantní svatba, svatební oznámení",
    page("black", "ČERNÁ &amp; ZLATÁ", "Večerní svatba<br><i>ve zlatě</i>", three("v8_rsvp", "v8_foto", "v8_datum", "black"), "Animovaná pozvánka s hudbou", CZP, hsize=86))
add("listio-rosegold-saten", day(21), T3, SVP, RG, "rosegold", 1,
    "Svatební video pozvánka rose gold – satén a zlaté písmo",
    "Svatební video pozvánka rose gold se zlatým písmem na jemném saténu. Přidáte svou fotku, hudbu a datum v Canvě a pošlete ji hostům do mobilu. 🤍 Stáhněte si šablonu na Etsy.",
    "rose gold svatba, svatební video pozvánka, zlatá svatba, šablona canva, svatební oznámení",
    page("rose", "ROSE GOLD SVATBA", "Jemná jako<br><i>satén</i>", three("v4_rsvp", "v4_foto", "v4_datum", "rose"), "Video pozvánka se zlatým písmem", CZP))
add("listio-cedule-sada", day(22), T1, PLS, CE, "cedule", 1,
    "Svatební cedule šablony – 12 minimalistických cedulí k tisku",
    "Svatební cedule v jednom stylu: menu, harmonogram, zasedací pořádek, čísla stolů, fotokoutek, kniha vzkazů a další. 12 šablon upravíte v Canvě a vytisknete. 🤍 Stáhněte si sadu na Etsy.",
    "svatební cedule, zasedací pořádek, svatební menu, čísla stolů, minimalistická svatba",
    page("gray", "SVATEBNÍ CEDULE", "12 cedulí<br><i>v jednom stylu</i>", wide(E + "u5/cedule-cz-prehled.jpg"), "Menu, stoly, harmonogram", TIS))
add("listio-smaragdova-hoste", day(22), T2, SVP, G, "smaragd", 8,
    "Svatební video pozvánka s dress codem – smaragdově zelená",
    "Svatební video pozvánka, která odpoví na otázky hostů: kde se ubytovat, co si vzít na sebe a komu zavolat. Smaragdově zelená, s hudbou a fotkou, úprava v Canvě. 💚 Stáhněte si šablonu na Etsy.",
    "svatební video pozvánka, dress code svatba, zelená svatba, informace pro hosty, svatební oznámení",
    page("green", "INFORMACE PRO HOSTY", "Co na sebe?<br><i>Napoví pozvánka</i>", single("g_info", "green", ["dress code v barvách", "ubytování pro hosty", "harmonogram dne", "potvrzení účasti"]), "Smaragdová video pozvánka", CZP, hsize=88))
add("listio-en-pink-engaged", day(22), T3, WVI, PB, "pink-bil-en", 3,
    "Pink Wedding Video Invitation in English and Czech – Canva",
    "Pink wedding video invitation in two languages, English and Czech. Made for couples with guests from abroad: add your photo, music and details in Canva and send it to every phone. 🌸 Download the template on Etsy today.",
    "wedding video invitation, bilingual wedding invitation, pink wedding, canva template, digital wedding invitation",
    page("pink", "ENGLISH &amp; CZECH", "One invitation,<br><i>two languages</i>", two("pe_date_w", "p_date_w", "ENGLISH", "ČESKY", "pink"), "Pink floral video invitation", ENP))
add("listio-planovac-posledni-chvile", day(23), T1, PLS, PN, "planovac", 9,
    "Dárek pro snoubence na poslední chvíli – svatební plánovač PDF",
    "Dárek pro snoubence na poslední chvíli: svatební plánovač PDF česky stáhnete hned, vytisknete doma a svážete stuhou. Checklisty, rozpočet, hosté i zasedací pořádek. 🎁 Stáhněte si plánovač na Etsy.",
    "dárek pro snoubence, svatební plánovač, dárek k zásnubám, dárek na poslední chvíli, svatba 2027",
    page("cream", "DÁREK PRO SNOUBENCE", "Dárek na<br><i>poslední chvíli</i>", sheets("k7-p01.png", "k7-p04.png"), "Stáhnete, vytisknete, zabalíte", PLC))
add("listio-bile-ruze-nezna", day(23), T2, SVP, BR, "bile-ruze", 1,
    "Svatební video pozvánka s bílými růžemi – šablona Canva",
    "Svatební video pozvánka s bílými růžemi a zlatým písmem – něžná a nadčasová. S fotkou, hudbou, harmonogramem a potvrzením účasti, úprava v Canvě za pár minut. 🤍 Stáhněte si šablonu na Etsy.",
    "bílá svatba, bílé růže, svatební video pozvánka, něžná svatba, svatební oznámení",
    page("ivory", "BÍLÉ RŮŽE", "Něžná<br><i>a nadčasová</i>", three("v11_datum", "v11_foto", "v11_rsvp", "ivory"), "Video pozvánka s hudbou", CZP))
add("listio-namornicka-fotka", day(23), T3, SVP, N, "namornicka", 6,
    "Svatební video pozvánka s vlastní fotkou a hudbou – modrá",
    "Svatební video pozvánka s vaší fotkou a oblíbenou písničkou v námořnické modré se zlatou. V Canvě vyměníte fotku, jména a datum a pozvánka je připravená k odeslání. 💙 Stáhněte si šablonu na Etsy.",
    "svatební video pozvánka, pozvánka s fotkou, modrá svatba, šablona canva, svatební oznámení",
    page("navy", "S VAŠÍ FOTKOU A HUDBOU", "Vaše fotka,<br><i>vaše písnička</i>", pair("n_photo", "n_date_w", "navy", "To je krásné! 😍"), "Modrozlatá video pozvánka", CZP))
add("listio-novinycb-uvod", day(24), T1, PLS, NB, "novinycb", 1,
    "Černobílé svatební noviny – šablona Canva, levný tisk na A4",
    "Černobílé svatební noviny na 8 stran: program, rozhovor s novomanželi, svatební hry, kvíz i menu. Vytisknete je levně na běžné A4. Texty a fotky upravíte v Canvě. 🖤 Stáhněte si šablonu na Etsy.",
    "svatební noviny, černobílá svatba, zábava pro hosty, svatební tiskoviny, levná svatba",
    page("gray", "ČERNOBÍLÉ NOVINY", "Svatební noviny<br><i>za pár korun</i>", wide(E + "u5/novinycb-fotka2.jpg"), "Levný černobílý tisk na A4", TIS, hsize=86))
add("listio-ruzova-vanoce", day(24), T2, RUZ, PB, "pink-bil", 6,
    "Růžová svatba 2027 – video pozvánka pro čerstvě zasnoubené",
    "Růžová svatba 2027 začíná zásnubami pod stromečkem. Květinovou video pozvánku česky i anglicky upravíte v Canvě a pošlete rodině i přátelům do mobilu. 🌸 Stáhněte si šablonu na Etsy.",
    "růžová svatba, svatba 2027, zásnuby, svatební video pozvánka, svatební oznámení",
    page("pink", "ZÁSNUBY POD STROMEČKEM", "Řekla <i>ano!</i><br>Co teď?", pair("p_photo", "p_ph2", "pink", "Budeme se brát! 💍"), "Dejte to vědět video pozvánkou", CZP))
add("listio-en-burgundy-engaged", day(24), T3, WVI, BE, "burgundy-en", 6,
    "Engaged at Christmas? Burgundy Wedding Video Invitation",
    "Engaged at Christmas? Share the date with a burgundy and gold wedding video invitation. Add your photo, music and details in Canva and send it to your guests by WhatsApp or text. 🍷 Download the template on Etsy.",
    "engaged at christmas, wedding video invitation, burgundy wedding, save the date video, canva template",
    page("burg", "JUST ENGAGED?", "She said yes!<br><i>Now tell everyone</i>", three("b_en", "be_photo", "be_date_w", "burg"), "Burgundy &amp; gold video invitation", ENP, hsize=86))
add("listio-planovac-rekla-ano", day(25), T1, PLS, PN, "planovac", 10,
    "Zásnuby o Vánocích – svatební checklist na prvních 12 měsíců",
    "Zásnuby o Vánocích a nevíte, kde začít? Svatební checklist v plánovači PDF vás provede od termínu a rozpočtu přes místo a fotografa až po svatební den. Česky. 💍 Stáhněte si plánovač na Etsy.",
    "zásnuby o vánocích, svatební checklist, plánování svatby, svatební plánovač, svatba 2027",
    page("cream", "ZÁSNUBY O VÁNOCÍCH", "Prsten máme.<br><i>Co dál?</i>", sheetlist("k7-p04.png", "cream", ["termín svatby", "rozpočet a styl", "místo obřadu", "fotograf"]), "Checklist 12 měsíců předem", PLC))
add("listio-smaragdova-vanoce", day(25), T2, SVP, G, "smaragd", 9,
    "Svatební oznámení do mobilu – zelená video pozvánka, Canva",
    "Svatební oznámení do mobilu místo obálek: smaragdová video pozvánka s hudbou, fotkou a datem svatby. Upravíte v Canvě a pošlete celé rodině najednou přes WhatsApp. 💚 Stáhněte si šablonu na Etsy.",
    "svatební oznámení, svatební video pozvánka, pozvánka do mobilu, zelená svatba, svatba 2027",
    page("green", "SVATEBNÍ OZNÁMENÍ", "Celá rodina<br><i>to ví hned</i>", pair("g_title", "g_date_w", "green", "Přijedeme všichni! ✓✓"), "Smaragdová video pozvánka", CZP))
add("listio-cervene-ruze", day(25), T3, SVP, CR, "cervene-ruze", 1,
    "Svatební video pozvánka s červenými růžemi – romantická",
    "Svatební video pozvánka s červenými růžemi a zlatým písmem pro romantickou svatbu. Fotka, hudba, harmonogram a potvrzení účasti – vše upravíte v Canvě. 🌹 Stáhněte si šablonu na Etsy.",
    "červené růže svatba, romantická svatba, svatební video pozvánka, červená svatba, svatební oznámení",
    page("red", "ČERVENÉ RŮŽE", "Romantika,<br><i>jak má být</i>", three("v12_datum", "v12_foto", "v12_rsvp", "red"), "Video pozvánka s hudbou", CZP))
add("listio-cedule-harmonogram", day(26), T1, MIN, CE, "cedule", 2,
    "Harmonogram svatby – cedule k tisku v minimalistickém stylu",
    "Harmonogram svatby na ceduli, aby hosté věděli, kdy je obřad, krájení dortu i tanec. Součást sady 12 minimalistických cedulí, kterou upravíte v Canvě a vytisknete. 🤍 Stáhněte si sadu na Etsy.",
    "harmonogram svatby, svatební cedule, minimalistická svatba, svatební menu, svatební výzdoba",
    page("gray", "HARMONOGRAM SVATBY", "Hosté se<br><i>neztratí</i>", wide(E + "u5/cedule-cz-harmonogram.jpg"), "Součást sady 12 cedulí", TIS))
add("listio-vinova-odpoved", day(26), T2, SVP, V, "vinova", 5,
    "Vínová svatba 2027 – svatební video pozvánka s harmonogramem",
    "Vínová svatba 2027 a pozvánka, která k ní ladí: video s hudbou, vaší fotkou, harmonogramem dne a potvrzením účasti. Úprava v Canvě, odeslání přes WhatsApp. 🍷 Stáhněte si šablonu na Etsy.",
    "vínová svatba, svatba 2027, svatební video pozvánka, harmonogram svatby, svatební oznámení",
    page("burg", "VÍNOVÁ SVATBA 2027", "Obřad, oběd<br><i>i první tanec</i>", single("b_harm", "burg", IT), "Celý den v jedné pozvánce", CZP))
add("listio-cernozlata-silvestr", day(26), T3, SVP, CZ, "cernozlata", 2,
    "Svatba na Silvestra? Černozlatá svatební video pozvánka",
    "Svatba na Silvestra nebo večerní hostina? Černozlatá svatební video pozvánka se zlatými jiskrami naladí hosty už v mobilu. Fotka, hudba i RSVP, úprava v Canvě. ✨ Stáhněte si šablonu na Etsy.",
    "silvestrovská svatba, svatební video pozvánka, černá a zlatá svatba, zimní svatba, pozvánka do mobilu",
    page("black", "SVATBA NA SILVESTRA", "Jiskří jako<br><i>půlnoc</i>", pair("v8_datum", "v8_rsvp", "black", "Budeme tam! 🥂"), "Černozlatá video pozvánka", CZP))
add("listio-planovac-rozpocet3", day(27), T1, PLS, PN, "planovac", 11,
    "Rozpočet svatby krok za krokem – tabulka v plánovači PDF",
    "Rozpočet svatby si sepište dřív, než začnete rezervovat. V plánovači PDF najdete připravené položky: místo, občerstvení, šaty, fotograf, tiskoviny i rezervu na ostatní. Česky. 💍 Stáhněte si ho na Etsy.",
    "rozpočet svatby, kolik stojí svatba, svatební plánovač, plánování svatby, svatební checklist",
    page("cream", "ROZPOČET SVATBY", "Na co<br><i>nezapomenout?</i>", sheetlist("k7-p11.png", "cream", ["místo a ubytování", "občerstvení", "šaty a oblek", "foto a hudba"], 3), "Položky už máte připravené", PLC))
add("listio-bile-ruze-minimal", day(27), T2, MIN, BR, "bile-ruze", 2,
    "Bílá svatba – minimalistická svatební video pozvánka do mobilu",
    "Bílá svatba v jednoduchém stylu: minimalistická svatební video pozvánka s bílými růžemi, zlatým písmem a vaší fotkou. Úprava v Canvě, odeslání přes WhatsApp. 🤍 Stáhněte si šablonu na Etsy.",
    "bílá svatba, minimalistická svatba, svatební video pozvánka, pozvánka do mobilu, bílé růže",
    page("ivory", "BÍLÁ SVATBA", "Krása<br><i>v jednoduchosti</i>", single("v11_datum", "ivory", IT), "Minimalistická video pozvánka", CZP))
add("listio-en-pink-rsvp", day(27), T3, WVI, PB, "pink-bil-en", 4,
    "Digital Wedding Invitation with Photo – Pink Floral Video",
    "Digital wedding invitation with your photo, music and wedding date in soft pink with flowers. Edit it in Canva in minutes and send it straight to your guests' phones. 🌸 Download the template on Etsy.",
    "digital wedding invitation, pink wedding, floral wedding invitation, save the date video, canva template",
    page("pink", "SAVE THE DATE 2027", "Your photo,<br><i>your song</i>", pair("pe_photo", "p_en", "pink", "So beautiful! 😍"), "Pink floral video invitation", ENP))
add("listio-novinycb-rozhovor", day(28), T1, PLS, NB, "novinycb", 2,
    "Svatební noviny s rozhovorem nevěsty a ženicha – šablona Canva",
    "Svatební noviny s rozhovorem nevěsty a ženicha: jak jste se poznali, kdo řekl první ahoj a co vás čeká. Černobílá šablona na 8 stran, texty i fotky upravíte v Canvě. 🖤 Stáhněte si ji na Etsy.",
    "svatební noviny, svatební noviny šablona, černobílá svatba, zábava pro hosty, svatební tiskoviny",
    page("gray", "NEVĚSTA &amp; ŽENICH", "Váš příběh<br><i>černé na bílém</i>", wide(E + "u5/novinycb-fotka3.jpg"), "Svatební noviny na 8 stran", TIS))
add("listio-vinova-jedna-sablona", day(28), T2, SVP, BB, "burgundy-bil", 6,
    "Svatební pozvánka pro cizince – video česky i anglicky, Canva",
    "Berete si cizince nebo zvete přátele ze zahraničí? Svatební video pozvánka česky i anglicky ve vínové a zlaté, s harmonogramem v obou jazycích. Úprava v Canvě. 🍷 Stáhněte si šablonu na Etsy.",
    "svatební pozvánka anglicky, dvojjazyčná pozvánka, mezinárodní svatba, svatební video pozvánka, vínová svatba",
    page("burg", "ČESKY &amp; ENGLISH", "Program dne<br><i>pro všechny</i>", two("b_harm", "be_harm", "ČESKY", "ENGLISH", "burg"), "Dvojjazyčná video pozvánka", CZP))
add("listio-rosegold-ruzova", day(28), T3, RUZ, RG, "rosegold", 2,
    "Rose gold svatba – video pozvánka s fotkou a potvrzením účasti",
    "Rose gold svatba v jemných tónech: svatební video pozvánka s vaší fotkou, hudbou a potvrzením účasti. Hosté ji otevřou v mobilu, vy ji upravíte v Canvě. 🌸 Stáhněte si šablonu na Etsy.",
    "rose gold svatba, růžová svatba, svatební video pozvánka, potvrzení účasti, pozvánka do mobilu",
    page("rose", "ROSE GOLD", "Zlato, satén<br><i>a vy dva</i>", pair("v4_foto", "v4_datum", "rose", "Už se těšíme! ❤️"), "Video pozvánka do mobilu", CZP))
add("listio-planovac-hoste150", day(29), T1, PLS, PN, "planovac", 12,
    "Svatební plánovač 2027 česky – co najdete uvnitř, PDF k tisku",
    "Svatební plánovač 2027 česky: checklisty od 12 měsíců po svatební den, rozpočet, kontakty na dodavatele, seznam až 150 hostů, zasedací pořádek a harmonogram. K tisku i do tabletu. 💍 Stáhněte si ho na Etsy.",
    "svatební plánovač, svatba 2027, seznam hostů, zasedací pořádek, plánování svatby",
    page("cream", "SVATEBNÍ PLÁNOVAČ", "Co je<br><i>uvnitř?</i>", sheetlist("k7-p03.png", "cream", ["7 checklistů", "rozpočet svatby", "až 150 hostů", "kontakty na dodavatele"]), "Vše na jednom místě", PLC))
add("listio-namornicka-2027", day(29), T2, SVP, N, "namornicka", 7,
    "Modrá svatba 2027 – elegantní svatební video pozvánka",
    "Modrá svatba 2027 si zaslouží elegantní začátek: svatební video pozvánka v námořnické modré se zlatou, s fotkou, harmonogramem a potvrzením účasti. Úprava v Canvě. 💙 Stáhněte si šablonu na Etsy.",
    "modrá svatba, svatba 2027, svatební video pozvánka, elegantní svatba, svatební oznámení",
    page("navy", "MODRÁ SVATBA 2027", "Elegance<br><i>v modré</i>", three("n_title", "n_photo", "n_rsvp", "navy"), "Video pozvánka se zlatým písmem", CZP))
add("listio-en-burgundy-timeline", day(29), T3, WVI, BE, "burgundy-en", 7,
    "Wedding Invitation Template 2027 – Burgundy Video with Timeline",
    "Wedding invitation template for 2027: a burgundy and gold video with your timeline, date and RSVP, so guests have everything on their phone. Edit in Canva. 🍷 Download the template on Etsy today.",
    "wedding invitation template, wedding video invitation, wedding timeline, burgundy wedding, rsvp invitation",
    page("burg", "WEDDING 2027", "The whole day<br><i>on their phone</i>", pair("be_harm", "be_rsvp", "burg", "We'll be there! ✓✓"), "Timeline &amp; RSVP included", ENP, hsize=88))
add("listio-noviny-zabava", day(30), T1, PLS, NO, "noviny", 2,
    "Zábava pro hosty na svatbě – svatební noviny s hrami a kvízem",
    "Zábava pro hosty na svatbě, když se novomanželé fotí: svatební noviny s osmisměrkou, sudoku, bludištěm a omalovánkou. 8 stran, které upravíte v Canvě a vytisknete. 📰 Stáhněte si šablonu na Etsy.",
    "zábava pro hosty, svatební noviny, svatební hry, děti na svatbě, svatební tiskoviny",
    page("cream", "ZÁBAVA PRO HOSTY", "Nuda mezi obřadem<br><i>a hostinou?</i>", wide(E + "u5/noviny-fotka8.jpg"), "Hry pro děti i dospělé", TIS, hsize=80))
add("listio-smaragdova-rsvp", day(30), T2, MIN, G, "smaragd", 10,
    "Svatební video pozvánka s potvrzením účasti – smaragdová",
    "Svatební video pozvánka s potvrzením účasti, aby se odpovědi neztrácely. Smaragdově zelená, jednoduchá a elegantní, úprava v Canvě, odeslání přes WhatsApp. 💚 Stáhněte si šablonu na Etsy.",
    "svatební video pozvánka, potvrzení účasti, rsvp, zelená svatba, minimalistická svatba",
    page("green", "POTVRZENÍ ÚČASTI", "Odpovědi<br><i>bez obvolávání</i>", three("g_date_w", "g_rsvp", "g_info", "green"), "Smaragdová pozvánka s RSVP", CZP))
add("listio-ruzova-dva-jazyky", day(30), T3, RUZ, PB, "pink-bil", 7,
    "Růžová svatební pozvánka česky a anglicky – video šablona",
    "Růžová svatební pozvánka česky a anglicky jako video s květinami. Stejný design pro babičku i kamarády ze zahraničí, úprava v Canvě, odeslání přes WhatsApp. 🌸 Stáhněte si šablonu na Etsy.",
    "růžová svatba, dvojjazyčná pozvánka, svatební pozvánka anglicky, svatební video pozvánka, romantická svatba",
    page("pink", "ČESKY &amp; ENGLISH", "Pro babičku<br><i>i pro Johna</i>", two("p_photo", "p_en", "ČESKY", "ENGLISH", "pink"), "Růžová dvojjazyčná pozvánka", CZP))
add("listio-planovac-predsevzeti", day(31), T1, PLS, PN, "planovac", 13,
    "Plánování svatby 2027 – novoroční předsevzetí, které splníte",
    "Plánování svatby 2027 jako novoroční předsevzetí: každý měsíc jeden checklist a víte, co je hotové. Svatební plánovač PDF česky, k tisku i do tabletu. 🥂 Stáhněte si plánovač na Etsy.",
    "plánování svatby, svatba 2027, svatební plánovač, svatební checklist, novoroční předsevzetí",
    page("cream", "PŘEDSEVZETÍ 2027", "Letos se<br><i>bereme!</i>", sheets("k7-p04.png", "k7-p11.png"), "Svatební plánovač PDF česky", PLC))
add("listio-cernobila-uvod", day(31), T2, SVP, CB, "cernobila", 1,
    "Svatební video pozvánka černobílá – čistý minimalistický styl",
    "Svatební video pozvánka v černobílé: čisté písmo, jemné pozadí a vaše fotka. S hudbou, harmonogramem a potvrzením účasti, vše upravíte v Canvě. 🖤 Stáhněte si šablonu na Etsy.",
    "černobílá svatba, minimalistická svatba, svatební video pozvánka, moderní svatba, svatební oznámení",
    page("gray", "ČERNOBÍLÁ SVATBA", "Jednoduše<br><i>krásná</i>", three("v6_datum", "v6_foto", "v6_rsvp", "gray"), "Minimalistická video pozvánka", CZP))
add("listio-cernozlata-novy-rok", day(31), T3, SVP, CZ, "cernozlata", 3,
    "Svatba 2027 – černozlatá video pozvánka pro váš velký rok",
    "Svatba 2027 je tady! Dejte hostům vědět datum černozlatou video pozvánkou s hudbou a vaší fotkou. Upravíte ji v Canvě a pošlete přes WhatsApp. 🥂 Stáhněte si šablonu na Etsy.",
    "svatba 2027, svatební video pozvánka, černá a zlatá svatba, save the date, pozvánka do mobilu",
    page("black", "ŠŤASTNÝ NOVÝ ROK", "2027 bude<br><i>váš rok</i>", single("v8_foto", "black", IT), "Černozlatá video pozvánka", CZP))

UTC = {"09:30": "08:30", "13:30": "12:30", "20:30": "19:30"}
RAW = "https://raw.githubusercontent.com/MartinaP777/listio-piny/main/piny/"
CSVN = "listio_piny_21-31-12.csv"
from concurrent.futures import ThreadPoolExecutor
def render(p):
    fn, html = p[0], p[-1]
    hp = f"{OUT}/{fn}.html"; open(hp, "w", encoding="utf-8").write(html)
    png = f"{OUT}/{fn}.png"
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--user-data-dir=/tmp/chr-{fn}", "--window-size=1000,1500", f"--screenshot={png}", f"file://{hp}"], capture_output=True, timeout=90)
    Image.open(png).convert("RGB").save(f"{OUT}/{fn}.jpg", quality=90); os.remove(png)
rows = []
for (fn, d, t, board, lid, slug, n, title, desc, kw, html) in P:
    assert len(title) <= 100 and len(desc) <= 500, fn
    rows.append({"Title": title, "Media URL": RAW + fn + ".jpg", "Pinterest board": board, "Thumbnail": "", "Description": desc,
                 "Link": f"https://listio.etsy.com/listing/{lid}?utm_source=pinterest&utm_medium=social&utm_content={slug}-pin{n}",
                 "Publish date": f"{d}T{UTC[t]}:00", "Keywords": kw})
with open(f"{OUT}/{CSVN}", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import sys
if "--csv" not in sys.argv:
    with ThreadPoolExecutor(4) as ex: list(ex.map(render, P))
    ims = [Image.open(f"{OUT}/{p[0]}.jpg").resize((250, 375)) for p in P]
    s = Image.new("RGB", (11 * 250, 3 * 375), "white")   # sloupec = den, radek = cas
    for i, im in enumerate(ims): s.paste(im, ((i // 3) * 250, (i % 3) * 375))
    s.save(f"{OUT}/kolaz-21-31-12.jpg", quality=85)
print(len(P))
