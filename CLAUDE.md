# uk_speaks.ai — personal site + hidden guide pages

Static site for Unnikrishnan Nambiar (@uk_speaks.ai on Instagram): practical AI for everyday, non-tech people.
Two things to build:
1. **Home page** — the main public page.
2. **Guide page template** — pages sent by Instagram DM (ManyChat). Since 23 December 2026 the owner also lists all of them on `guides/`, linked from the home page.

The mockups in `design/` show the first, black & white version. They are history: follow the design system below, not them.

## Hard constraints
- Plain static HTML/CSS. No frameworks, no npm. ukspeaks.in is served by a **Cloudflare** Worker straight from this repo (`wrangler.jsonc`). It does not run `build.sh`: after changing a guide, run it and commit `guides/index.html`. `.assetsignore` lists the public files; add any new public folder there and in `build.sh`.
- **Mobile-first**: ~95% of traffic is phones, mostly inside Instagram's in-app browser. Design at 390px wide, then let it breathe up to a ~480px centered column. Exception: from 900px the **home page** becomes two columns of panels so wide screens don't look empty; guides stay single-column everywhere (680px wide from 720px screens).
- Fast on 4G: total home page weight under ~150KB. Little JS: `theme.js` (Jump world button, folding panels), the boat game on tap, `stats.js` + `count.js` (anonymous visit and tap counts, home page only, no cookies), the official Buy Me a Coffee button script (yellow button, approved by the owner), and the owner's Ferry embed script (`api.ferry.ryxai.in/static/embed.js`) on every page. Guides get one tiny script for copy buttons.
- **Relative links only** for internal links and assets. The site must work at `username.github.io/repo/` today and on a custom domain later.
- `guides/` is the only public page that links to the DM guides (`g/`); the home page links to `guides/` and `which-ai/`. The guides and `guides/` stay `noindex`.

## Design system: comic worlds, with a pixel houseboat (since 23 December 2026)
The owner chose a bold comic-book look: a page printed slightly out of line, in one of three "worlds". **Never name or show any film, its characters, logos or webs, in pages, code comments or commits.** CSS loads in this order: `site.css` (base), `retro.css` (layout and components), `comic.css` (the look). Change the look in `comic.css`.
- Three worlds on `<html data-color="sunset|bright|night">` = Neon (default), Pop, Monsoon, picked with the **Jump world** button (`theme.js`, remembered per device). Always use the variables (`--bg --page --ink --c1 --c2 --c3 --p1 --p2 --soft`), never fixed colours, and check all three.
- Every card is a slanted panel drawn behind the text (`::before`/`::after`, so text is never clipped) with pink and blue ink peeking out. A `.label` that is the first child of a `.card` becomes a tilted caption box, and guide panels get a working "–" fold button. No fake buttons that do nothing.
- Type: **Knewave** for the wordmark, titles, caption boxes and home buttons. **Inter Tight** (500, 800) for everything people read, except the descriptions on the home page: bio, panel text and "More about me" (**Special Elite**, a typewriter font the owner asked for). Body text at least 16px. Never let a caption box split a word.
- A city hangs upside down from the top and stands at the bottom (`assets/img/city.svg`, `city-lights.svg`). The `<div class="lights">` right after `<body>` is part of it.
- The "_" in uk_speaks.ai is a blinking cursor.
- The pixel houseboat (kettuvallam) scene closes every page; the boat sails right to left. Art is in `assets/img/retro/`, drawn at 1 pixel = 3 screen pixels. The boat game (`game.js`) is on the home page only and loads when someone taps Play.
- Motion: the wordmark snaps into line once, and Jump world slices the page. Both are off for people who ask for less motion.
- Words must be easy for a 10-year-old. Touch targets ≥ 44px. Works from 320px wide to PC.
- Long prompts show the first lines with "Show all"; Copy always copies the full text.

## Home page (`index.html`), top to bottom
1. `uk_speaks.ai`, `by Unnikrishnan Nambiar`, Jump world button.
2. Window "Hello": `Practical AI for daily life` big across the top, then the photo (`assets/img/portrait.webp`) with the bio flowing around it.
3. Window "Most watched reels": top 3 reels in an Instagram-style grid (cover, views), Follow button. Use only the real reel covers from Instagram, never drawn ones. View counts come from the owner; never guess them.
4. Window "I built this": links to Septagon (`https://septagon-tools.pages.dev/`), the owner's free file tools site. Say "over 200 tools", not an exact count, because it keeps growing.
5. Window "Start here": links to `which-ai/`.
6. Window "Reel series": links to `claude-master/`.
7. Window "Find a guide": links to `guides/`, the page with every guide.
8. Instagram and LinkedIn buttons.
9. "More about me" (folded): Who am I, Why, How.
10. Buy Me a Coffee, personal Instagram link, copyright, houseboat and boat game.

When you add, rename or remove something on the home page, update the list in `assets/js/stats.js` and `NAMES` in `tools/home-stats.py` to match.

## Guide template (`g/_template/index.html`)
Each guide lives at `g/<slug>/index.html` (e.g. `g/reply-prompt/`). Copy the template folder to make a new one. Structure:
1. Top bar: `uk_speaks.ai` (bold) left, Jump world button right.
2. Intro card: keyword chip (e.g. `Prompt`, `Money`), H1 title, one-line summary.
3. Numbered step cards: giant `01`, `02`… numeral (52px, 800), step title (20px, 800), short description.
4. Prompt cards (between steps where needed): solid black, label `PROMPT 1`, white pill **Copy** button, prompt text in monospace. Copy button behavior:
   - `navigator.clipboard.writeText()`; on success the label changes to `Copied ✓` for ~2s.
   - Fallback if the clipboard API fails (some in-app browsers): select the prompt text so the user can long-press copy.
   - Use `data-copy-target` attributes so one small script (`assets/js/copy.js`, deferred) handles every card.
5. Example card: `EXAMPLE` label, a grey "BEFORE" box and an outlined "AFTER" box with a 4px hard shadow.
6. Black closer card: `Liked this? Next one drops this week.`, Instagram and LinkedIn buttons, small link `Visit the uk_speaks.ai website →` linking to the home page (`../../`).
- Every guide page: `<meta name="robots" content="noindex, nofollow">`.
- Do **not** list guides in `robots.txt` (it's public and would reveal paths) and don't create a sitemap that includes them.
- Build one real sample guide from the mockup content at `g/reply-prompt/` so the template is proven.
- Design the first screen for Instagram's in-app browser: title and first step should be visible without scrolling much; no hover-dependent UI.

## Head tags (both page types)
- `<meta name="viewport" content="width=device-width, initial-scale=1">`, `<meta name="theme-color" content="#2b1273">` (`theme.js` updates it), a real `<title>` and `<meta name="description">`.
- Open Graph + Twitter: `og:title`, `og:description`, `og:image`, `og:url`, `og:type`, `twitter:card=summary_large_image`.
- **`og:image` and `og:url` must be absolute URLs** — link previews break with relative ones. This is the one exception to "relative links only". Keep the base URL in one obvious, consistent string (`https://BASE_URL/`) so switching to a custom domain is a single find-and-replace, and document that in the README.
- OG images (1200×630, PNG/JPG, under ~300KB), in `assets/og/`:
  - `og-home.png`: comic style, `uk_speaks.ai`, tagline, photo.
  - `og-guide-default.png`: generic guide fallback.
  - Per-guide images optional (`og-<slug>.png`): keyword chip + guide title + handle.
  - Create simple placeholder versions now (e.g. generate with a small script or SVG→PNG) and note in the README that they can be replaced with Canva/Figma exports.

## Favicon
"UK" monogram, white bold letters on a black rounded square. Ship `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` (180×180), linked with relative paths.

## Files to create
```
index.html
g/_template/index.html
g/reply-prompt/index.html
assets/css/site.css        (shared by home + guides)
assets/js/copy.js          (guides only)
assets/fonts/              (subset woff2)
assets/img/photo.webp + photo.jpg   (placeholder until the real photo is added)
assets/og/og-home.png, og-guide-default.png
favicon.svg, favicon-32.png, apple-touch-icon.png
404.html                   (same style, link back to home)
.nojekyll
README.md                  (how to add a guide, swap BASE_URL, deploy on GitHub Pages)
```

## Done means
- Every page works at 320px, 390px and PC width, in all three colour schemes.
- Lighthouse mobile: Performance ≥ 95, Accessibility ≥ 95.
- Copy button works and falls back gracefully.
- No internal absolute URLs except OG tags; no public page except `guides/` links to `/g/`.
