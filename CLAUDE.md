# CLAUDE.md

Guidance for Claude Code in this repository.

## Project

**BrasilBuzz** (`www.brasilbuzz.com.br`): an English-language site of quizzes and stories about the weird, wonderful and surprising side of Brazil, built for **traffic arbitrage**: paid clicks from Facebook/Instagram go to a story page, and revenue comes from programmatic display ads (Google Ad Manager + Ad Exchange). Relaunched from scratch in Dec 2026; the old Portuguese health articles are gone (`/saude/*` redirects to `/`).

The money equation drives every decision: **revenue per session = pages/screens × ads per screen × viewability × eCPM**. Priorities are retention (quiz first), viewable ad slots, no CLS, and **per-campaign attribution** (UTM → GAM key-values).

## Layout

```
public/                  ← Netlify publish dir (only this is deployed)
├── index.html           ← home (cards by section)
├── story/{slug}/index.html
├── about/ contact/ privacy/ terms/   404.html
├── assets/style.v3.css  ← all styles ("paper collage" look, same as FluxoViral VITRINE)
├── assets/fonts/        ← self-hosted Anton, Inter, Special Elite (woff2, latin)
├── assets/app.v1.js     ← quiz engine (defer)
├── img/og-{slug}.v2.jpg ← 1200x630 OG images for social sharing (home cards are text-only)
├── ads.txt  favicon.svg
tools/build.py           ← page generator (stdlib only), NOT run by Netlify
tools/fonts/             ← TTFs used by ImageMagick for the OG images
netlify.toml
```

## Editing content: always through tools/build.py

Every page in `public/` is generated. **Do not hand-edit generated HTML**: change `tools/build.py` and run:

```bash
python3 tools/build.py      # rewrites public/**, creates missing OG images (ImageMagick)
```

Then commit the script and the generated files together. To add a story, append a dict to `STORIES` (slug, tag/section, og_lines, title, h1, card, desc, dek, quiz, body, next). Facts must be verifiable; label legends and estimates as such.

Preview: `cd public && python3 -m http.server 8080`. Ads will not load on localhost: the ad lib only runs on whitelisted domains.

## Story page anatomy

1. **Quiz** (`#quiz`, data in `<script type="application/json" id="quiz-data">`), rendered by `app.v1.js` **in the page flow, at the top**. It is deliberately not a modal overlay, because Google ad policies are strict about ads inside or under pop-ups and overlays.
2. **Quiz ad** `#quiz-ad`: the JS inserts `<div class="pubad" data-pos="quiz">` and **replaces it on "Next" only if the current ad was on screen ≥ 5 s** (`MIN_AD_MS`). A new div becomes a new GPT slot through the lib's MutationObserver. Unknown positions such as `quiz` use the lib's default size (300×250).
3. `topo` ad, then the article (`#story`), with an `inread` ad every 3 sections, an "Up next" card, and the `rodape` ad.
4. Desktop ≥1080px: sticky sidebar with a `barra` ad (300×600). Invariant: `.page-layout` must NOT get `align-items: start`, because the sticky sidebar needs the stretched column.

Every `.ad` container reserves its min-height (CLS). Valid `data-pos` values come from jsadtec: `topo`, `meio`, `lateral`, `barra`, `rodape`, `inread`, `inread-full`, `container`, `big`, plus `quiz` (default size).

## Ads stack

- **GTM `GTM-NW9VPX49`** (in every page) loads the **jsadtec** lib (`~/Projetos/jsadtec`, repo `ADTECBR/jsadtec`, served from `t.ad.tec.br`) and calls `GoogleAdManager.init(...)`. Ad config (network code, refresh, `bottomAnchor`, `interstitial`) lives in the GTM container, not in this repo.
- jsadtec ≥ 4.7.0: UTMs persist in `sessionStorage` for the whole visit, the `INTERSTITIAL` format is available, and each slot gets a `refresh=0,1,…,5+` key-value.
- Pages push `page_type`, `content_category` and `post_id` to the dataLayer before GTM. The quiz pushes `quiz_start`, `quiz_answer`, `quiz_complete` and `quiz_continue`.
- Meta ads should use dynamic UTMs: `utm_campaign={{campaign.id}}&utm_term={{adset.id}}&utm_content={{ad.id}}`.

## Cache

`/assets/*` is immutable for 1 year: **to change CSS/JS, bump the file name** (`style.v4.css`) in `tools/build.py` and rebuild. HTML has no cache rule (Netlify's default revalidates and is purged on each deploy).

## AG Kit (.agent/)

Gitignored AI tooling, not part of the site.
