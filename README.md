# axonarcade.github.io

The Axon Arcade website: a plain static site (HTML + CSS, no build step) served by GitHub Pages.

Live at **https://axonarcade.com**. The repo is named `AxonArcade.github.io`, so GitHub also serves it at https://axonarcade.github.io, which redirects to the custom domain set in `CNAME`.

## Pages

| Path | Page |
|---|---|
| `index.html` | Studio home page with the games list (Cat Nap first) |
| `swipe-mania/index.html` | Swipe Mania: how to play, the 9 levels, screenshots, features |
| `swipe-mania/privacy.html` | Swipe Mania privacy policy (use this URL in the Play Console) |
| `swipe-mania/terms.html` | Swipe Mania terms of service (the Terms of Service URL in the store listings) |
| `wordzi/index.html` | Wordzi: how to play, the two modes, screenshots, features |
| `wordzi/c/` | The page behind the links to a word picked for a friend, `/wordzi/c/?CODE`: goes on to the app, Google Play or the game in the browser |
| `wordzi/privacy.html` | Wordzi privacy policy (use this URL in the Play Console) |
| `wordzi/terms.html` | Wordzi terms of service (the Terms of Service URL in the store listings) |
| `cat-nap/index.html` | Cat Nap: how to play, screenshots, features |
| `cat-nap/privacy.html` | Cat Nap privacy policy (use this URL in the Play Console) |
| `cat-nap/terms.html` | Cat Nap terms of service (the Terms of Service URL in the store listings) |
| `cat-nap/play/` | Cat Nap in the browser: the files of the game project's Web export, copied here as they are. Replace all of them together when the game changes |
| `tubular-mayhem/index.html` | Tubular Mayhem: how to play, screenshots, features, questions, with Google Play, App Store, Microsoft Store and browser buttons |
| `tubular-mayhem/privacy.html` | Tubular Mayhem privacy policy (use this URL in the Play Console; the game's settings link to it too, so keep the address) |
| `tubular-mayhem/terms.html` | Tubular Mayhem terms of service (the Terms of Service URL in the store listings) |
| `tubular-mayhem/play/` | Tubular Mayhem in the browser: the files of the game project's Web export (`build/web/`), copied here as they are. Replace all of them together when the game changes |
| `404.html` | Shown by GitHub Pages for any missing path |
| `assets/css/site.css` | All styles, shared by every page |
| `assets/fonts/` | Fredoka, self-hosted (SIL Open Font License, see `OFL-Fredoka.txt`) |
| `assets/img/` | Axon Arcade mark, share image, and one folder per game |

## Preview locally

```sh
python3 -m http.server 8000
# open http://localhost:8000/
```

## Publish with GitHub Pages

1. Push to `main`.
2. On GitHub: **Settings → Pages → Build and deployment**, set Source to **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. The site appears at https://axonarcade.com after a minute or so.

`.nojekyll` tells Pages to serve the files as they are, without running Jekyll.

`.well-known/assetlinks.json` lets Android open those links in the app at once. It has the SHA-256 fingerprint of the app signing key (Play Console, not the upload key). For another game's links, add its app to that file and copy `wordzi/c/` with its own `data-package` and `data-scheme`.

`app-ads.txt` authorises Google AdMob to sell ads in our apps, one line per AdMob account (Swipe Mania and Wordzi use different ones; add a line whenever a game uses another account). AdMob reads it from https://axonarcade.com/app-ads.txt, the root of the website set in each app's Play Store listing, so it must stay at the site root. `CNAME` holds the custom domain; keep it, or GitHub drops the domain on the next deploy.

### Custom domain (axonarcade.com)

DNS is on Cloudflare. The records, all set to **DNS only** (grey cloud):

| Type | Name | Content |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `axonarcade.github.io` |
| TXT | `_github-pages-challenge-AxonArcade` | the code GitHub gives when verifying the domain |

The domain is verified in the AxonArcade organisation settings (Pages → Verified domains), so no other GitHub account can claim it. Settings → Pages has **Enforce HTTPS** on.

### If the address changes

Links between pages are relative, so they work at any address. Three things use the full address and need updating if the site moves (for example to a custom domain, or under a sub-path):

- `<base href="/">` in `404.html`: set it to the site's path (it stays `/` on any root domain).
- The `og:image` URLs in `index.html` and `swipe-mania/index.html` (the picture shown when a link is shared).

## Adding a game

1. Copy `swipe-mania/` to a new folder and rewrite the content.
2. Put its images in `assets/img/<game>/`. Screenshots are 540×960 WebP; 1080×1920 game captures can be converted with Pillow or `cwebp -resize 540 960`. For a landscape game use 960×540, with `phone wide`, `phones wide` and `shots wide` as in `tubular-mayhem/`.
3. Add a `game-card` for it in the Games section of `index.html`, and remove the "More games on the way" box if it no longer fits.
4. Add it to the header and footer links of `index.html`, `sitemap.xml` and `llms.txt`.

## Google Play developer page

`store/play-developer-header.png` (and `.jpg`) is the header image for the Play developer page: 4096 × 2304, no transparency, as Play requires. The logo and text stay in the middle so cropping only cuts decoration. To redraw it after a brand change:

```sh
python3 tools/make_play_header.py   # needs Pillow and numpy
```

## Swipe Mania assets

The logo, icon and screenshots are copied from the game project (`ui/logo.png`, `icon.svg`, `screenshots/`). If the game's art changes, re-export them here.
