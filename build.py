"""Sharon Antony portfolio site (design C, "Gallery wall").

Run:  python3 build.py
Writes the whole static site into ./site (deploy that folder to Vercel).

To change the site, edit the lists below and re-run:
  - WEDDINGS / EVENTS / PORTRAITS: Instagram photo numbers from ../ig-library (ig-NNN.jpg)
  - TUTORIALS: add one line each Friday once that episode is shared to followers
  - WEB3FORMS_KEY: the access key for the enquiry form (free, from web3forms.com)
"""
import html, json, pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
IG = ROOT / "ig-library"
OUT = HERE / "site"

INSTAGRAM = "https://www.instagram.com/canon_ishtam/"
WEB3FORMS_KEY = ""  # paste the key here; until then the form points people to Instagram DM
SITE_URL = ""       # e.g. https://sharonantony.vercel.app, used for link previews

WEDDINGS = [97, 76, 1, 100, 73, 188, 75, 164, 102, 98, 187, 163, 103, 70, 189, 105]
EVENTS = [4, 63, 55, 10, 272, 58, 11, 64, 7, 274, 60, 67, 273, 68]
PORTRAITS = [214, 121, 118, 283, 126, 145, 165, 201, 124, 211, 149, 175, 270, 153, 213, 288,
             120, 156, 166, 202, 148, 215, 123, 252, 151, 271, 178, 269]
HOME_STRIP = [76, 121, 188, 10, 100, 213, 63, 145, 164, 214]
ABOUT_PHOTO = 112

# (episode, title, one line, Instagram reel link, photo path relative to the project folder)
TUTORIALS = [
    ("01", "Exposure Triangle", "Aperture, shutter, ISO. One simple balance.",
     "https://www.instagram.com/reel/DfkJRChp-SN/", "reel01-exposure-triangle/photos/01-hook-sunset-vagamon-a.jpg"),
    ("02", "Long Exposure", "Silky water and light trails, straight out of camera.",
     "https://www.instagram.com/reel/Df3xO37DyhU/", "reel01-exposure-triangle/photos/10-slow-kovalam-lighthouse-a.jpg"),
    ("03", "Background Blur", "This blur isn't editing.",
     "https://www.instagram.com/reel/DgKtKPXgKy_/", "reel03-background-blur/photos/03-wide-portrait-abhirami-a.jpg"),
]

GALLERIES = {
    "weddings": ("Weddings", "Save the dates, ceremonies and receptions.", WEDDINGS, "Wedding"),
    "events": ("Events", "Baptisms, cradle ceremonies, maternity shoots and birthdays.", EVENTS, "Event"),
    "portraits": ("Portraits", "Solo, couple, maternity and dance portraits.", PORTRAITS, "Portrait"),
}

PACKAGES = {
    "Weddings": [
        ("Save the Date", False, ["Couple shoot, up to 2 hours", "1–2 locations", "20 edited photos",
                                  "5 retouched portraits", "Ready to share on WhatsApp", "Delivery in 7 days"]),
        ("Essential", True, ["Ceremony, up to 5 hours", "1 photographer", "200+ edited photos",
                             "10 sneak peeks in 48 hours", "Private online gallery", "Delivery in 3 weeks"]),
        ("Classic", False, ["Full day, up to 10 hours", "Getting ready to reception", "1 photographer",
                            "400+ edited photos", "20 sneak peeks in 48 hours", "Private online gallery",
                            "Delivery in 4 weeks"]),
    ],
    "Events": [
        ("Moments", False, ["Up to 3 hours", "1 photographer", "100+ edited photos", "Online gallery",
                            "Delivery in 7 days"]),
        ("Celebration", True, ["Up to 6 hours", "1 photographer", "250+ edited photos", "15 highlights in 48 hours",
                               "Candids, family groups and décor", "Online gallery", "Delivery in 10 days"]),
    ],
    "Portraits": [
        ("Mini", False, ["30 minutes", "1 location, 1 outfit", "10 edited photos", "Delivery in 5 days"]),
        ("Classic", True, ["1.5 hours", "Up to 2 locations", "2 outfits", "25 edited photos",
                           "3 fully retouched photos", "Posing and outfit guidance", "Delivery in 7 days"]),
        ("Editorial", False, ["3 hours", "Up to 3 locations", "3 outfits", "50 edited photos",
                              "8 fully retouched photos", "Mood board and shoot plan", "15-second Instagram reel",
                              "Delivery in 10 days"]),
    ],
}
PACKAGE_NOTES = {"Weddings": "Video is quoted separately.", "Events": "Birthdays, baptisms, engagements and more.",
                 "Portraits": "Couples, family, maternity and personal branding."}
ADDONS = ["Extra hour", "Express delivery in half the time", "Extra retouched photos", "Instagram reel, 30–60 seconds",
          "Printed album", "Travel beyond 30 km", "Outstation shoots"]
TERMS = [
    "A 40% advance confirms your date. It isn't refundable, but it can be moved to a new date once.",
    "The balance is due on the shoot day, before the full gallery is delivered.",
    "Reschedule free with at least 7 days' notice, once per booking.",
    "RAW files are not included.",
    "Album design includes 2 rounds of changes.",
    "Photos may be shared on Instagram and this website unless you ask me not to in writing.",
]

NAV = [("weddings.html", "Weddings"), ("events.html", "Events"), ("portraits.html", "Portraits"),
       ("packages.html", "Packages"), ("tutorials.html", "Tutorials"), ("about.html", "About")]

e = html.escape


# ---------- images ----------
def size_of(p):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)], capture_output=True, text=True).stdout
    vals = [int(l.split()[-1]) for l in out.splitlines() if "pixel" in l]
    return vals[0], vals[1]


SIZES = {}


def make_img(src, name):
    """Two sizes per photo: full (1440 px long edge) for the viewer, thumb (720 px) for grids."""
    full, thumb = OUT / "img" / f"{name}.jpg", OUT / "img" / "t" / f"{name}.jpg"
    for dst, px, q in ((full, 1440, 74), (thumb, 720, 70)):
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            subprocess.run(["sips", "-Z", str(px), "-s", "formatOptions", str(q), str(src), "--out", str(dst)],
                           capture_output=True, check=True)
    SIZES[name] = size_of(thumb)
    return name


def ig(n):
    return make_img(IG / f"ig-{n:03d}.jpg", f"{n:03d}")


def img_tag(name, alt="", cls="", full=False, eager=False):
    w, h = SIZES[name]
    src = f"img/{name}.jpg" if full else f"img/t/{name}.jpg"
    load = "" if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{src}" width="{w}" height="{h}" alt="{e(alt)}"{c}{load} decoding="async">'


# ---------- page shell ----------
def page(fname, title, desc, body, active=""):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV)
    og = f'<meta property="og:image" content="{SITE_URL}/img/097.jpg">' if SITE_URL else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
{og}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
</head>
<body>
<header class="top">
  <a href="index.html" class="logo"><img src="logo.png" width="672" height="274" alt="Sharon Antony, canon_ishtam"></a>
  <button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav id="nav">{links}<a href="enquire.html" class="nav-cta{" on" if active == "enquire.html" else ""}">Enquire</a></nav>
</header>
<main>
{body}
</main>
<footer class="foot">
  <img src="logo.png" width="672" height="274" alt="Sharon Antony, canon_ishtam">
  <div class="foot-links"><a href="{INSTAGRAM}" rel="noopener">Instagram</a><a href="enquire.html">Enquire</a><span>Trivandrum, Kerala</span></div>
</footer>
<script src="site.js" defer></script>
</body>
</html>
"""
    (OUT / fname).write_text(doc)


def cta(text="Planning something? Tell me your date.", btn="Check your date", href="enquire.html"):
    return f'<section class="cta"><p>{text}</p><a class="btn" href="{href}">{btn}</a></section>'


# ---------- pages ----------
def home():
    strip = "".join(img_tag(ig(n)) for n in HOME_STRIP)
    peeks = {"weddings": 73, "events": 11, "portraits": 165}
    rows = "".join(
        f'<a class="row" href="{k}.html"><b>{t}</b><span>{d}</span>{img_tag(ig(peeks[k]), cls="peek")}</a>'
        for k, (t, d, *_ ) in GALLERIES.items())
    rows += f'<a class="row" href="tutorials.html"><b>Tutorials</b><span>Free camera lessons, a new one every Friday.</span>{img_tag(ig(ABOUT_PHOTO), cls="peek")}</a>'
    body = f"""
<h1 class="name">Sharon Antony</h1>
<div class="sub">
  <p>Wedding, event and portrait photographer in Trivandrum, Kerala.</p>
  <a class="btn" href="enquire.html">Check your date</a>
</div>
<div class="strip" tabindex="0" aria-label="Recent photos, scroll sideways">{strip}</div>
<section class="index" aria-label="Galleries">{rows}</section>
<section class="about-short">
  {img_tag(ig(ABOUT_PHOTO), "Sharon holding a camera in a dry field", "ph")}
  <div>
    <h2>Hi, I'm Sharon</h2>
    <p>I'm a photographer based in Trivandrum. I shoot weddings, family celebrations and portraits across Kerala, and every Friday I share a free camera tutorial on Instagram.</p>
    <p>Tell me your date and what you have in mind, and I'll send you the packages that fit.</p>
    <p><a class="text-link" href="about.html">More about me</a></p>
  </div>
</section>"""
    page("index.html", "Sharon Antony · Wedding, event and portrait photographer in Trivandrum",
         "Wedding, event and portrait photography in Trivandrum and across Kerala by Sharon Antony (@canon_ishtam).", body)


def gallery(key):
    title, desc, nums, kind = GALLERIES[key]
    tiles = "".join(
        f'<a class="tile" href="img/{ig(n)}.jpg" data-w="{SIZES[f"{n:03d}"][0]}" data-h="{SIZES[f"{n:03d}"][1]}">{img_tag(f"{n:03d}", f"{title} photo by Sharon Antony", eager=i < 3)}</a>'
        for i, n in enumerate(nums))
    others = " ".join(f'<a href="{k}.html">{t}</a>' for k, (t, *_ ) in GALLERIES.items() if k != key)
    body = f"""
<h1 class="name page-name">{title}</h1>
<div class="sub"><p>{desc}</p><a class="btn" href="packages.html#{title.lower()}">See {title.lower()} packages</a></div>
<section class="grid" aria-label="{title} photos">{tiles}</section>
<p class="more">More work: {others}</p>
{cta(f"Like what you see? Tell me about your {kind.lower()}.", "Enquire", f"enquire.html?type={kind}")}"""
    page(f"{key}.html", f"{title} · Sharon Antony Photography", f"{title} photography in Trivandrum by Sharon Antony. {desc}", body, f"{key}.html")


def packages():
    kinds = {"Weddings": "Wedding", "Events": "Event", "Portraits": "Portrait"}
    secs = ""
    for group, items in PACKAGES.items():
        cards = "".join(
            f'<article class="pkg{" pop" if pop else ""}"><h3>{e(n)}</h3>{"<span class=tag>Most popular</span>" if pop else ""}'
            f'<ul>{"".join(f"<li>{e(x)}</li>" for x in li)}</ul></article>' for n, pop, li in items)
        secs += f"""<section class="pkg-group" id="{group.lower()}">
  <div class="pkg-head"><h2>{group}</h2><p>{PACKAGE_NOTES[group]}</p></div>
  <div class="pkgs">{cards}</div>
  <a class="btn ghost" href="enquire.html?type={kinds[group]}">Ask for {group.lower()} pricing</a>
</section>"""
    body = f"""
<h1 class="name page-name">Packages</h1>
<div class="sub"><p>Every booking is a little different, so pricing is shared on request. Send me your date and I'll reply with the full price list.</p><a class="btn" href="enquire.html">Ask for pricing</a></div>
{secs}
<section class="fine">
  <div><h2>Add-ons</h2><ul>{"".join(f"<li>{e(a)}</li>" for a in ADDONS)}</ul></div>
  <div><h2>Booking terms</h2><ul>{"".join(f"<li>{e(t)}</li>" for t in TERMS)}</ul></div>
</section>"""
    page("packages.html", "Packages · Sharon Antony Photography",
         "Wedding, event and portrait photography packages in Trivandrum. Ask Sharon Antony for pricing.", body, "packages.html")


def tutorials():
    cards = ""
    for ep, t, line, url, photo in TUTORIALS:
        name = make_img(ROOT / photo, f"ep{ep}")
        cards += (f'<a class="ep" href="{url}" rel="noopener">{img_tag(name, f"EP {ep} {t}")}'
                  f'<span class="ep-no">Episode {int(ep)}</span><b>{e(t)}</b><span>{e(line)}</span></a>')
    body = f"""
<h1 class="name page-name">Tutorials</h1>
<div class="sub"><p>Free camera lessons in Malayalam with English settings on screen. A new episode every Friday on Instagram.</p><a class="btn" href="{INSTAGRAM}" rel="noopener">Follow on Instagram</a></div>
<section class="eps">{cards}</section>
<p class="more">Each episode opens the reel on Instagram. New ones are also saved in the Learn highlight on my profile.</p>"""
    page("tutorials.html", "Tutorials · Sharon Antony Photography",
         "Free camera tutorials by Sharon Antony (@canon_ishtam): exposure, long exposure, background blur and more.", body, "tutorials.html")


def about():
    picks = [ig(n) for n in (97, 214, 10)]
    body = f"""
<h1 class="name page-name">About</h1>
<section class="about-long">
  {img_tag(ig(ABOUT_PHOTO), "Sharon holding a camera in a dry field", "ph", full=True, eager=True)}
  <div class="copy">
    <p class="lead">I'm Sharon Antony, a photographer from Trivandrum. You'll find me as @canon_ishtam on Instagram.</p>
    <p>I photograph weddings, family celebrations and portraits around Trivandrum and across Kerala. I like relaxed shoots: a little direction, plenty of real moments, and natural light wherever I can get it.</p>
    <p>When I'm not at a shoot, I'm usually out with a long lens photographing birds and wildlife, or making the weekly camera tutorials I post every Friday.</p>
    <p>If you're planning a wedding, an event or a portrait session, tell me the date and a little about it. I'll reply with the packages that fit.</p>
    <p class="links"><a class="btn" href="enquire.html">Enquire</a> <a class="text-link" href="{INSTAGRAM}" rel="noopener">Instagram</a></p>
  </div>
</section>
<section class="trio">{"".join(img_tag(p) for p in picks)}</section>"""
    page("about.html", "About · Sharon Antony Photography",
         "Sharon Antony is a wedding, event and portrait photographer in Trivandrum, Kerala.", body, "about.html")


def enquire():
    body = f"""
<h1 class="name page-name">Enquire</h1>
<div class="sub"><p>Tell me about your day. I usually reply within a day with packages and pricing.</p></div>
<section class="enquire">
  <form id="enquiry" class="form" data-key="{e(WEB3FORMS_KEY)}" data-ig="{INSTAGRAM}" novalidate>
    <input type="hidden" name="subject" value="New enquiry from your website">
    <input type="hidden" name="from_name" value="Sharon Antony website">
    <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <label>Your name<input name="name" required autocomplete="name"></label>
    <div class="two">
      <label>Phone or WhatsApp<input name="phone" type="tel" required autocomplete="tel" inputmode="tel"></label>
      <label>Email <small>(optional)</small><input name="email" type="email" autocomplete="email"></label>
    </div>
    <div class="two">
      <label>What is it for?
        <select name="type" required>
          <option value="">Choose one</option>
          <option>Wedding</option><option>Save the date</option><option>Event</option>
          <option>Portrait</option><option>Maternity</option><option>Something else</option>
        </select></label>
      <label>Date <small>(if you know it)</small><input name="date" type="date"></label>
    </div>
    <label>Location<input name="location" placeholder="e.g. Trivandrum, Kollam, Kochi"></label>
    <label>Anything else I should know?<textarea name="message" rows="5"></textarea></label>
    <button class="btn" type="submit">Send enquiry</button>
    <p class="status" role="status" aria-live="polite"></p>
  </form>
  <aside class="side">
    <h2>Prefer Instagram?</h2>
    <p>Send me a message on Instagram at <a href="{INSTAGRAM}" rel="noopener">@canon_ishtam</a>.</p>
    {img_tag(ig(164), "Couple in traditional Kerala wedding clothes")}
  </aside>
</section>"""
    page("enquire.html", "Enquire · Sharon Antony Photography",
         "Check your date with Sharon Antony, wedding, event and portrait photographer in Trivandrum.", body, "enquire.html")


def main():
    (OUT / "img" / "t").mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "reel01-exposure-triangle/brand/logo.png", OUT / "logo.png")
    shutil.copy(HERE / "src/site.css", OUT / "site.css")
    shutil.copy(HERE / "src/site.js", OUT / "site.js")
    (OUT / "vercel.json").write_text(json.dumps({"cleanUrls": True}, indent=2))
    home()
    for k in GALLERIES:
        gallery(k)
    packages(); tutorials(); about(); enquire()
    used = set(SIZES)
    for f in (OUT / "img").glob("*.jpg"):
        if f.stem not in used:
            f.unlink(); (OUT / "img/t" / f.name).unlink(missing_ok=True)
    print("built", len(list(OUT.glob("*.html"))), "pages,", len(used), "photos ->", OUT)


if __name__ == "__main__":
    main()
