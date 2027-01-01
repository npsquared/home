# npsquared.online

Portfolio landing page for npsquared. Static files, no build step:

- `index.html`: the whole page (styles and scripts inline)
- `assets/heart-link.webp`: Heart Link screenshot for its project card (cropped from heart-link-esp32's preview.png)
- `assets/heart-link-{wait,sent,arrive,retry,muted}.webp`: the five screens from heart-link-esp32's `heart_link_amoled/preview.png`, one each, for the Heart Link section's screen picker
- `assets/heart-link-faces.webp`: all 18 heartfaces, from the frames that heart-link-esp32's `tools/preview/faces.sh` renders (the hearts only, no labels)
- `assets/talisman-{locked,ready,code,new-browser,type,hold}.webp`: the stick's six screens, rendered full width by talisman's `firmware/tools/preview/preview.sh` with `SAFE_X0=0` (no cracked-panel cut-off), at 2x, for the Talisman section's screen picker
- `assets/talisman-app.webp`: the web app's login list, from the screenshot that talisman's `tests/web/e2e.mjs` takes (test data)
- `assets/thinking-fox-*.webp`: Thinking Fox screenshots for its project card and its own section (`#thinking-fox`), taken from the live game on a 960x535 tablet screen
- `CNAME`: custom domain for GitHub Pages
- `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest`: the tab and home-screen icons (NP with a red superscript 2 on the olive LCD). They're drawn by `tools/make-icons.py`; to change them, edit the art in that script and run `python3 tools/make-icons.py home .` (needs Pillow).

Open `index.html` in a browser to preview.

## Editing projects

Featured projects are the `<article class="card">` blocks in `index.html`.
Heart Link has its own pink section, `<section class="hl" id="heart-link">`, between the projects and Thinking Fox: an article on how it works, gifting, heartfaces and privacy, with a specs card and a "Build your own" panel. Its facts come from heart-link-esp32's README and `docs/ARCHITECTURE.md`; keep them in step when the device changes. The project card's "Learn more" links to it, and the card has the same pink (`.card.pink`).
Talisman has its own yellow-orange section, `<section class="tm" id="talisman">`, after Heart Link, in the web app's gold (#e8b04b): how a login gets typed, an article on the vault, auto-type, 2FA codes and privacy, a specs card and a dark "Try the web app" panel. Its facts come from the (private) talisman repo's README and `docs/PROTOCOL.md`, so don't link to that repo; the public links are talisman.npsquared.online and talisman-web. The Talisman card's "Learn more" links to it, and the card has the same hue (`.card.gold`).
Thinking Fox also has its own section, `<section class="tfox" id="thinking-fox">`, between the projects and the games; keep its room list and parents' notes in step with the game.
The game cards and the homelab list are the `games` and `stack` arrays in the script at the bottom.

## Hosting on GitHub Pages (with DNS at Cloudflare)

1. Push these files to the root of a public repo's `main` branch.
2. Repo **Settings > Pages**: Source "Deploy from a branch", `main`, `/ (root)`. Custom domain: `npsquared.online`.
3. In Cloudflare **DNS > Records** for npsquared.online, add, with the proxy **off** (grey cloud, "DNS only"):
   - `A  @  185.199.108.153`
   - `A  @  185.199.109.153`
   - `A  @  185.199.110.153`
   - `A  @  185.199.111.153`
   - `CNAME  www  npsquared.github.io`
4. Once GitHub's DNS check passes and the certificate is issued, tick **Enforce HTTPS**.

## Visit counts

`index.html` loads GoatCounter (cookie-free, no consent banner needed) just
before `</head>`. All npsquared.online sites report to one dashboard at
https://npsquared.goatcounter.com, with the host at the start of each path
(for example `npsquared.online/`). The snippet is the same one the games hub
uses, in Games9999's `scripts/analytics.html`; keep the two in step.

It also loads the Cloudflare Web Analytics beacon (also cookie-free). In
Cloudflare, see **Web Analytics** > npsquared.online. That site is set to
"Enable with JS Snippet installation", so Cloudflare never injects its script
into the proxied admin. and heart. pages.
