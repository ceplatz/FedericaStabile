# federicastabile.it — static rebuild
- `site/` = deployable static site (GitHub Pages/Netlify/Cloudflare Pages/Firebase). `site/CNAME` already set.
- `build.py` regenerates `site/` from `capture/api/*.json` (WordPress REST capture of the live site).
- `capture/` = full backup: REST JSON (pages, posts, media), raw HTML of every page, all 80 media files (incl. PDF).
- TODO placeholders in `build.py`: `TAGLINE` (3 words) and `VIRIDIAN_URL`.
