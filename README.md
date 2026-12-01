# NodePager website

Static marketing site for [nodepager.com](https://nodepager.com). Deploy the `dist/` folder to Cloudflare Pages. There is no build step on the host.

Local preview:

```bash
python3 -m http.server 8765 --directory dist
```

Regenerate `dist/` after copy changes (needs Python 3 and Pillow):

```bash
python3 build_site.py
```

Before the live cutover on `nodepager.com`, remove every `X-Robots-Tag: noindex, nofollow` line from `dist/_headers`. That header is only there so the `nodepager.pages.dev` preview stays out of search indexes. Canonical URLs already point at `https://nodepager.com/`.
