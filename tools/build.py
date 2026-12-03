#!/usr/bin/env python3
"""BrasilBuzz page generator (stdlib only). Writes plain static HTML into public/.

    python3 tools/build.py          # regenerate every page

Netlify does NOT run this: commit the generated HTML. Stories live in STORIES below;
to add one, append a dict (slug, quiz, body…) and its OG image in public/img/.
"""
import html, json, os, shutil, subprocess, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public")
SITE = "https://www.brasilbuzz.com.br"
GTM = "GTM-NW9VPX49"
FB_APP = "510385741486539"
CSS = "/assets/style.v1.css"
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
  <link rel="stylesheet" href="{CSS}">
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
      <a class="logo" href="/" aria-label="BrasilBuzz home"><img src="/favicon.svg" alt="" width="30" height="30"><b>Brasil</b><span>Buzz</span></a>
      <nav class="site-nav" aria-label="Main">
        <a href="/#culture">Culture</a>
        <a href="/#nature">Nature</a>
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
STORIES = [
    {
        "slug": "brazil-quiz-facts",
        "tag": "Culture",
        "section": "culture",
        "og": "/img/og-brazil-quiz-facts.jpg",
        "og_lines": ["5 questions about Brazil", "almost everyone", "gets wrong"],
        "title": "Brazil Quiz: 5 Questions Almost Everyone Gets Wrong | BrasilBuzz",
        "h1": "12 Things About Brazil That Surprise Almost Everyone",
        "card": "Brazil Quiz: 5 Questions Almost Everyone Gets Wrong",
        "desc": "Is Brazil bigger than the continental US? Which Brazilian city was once the capital of a European empire? Take the quick quiz, then read 12 facts that surprise almost everyone.",
        "dek": "It is bigger than the continental United States, it once ruled a European empire, and it built its capital in under four years. Here is the Brazil most people never hear about.",
        "quiz": {
            "id": "brazil-facts",
            "label": "Quick Brazil quiz",
            "hint": "Tap an answer. The full story is right below.",
            "questions": [
                {"q": "Is Brazil bigger than the continental United States (the lower 48 states)?",
                 "options": ["Yes, it's bigger", "No, it's smaller", "They're exactly the same size"],
                 "answer": 0,
                 "fact": "Brazil covers about 8.5 million km² (3.3 million sq mi). The lower 48 US states cover about 8.1 million km². Only Russia, Canada, the US (with Alaska) and China are bigger."},
                {"q": "How many countries share a border with Brazil?",
                 "options": ["4", "7", "10", "13"],
                 "answer": 2,
                 "fact": "Ten: nine South American countries (every one except Chile and Ecuador) plus France, through French Guiana."},
                {"q": "Which Brazilian city was once the capital of a European empire?",
                 "options": ["Salvador", "Rio de Janeiro", "São Paulo", "Brasília"],
                 "answer": 1,
                 "fact": "Rio de Janeiro. The Portuguese royal family fled Napoleon in 1807, and from 1808 to 1821 the Portuguese Empire was run from Rio. It is the only time a European empire was ruled from the Americas."},
                {"q": "Which country has the largest Japanese community outside Japan?",
                 "options": ["United States", "Peru", "Brazil", "Canada"],
                 "answer": 2,
                 "fact": "Brazil, with around 2 million people of Japanese descent. Immigration started in 1908, when the ship Kasato Maru arrived in the port of Santos."},
                {"q": "Brazil's capital, Brasília, was built from scratch. How long did it take?",
                 "options": ["Under 4 years", "About 15 years", "About 30 years", "Over 50 years"],
                 "answer": 0,
                 "fact": "Under four years. Construction started in 1956 and the city was inaugurated on April 21, 1960, in the middle of the country's empty central plateau."},
            ],
            "verdicts": [
                {"min": 1, "title": "Perfect score! You know Brazil better than most Brazilians.", "text": "Think you know everything? Some of the 12 facts below might still surprise you."},
                {"min": 0.6, "title": "Not bad at all!", "text": "You know more than most. The 12 facts below fill in the gaps."},
                {"min": 0, "title": "Brazil is full of surprises.", "text": "Most people miss these too. Scroll down for the full story behind every answer."},
            ],
        },
        "body": [
            ("It is bigger than the continental United States",
             ["Brazil is the fifth-largest country in the world, at about 8.5 million square kilometers. That is larger than the 48 contiguous US states combined, and almost half of South America.",
              "It is so wide that it has four time zones. When it is noon in São Paulo, it is still 11 a.m. in Manaus, in the heart of the Amazon."]),
            ("They speak Portuguese, not Spanish",
             ["This is the mistake visitors make most often. Brazil is the only country in the Americas where Portuguese is the official language, a legacy of more than 300 years as a Portuguese colony.",
              "With more than 200 million people, Brazil has far more Portuguese speakers than Portugal itself, which has about 10 million."]),
            ("It borders 10 countries",
             ["Brazil shares a border with every South American country except Chile and Ecuador: Argentina, Bolivia, Colombia, Guyana, Paraguay, Peru, Suriname, Uruguay and Venezuela. The tenth neighbor is France, through French Guiana, which is part of France and of the European Union. Brazil is the country France shares its longest land border with."]),
            ("A European empire was once ruled from Rio",
             ["In 1807, with Napoleon's army marching on Lisbon, the Portuguese royal family boarded ships and sailed to Brazil. From 1808 to 1821, Rio de Janeiro was the capital of the entire Portuguese Empire.",
              "When the king went home, his son stayed, declared independence in 1822 and became Emperor Pedro I. Brazil was a monarchy, with its own emperors, until 1889."]),
            ("It has the largest Japanese community outside Japan",
             ["About 2 million Brazilians have Japanese ancestry. The first immigrants arrived in 1908 aboard the Kasato Maru to work on coffee farms.",
              "Today São Paulo's Liberdade neighborhood is full of Japanese shops, restaurants and red lantern-shaped street lamps, and sushi is as common in Brazil as pizza."]),
            ("The capital was built in under four years",
             ["Brasília did not exist before 1956. President Juscelino Kubitschek promised \"fifty years of progress in five\" and built a whole new capital in the empty center of the country.",
              "Urban planner Lúcio Costa drew the city in the shape of an airplane (some say a bird), and architect Oscar Niemeyer designed its futuristic buildings. It was inaugurated in 1960 and is now a UNESCO World Heritage Site."]),
            ("Voting is mandatory",
             ["Brazilians between 18 and 70 who can read and write are required by law to vote. Skip an election without a justification and you pay a small fine, and until you settle it you can have trouble getting a passport or a government job."]),
            ("Your morning coffee probably came from Brazil",
             ["Brazil has been the world's largest coffee producer for more than 150 years, and today it grows roughly a third of all the coffee on the planet. Most of it comes from Minas Gerais, São Paulo and Espírito Santo."]),
            ("Most of the Amazon is in Brazil",
             ["About 60% of the Amazon rainforest lies inside Brazil. The Amazon River carries more water than any other river on Earth, more than the next seven largest rivers combined."]),
            ("There is an island no one is allowed to visit",
             ["Off the coast of São Paulo sits Ilha da Queimada Grande, better known as Snake Island. It is home to the golden lancehead, one of the most venomous snakes in the Americas, and landing there is banned for almost everyone."],
             {"link": "/story/snake-island-brazil/", "text": "Read the full story of Snake Island →"}),
            ("No country has won more World Cups",
             ["Brazil has won the FIFA World Cup five times (1958, 1962, 1970, 1994 and 2002), more than any other nation. It is also the only team that has played in every World Cup ever held."]),
            ("Christmas is in summer",
             ["Most of Brazil is in the Southern Hemisphere, so December is summer. In Rio, Christmas often means 35°C (95°F) and a day at the beach, under the gaze of Christ the Redeemer, finished in 1931 and named one of the New Seven Wonders of the World in 2007."]),
        ],
        "next": "snake-island-brazil",
    },
    {
        "slug": "snake-island-brazil",
        "tag": "Nature",
        "section": "nature",
        "og": "/img/og-snake-island-brazil.jpg",
        "og_lines": ["Snake Island:", "the Brazilian island", "no one may visit"],
        "title": "Snake Island: The Brazilian Island No One Is Allowed to Visit | BrasilBuzz",
        "h1": "Snake Island: The Brazilian Island No One Is Allowed to Visit",
        "card": "Snake Island: The Brazilian Island No One Is Allowed to Visit",
        "desc": "Off the coast of São Paulo lies an island ruled by one of the most venomous snakes in the Americas. Take the quick quiz, then discover the real story of Ilha da Queimada Grande.",
        "dek": "Just off the coast of São Paulo lies a green, rocky island where one of the most venomous snakes in the Americas lives and nowhere else. Brazil's Navy keeps almost everyone away.",
        "quiz": {
            "id": "snake-island",
            "label": "Quick quiz",
            "hint": "Tap an answer. The full story is right below.",
            "questions": [
                {"q": "True or false: Brazil has an island so full of venomous snakes that visiting is banned.",
                 "options": ["True", "False"],
                 "answer": 0,
                 "fact": "True. Ilha da Queimada Grande, known as Snake Island, is closed to the public. Only authorized researchers can land there."},
                {"q": "What do the snakes on the island mostly eat?",
                 "options": ["Mice", "Fish", "Migratory birds", "Other snakes"],
                 "answer": 2,
                 "fact": "Birds. There are no mammals for them to hunt, so adult golden lanceheads ambush migratory birds that stop on the island to rest."},
                {"q": "Roughly how far is Snake Island from the coast of São Paulo state?",
                 "options": ["Half a mile", "About 20 miles", "About 200 miles", "Over 500 miles"],
                 "answer": 1,
                 "fact": "About 33 km (around 20 miles). Close enough to see from some beaches on a clear day."},
                {"q": "How did the snakes end up on the island?",
                 "options": ["Pirates left them to guard treasure", "Rising sea levels trapped them", "A shipwreck", "Scientists released them"],
                 "answer": 1,
                 "fact": "Rising seas. Thousands of years ago, at the end of the last ice age, the sea rose and cut the island off from the mainland, trapping the snakes, which then evolved into a species of their own. The pirate story is just a legend."},
            ],
            "verdicts": [
                {"min": 1, "title": "Perfect! You're a true Snake Island expert.", "text": "But there's a lot more to the story. Keep reading."},
                {"min": 0.5, "title": "Good instincts!", "text": "The full story below is even stranger than the quiz."},
                {"min": 0, "title": "This island is full of surprises.", "text": "Keep reading for the real story behind every answer."},
            ],
        },
        "body": [
            ("Where it is",
             ["Ilha da Queimada Grande is a small, rocky island of about 43 hectares (roughly 100 acres) in the Atlantic Ocean, about 33 km off the coast of São Paulo state. From a boat it looks like any other green island: forest, cliffs and a lighthouse on top.",
              "The name is said to come from attempts to burn its vegetation to clear land for farming (queimada means \"burned\" in Portuguese). It never worked out."]),
            ("The only home of the golden lancehead",
             ["The island is the only place on Earth where the golden lancehead (Bothrops insularis) lives. It is a pit viper, a close relative of the jararaca, the mainland lancehead behind most snakebites in Brazil.",
              "It is pale yellow to light brown, usually under a meter long, and it is listed as critically endangered: its whole world is one small island."]),
            ("Trapped by the sea",
             ["Thousands of years ago, when the last ice age ended, melting ice raised the sea level and cut the island off from the mainland. The snakes trapped there were on their own.",
              "With no mammals to eat, they adapted to the only regular food source: birds that stop on the island during migration."]),
            ("Venom built for birds",
             ["A bird bitten by a snake can simply fly away and die somewhere the snake will never find it. Scientists believe that is why the golden lancehead evolved an especially fast-acting venom that works quickly on birds.",
              "Researchers are studying the venom for possible medical uses. It would not be a first: captopril, one of the world's most widely used blood pressure drugs, was developed from the venom of its mainland cousin, the jararaca."]),
            ("How many snakes are there?",
             ["You may have read that there is one snake per square meter. That is an exaggeration. Research surveys estimate the population at a few thousand snakes, and some studies suggest it has been shrinking.",
              "Still, a few thousand venomous snakes on an island of about 100 acres is more than enough to keep visitors away."]),
            ("Why no one is allowed to land",
             ["Visits are restricted by Brazilian law. The Navy, which maintains the island's automated lighthouse, and the federal environmental agency (ICMBio) control access, and only researchers with special permits are allowed to land.",
              "The ban protects people from the snakes, and the snakes from people: wildlife traffickers, sometimes called biopirates, have tried to capture golden lanceheads to sell on the black market."]),
            ("The legends",
             ["Like any forbidden place, Snake Island has its legends: pirates who left the snakes to guard buried treasure, and lighthouse keepers attacked through an open window. None of them has been confirmed. The real story, of a species trapped by the sea that learned to hunt birds, is strange enough."]),
        ],
        "next": "brazil-quiz-facts",
    },
]
BY_SLUG = {s["slug"]: s for s in STORIES}


def story_page(s):
    path = f"/story/{s['slug']}/"
    nxt = BY_SLUG[s["next"]]
    schema = [
        {"@context": "https://schema.org", "@type": "Article", "headline": s["h1"], "description": s["desc"],
         "image": [SITE + s["og"]], "datePublished": DATE, "dateModified": DATE,
         "author": {"@type": "Organization", "name": "BrasilBuzz", "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "BrasilBuzz", "url": SITE + "/"},
         "mainEntityOfPage": SITE + path},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": s["tag"], "item": SITE + "/#" + s["section"]},
            {"@type": "ListItem", "position": 3, "name": s["h1"], "item": SITE + path}]},
    ]
    extra = f'  <meta property="article:published_time" content="{DATE}">\n  <meta property="article:section" content="{s["tag"]}">\n'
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
    out.append(f'        <div class="byline">By BrasilBuzz Staff · <time datetime="{DATE}">{DATE_H}</time></div>\n')
    numbered = s["slug"] == "brazil-quiz-facts"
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
    out.append('      <section class="hero">\n        <h1>Brazil, like you’ve never seen it.</h1>\n'
               '        <p>Quizzes, stories and curiosities about the biggest, loudest and most surprising country in South America.</p>\n      </section>\n')
    out.append("      " + ad("topo") + "\n")
    sections = [("culture", "Culture"), ("nature", "Nature"), ("travel", "Travel")]
    for key, label in sections:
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
    subprocess.run([magick, "-size", "1200x630", "xc:#9d0d28",
                    "-fill", "#ffd700", "-draw", "rectangle 0,560 1200,630",
                    "-font", "DejaVu-Sans-Bold", "-pointsize", "30", "-fill", "#ffd700", "-annotate", "+70+100", f"QUICK QUIZ · {s['tag'].upper()}",
                    "-font", "DejaVu-Sans-Bold", "-pointsize", "76", "-fill", "white", "-interline-spacing", "6", "-annotate", "+70+220", "\n".join(s["og_lines"]),
                    "-font", "DejaVu-Sans-Bold", "-pointsize", "34", "-fill", "#9d0d28", "-annotate", "+70+608", "BRASILBUZZ",
                    "-quality", "82", "-strip", target], check=True)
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
