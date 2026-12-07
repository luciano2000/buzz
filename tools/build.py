#!/usr/bin/env python3
"""BrasilBuzz page generator (stdlib only). Writes plain static HTML into public/.

    python3 tools/build.py          # regenerate every page

Netlify does NOT run this: commit the generated HTML.

Stories live in tools/content/{slug}.json (one file per story; see an existing one for the
fields). Missing OG images are created with ImageMagick. Also writes sitemap.xml and robots.txt.
"""
import datetime, glob, html, json, os, shutil, subprocess, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")
SITE = "https://www.brasilbuzz.com.br"
GTM = "GTM-NW9VPX49"
FB_APP = "510385741486539"
CSS = "/assets/style.v3.css"
JS = "/assets/app.v1.js"
DATE = "2026-12-03"
DATE_H = "December 3, 2026"
e = html.escape


def head(title, desc, path, og_img, og_type="website", extra="", dl=None, robots="index, follow"):
    url = SITE + path
    dl_js = ""
    if dl:
        dl_js = "  <script>window.dataLayer=window.dataLayer||[];dataLayer.push(%s);</script>\n" % json.dumps(dl, separators=(",", ":"))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
{dl_js}  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
  <!-- End Google Tag Manager -->
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://securepubads.g.doubleclick.net">
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="preload" href="/assets/fonts/anton.v1.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/inter.v1.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{CSS}">
  <meta name="theme-color" content="#EFE7D4">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="BrasilBuzz">
  <meta property="og:title" content="{e(title.split(' | ')[0])}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="fb:app_id" content="{FB_APP}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{SITE}{og_img}">
{extra}</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <header class="site-header">
    <div class="wrap">
      <a class="logo" href="/" aria-label="BrasilBuzz home"><i></i>Brasil<span>Buzz</span></a>
      <nav class="site-nav" aria-label="Main">
        <a href="/#culture">Culture</a>
        <a href="/#nature">Nature</a>
        <a href="/#travel">Travel</a>
        <a href="/#history">History</a>
      </nav>
    </div>
  </header>
"""


FOOT = f"""  <footer class="site-footer">
    <div class="wrap">
      <nav aria-label="Footer">
        <a href="/about/">About</a>
        <a href="/contact/">Contact</a>
        <a href="/privacy/">Privacy</a>
        <a href="/terms/">Terms</a>
      </nav>
      <p>© 2026 BrasilBuzz. The weird, wonderful and surprising side of Brazil.</p>
    </div>
  </footer>
</body>
</html>
"""


def ad(pos, cls=None):
    return f'<div class="ad ad-{cls or pos}"><div class="pubad" data-pos="{pos}"></div></div>'


# ------------------------------------------------------------------ stories
# ------------------------------------------------------------------ stories
SECTIONS = [("culture", "Culture"), ("nature", "Nature"), ("travel", "Travel"), ("history", "History")]
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
DEFAULT_VERDICTS = [
    {"min": 1, "title": "Perfect score!", "text": "You know your stuff. The full story below still has a few surprises."},
    {"min": 0.5, "title": "Not bad at all!", "text": "Keep reading for the full story behind every answer."},
    {"min": 0, "title": "Full of surprises, right?", "text": "Scroll down for the real story behind every answer."},
]


def load_stories():
    stories = []
    for f in sorted(glob.glob(os.path.join(CONTENT, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            st = json.load(fh)
        assert st["slug"] == os.path.basename(f)[:-5], f"slug must match file name: {f}"
        assert st["section"] in dict(SECTIONS), f"unknown section in {f}"
        for q in st["quiz"]["questions"]:
            assert 0 <= q["answer"] < len(q["options"]), f"bad answer index in {f}: {q['q']}"
        st["quiz"].setdefault("verdicts", DEFAULT_VERDICTS)
        st.setdefault("og", f"/img/og-{st['slug']}.v2.jpg")
        stories.append(st)
    # newest first; ties keep a stable order (file name)
    stories.sort(key=lambda x: x["date"], reverse=True)
    # "Up next" chain: each story points to the following one, the last loops to the first
    for i, st in enumerate(stories):
        st.setdefault("next", stories[(i + 1) % len(stories)]["slug"])
    return stories


def human_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


STORIES = load_stories()
BY_SLUG = {s["slug"]: s for s in STORIES}


def story_page(s):
    path = f"/story/{s['slug']}/"
    nxt = BY_SLUG[s["next"]]
    schema = [
        {"@context": "https://schema.org", "@type": "Article", "headline": s["h1"], "description": s["desc"],
         "image": [SITE + s["og"]], "datePublished": s["date"], "dateModified": s.get("updated", s["date"]),
         "author": {"@type": "Organization", "name": "BrasilBuzz", "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "BrasilBuzz", "url": SITE + "/"},
         "mainEntityOfPage": SITE + path},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": s["tag"], "item": SITE + "/#" + s["section"]},
            {"@type": "ListItem", "position": 3, "name": s["h1"], "item": SITE + path}]},
    ]
    extra = f'  <meta property="article:published_time" content="{s["date"]}">\n  <meta property="article:section" content="{s["tag"]}">\n'
    extra += '  <script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + '</script>\n'
    extra += f'  <script src="{JS}" defer></script>\n'
    dl = {"page_type": "story", "content_category": s["section"], "post_id": s["slug"]}
    out = [head(s["title"], s["desc"], path, s["og"], "article", extra, dl)]
    out.append('  <div class="wrap page-layout">\n    <main>\n')
    out.append('      <section class="quiz-section" aria-label="Quiz">\n')
    out.append('        <div class="quiz" id="quiz"></div>\n')
    out.append('        <script type="application/json" id="quiz-data">' + json.dumps(s["quiz"], ensure_ascii=False).replace("</", "<\\/") + '</script>\n')
    out.append('        <div class="ad ad-quiz" id="quiz-ad"></div>\n')
    out.append('      </section>\n')
    out.append("      " + ad("topo") + "\n")
    out.append('      <article class="story" id="story">\n')
    out.append(f'        <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/#{s["section"]}">{s["tag"]}</a></nav>\n')
    out.append(f'        <h1>{e(s["h1"])}</h1>\n')
    out.append(f'        <p class="dek">{e(s["dek"])}</p>\n')
    out.append(f'        <div class="byline">By BrasilBuzz Staff · <time datetime="{s["date"]}">{human_date(s["date"])}</time></div>\n')
    numbered = s.get("numbered", False)
    for i, item in enumerate(s["body"], 1):
        h2, paras = item[0], item[1]
        link = item[2] if len(item) > 2 else None
        num = f'<span class="n">{i}.</span>' if numbered else ""
        out.append(f"        <h2>{num}{e(h2)}</h2>\n")
        for p in paras:
            out.append(f"        <p>{e(p)}</p>\n")
        if link:
            out.append(f'        <p><a href="{link["link"]}"><strong>{e(link["text"])}</strong></a></p>\n')
        if i % 3 == 0 and i != len(s["body"]):
            out.append("        " + ad("inread") + "\n")
    out.append(f'        <a class="up-next" href="/story/{nxt["slug"]}/"><small>Up next</small><strong>{e(nxt["card"])} →</strong></a>\n')
    more = [x for x in STORIES if x["slug"] not in (s["slug"], nxt["slug"])]
    more.sort(key=lambda x: x["section"] != s["section"])  # same section first
    if more:
        out.append('        <h2 class="section-title">More from BrasilBuzz</h2>\n        <div class="cards">\n')
        out.extend(card(x) for x in more[:3])
        out.append('        </div>\n')
    out.append("        " + ad("rodape") + "\n")
    out.append('      </article>\n    </main>\n')
    out.append('    <aside class="page-sidebar" aria-label="Sidebar">\n      <div class="sidebar-sticky">\n        ' + ad("barra") + '\n      </div>\n    </aside>\n')
    out.append('  </div>\n')
    out.append(FOOT)
    write(path, "".join(out))


def card(s):
    return (f'        <a class="card" href="/story/{s["slug"]}/">\n'
            f'          <div class="card-art"><img src="{s["og"]}" alt="" width="1200" height="630" loading="lazy"></div>\n'
            f'          <div class="card-body"><span class="card-tag">{s["tag"]}</span><h3>{e(s["card"])}</h3><p>{e(s["desc"].split(" Take the quick quiz")[0])}</p></div>\n'
            f'        </a>\n')


def home():
    desc = "BrasilBuzz: quizzes, stories and curiosities about the weird, wonderful and surprising side of Brazil."
    out = [head("BrasilBuzz — The Weird, Wonderful and Surprising Side of Brazil", desc, "/", STORIES[0]["og"], dl={"page_type": "home"})]
    out.append('  <div class="wrap">\n    <main>\n')
    out.append('      <section class="hero">\n        <div class="hero-kicker"><i></i>Quizzes &amp; stories</div>\n        <h1>Brazil, like you’ve <em>never</em> seen it.</h1>\n'
               '        <p>Quizzes, stories and curiosities about the biggest, loudest and most surprising country in South America.</p>\n      </section>\n')
    out.append("      " + ad("topo") + "\n")
    for key, label in SECTIONS:
        items = [s for s in STORIES if s["section"] == key]
        if not items:
            continue
        out.append(f'      <h2 class="section-title" id="{key}">{label}</h2>\n      <div class="cards">\n')
        out.extend(card(s) for s in items)
        out.append('      </div>\n')
    out.append("      " + ad("rodape") + "\n")
    out.append('    </main>\n  </div>\n')
    out.append(FOOT)
    write("/", "".join(out))


def static(path, title, desc, body, robots="index, follow"):
    out = [head(f"{title} | BrasilBuzz", desc, path, STORIES[0]["og"], dl={"page_type": "static"}, robots=robots)]
    out.append(f'  <div class="wrap">\n    <main class="page">\n      <h1>{e(title)}</h1>\n{body}    </main>\n  </div>\n')
    out.append(FOOT)
    write(path, "".join(out), "404.html" if path == "/404/" else None)


def write(path, content, name=None):
    target = os.path.join(OUT, name) if name else os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(target, OUT))


CONTACT_EMAIL = "contato@brasilbuzz.com.br"  # TODO: confirm with the owner

def og_image(s):
    """Branded 1200x630 JPEG for a story (needs ImageMagick). Skipped if the file already exists."""
    target = os.path.join(OUT, s["og"].lstrip("/"))
    if os.path.exists(target):
        return
    magick = shutil.which("magick")
    if not magick:
        print("WARNING: ImageMagick not found, create", s["og"], "by hand")
        return
    os.makedirs(os.path.dirname(target), exist_ok=True)
    fonts = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    anton, typewriter = os.path.join(fonts, "Anton-Regular.ttf"), os.path.join(fonts, "SpecialElite-Regular.ttf")
    kicker = f" QUICK QUIZ · {s['tag'].upper()} "
    subprocess.run([magick, "-size", "1200x630", "xc:#EFE7D4",
                    # paper card with a hard shadow
                    "-fill", "rgba(27,27,27,0.3)", "-draw", "roundrectangle 52,52 1162,598 26,26",
                    "-fill", "#F7F1E3", "-stroke", "rgba(27,27,27,0.25)", "-draw", "roundrectangle 40,40 1150,586 26,26", "-stroke", "none",
                    # tilted typewriter chip
                    "(", "+size", "-background", "#1B1B1B", "-fill", "white", "-font", typewriter, "-pointsize", "30", f"label:{kicker}",
                    "-bordercolor", "#1B1B1B", "-border", "10x8", "-background", "none", "-rotate", "-3", ")",
                    "-geometry", "+86+76", "-composite",
                    # headline
                    "-font", anton, "-pointsize", "92", "-fill", "#1B1B1B", "-interline-spacing", "-4",
                    "-annotate", "+90+262", "\n".join(l.upper() for l in s["og_lines"]),
                    # tilted red brand block
                    "(", "+size", "-background", "#D8352A", "-fill", "white", "-font", anton, "-pointsize", "40", "label: BRASILBUZZ ",
                    "-bordercolor", "#D8352A", "-border", "6x4", "-background", "none", "-rotate", "-2", ")",
                    "-gravity", "northeast", "-geometry", "+86+70", "-composite",
                    "-quality", "84", "-strip", target], check=True)
    print("wrote", s["og"].lstrip("/"))


for s in STORIES:
    og_image(s)
    story_page(s)
home()

static("/about/", "About BrasilBuzz", "BrasilBuzz tells the weird, wonderful and surprising stories of Brazil, in English.", """      <p>BrasilBuzz is a website about the weird, wonderful and surprising side of Brazil, written in English for curious readers everywhere.</p>
      <p>Brazil is the fifth-largest country in the world, home to most of the Amazon, more than 200 million people and a history that few people outside the country ever hear about. We turn that into quick quizzes and easy-to-read stories.</p>
      <h2>How we work</h2>
      <p>Every story is researched and checked against reliable sources before it is published. When something is a legend or an estimate, we say so. If you spot a mistake, please <a href="/contact/">tell us</a> and we will fix it.</p>
      <h2>Advertising</h2>
      <p>BrasilBuzz is free to read and is supported by advertising. Ads are clearly labeled and are never disguised as content. See our <a href="/privacy/">Privacy Policy</a> for details.</p>
""")

static("/contact/", "Contact", "How to contact the BrasilBuzz team.", f"""      <p>Questions, corrections, story ideas or business inquiries: we would love to hear from you.</p>
      <p>Email: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
      <p>We usually reply within two business days.</p>
""")

static("/privacy/", "Privacy Policy", "How BrasilBuzz collects, uses and protects information.", f"""      <p><em>Last updated: {DATE_H}</em></p>
      <p>This policy explains what information is collected when you visit BrasilBuzz (www.brasilbuzz.com.br) and how it is used.</p>
      <h2>Information we collect</h2>
      <p>We do not ask you to create an account and we do not collect your name or email unless you write to us. Like most websites, we and our partners automatically collect technical information such as your IP address, browser type, device, pages visited, the website or ad that brought you here (including campaign parameters in the link), and how you interact with our pages, such as your answers to our quizzes.</p>
      <h2>Cookies and similar technologies</h2>
      <p>We use cookies and similar technologies to run the site, measure audience and show ads. You can block or delete cookies in your browser settings; some features may not work as intended without them.</p>
      <h2>Advertising</h2>
      <p>BrasilBuzz is supported by advertising served through Google Ad Manager and its partners. Third-party vendors, including Google, use cookies to serve ads based on your previous visits to this and other websites. Google's use of advertising cookies enables it and its partners to serve ads based on your visits to this and other sites on the Internet.</p>
      <p>You can opt out of personalized advertising from Google in <a href="https://adssettings.google.com" rel="nofollow">Google Ad Settings</a>, and from many other vendors at <a href="https://www.aboutads.info/choices/" rel="nofollow">aboutads.info</a> or <a href="https://www.youronlinechoices.eu/" rel="nofollow">youronlinechoices.eu</a>. Learn more about <a href="https://policies.google.com/technologies/partner-sites" rel="nofollow">how Google uses information from sites that use its services</a>.</p>
      <h2>Analytics</h2>
      <p>We use Google Tag Manager and analytics tools to understand how visitors use the site so we can improve it. These tools receive the technical information described above.</p>
      <h2>Your rights</h2>
      <p>Depending on where you live (for example in the European Economic Area, the United Kingdom, Brazil under the LGPD, or California), you may have the right to access, correct or delete your personal information, or to object to or limit certain uses. To make a request, contact us at <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
      <h2>Children</h2>
      <p>BrasilBuzz is not directed to children under 13 and we do not knowingly collect information from them.</p>
      <h2>Changes</h2>
      <p>We may update this policy from time to time. The date at the top shows when it was last changed.</p>
""")

static("/terms/", "Terms of Use", "Terms of use for the BrasilBuzz website.", f"""      <p><em>Last updated: {DATE_H}</em></p>
      <p>By using BrasilBuzz (www.brasilbuzz.com.br) you agree to these terms.</p>
      <h2>Content</h2>
      <p>Our stories and quizzes are for general information and entertainment. We work to keep them accurate, but we make no guarantees, and nothing on this site is professional, legal, financial, medical or travel advice.</p>
      <h2>Intellectual property</h2>
      <p>The text, design and graphics on BrasilBuzz belong to BrasilBuzz or its licensors. You may share links to our pages, but you may not copy or republish our content without permission.</p>
      <h2>Third-party links and ads</h2>
      <p>The site contains ads and links to other websites. We are not responsible for their content, products or privacy practices.</p>
      <h2>Changes</h2>
      <p>We may change these terms at any time by posting a new version on this page.</p>
      <h2>Contact</h2>
      <p>Questions about these terms: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
""")

static("/404/", "Page not found", "This page does not exist.", """      <p>Sorry, we couldn't find that page. It may have moved or never existed.</p>
      <p><a href="/">Go to the homepage →</a></p>
""", robots="noindex, follow")


def sitemap():
    today = datetime.date.today().isoformat()
    urls = [("/", max(st.get("updated", st["date"]) for st in STORIES), "daily", "1.0")]
    urls += [(f"/story/{st['slug']}/", st.get("updated", st["date"]), "monthly", "0.8") for st in STORIES]
    urls += [(p, DATE, "yearly", "0.3") for p in ("/about/", "/contact/", "/privacy/", "/terms/")]
    rows = "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{m}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n" for u, m, c, pr in urls)
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("wrote sitemap.xml (%d urls), robots.txt" % len(urls))


sitemap()
