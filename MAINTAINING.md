# Maintaining this site

Plain HTML, one stylesheet and one small script. There is no framework and no build step for the pages. One script stamps the shared header and footer.

## Layout

```
index.html                                  homepage
research/orbit-mamba/                       overview of the arXiv preprint under review at IEEE TGRS
research/mambarefine-cd/                    MERCon 2026 paper page
research/visual-encoders/igarss/            IGARSS 2026 paper page
research/visual-encoders/jstars-extension/  ongoing JSTARS extension
research/multi-hazard/, active-auditing/    short overviews of ongoing and prospective work
projects/<old-name>/index.html              redirects from the old URLs; keep them
css/site.css                                shared styles (tokens at the top)
css/projects.css                            per-project identities, loaded only by the six research pages
js/site.js                                  BibTeX copy, the two real-data viewers, the IGARSS chart, figure lightbox
assets/                                     favicon, Open Graph cards, images
Documents/Dineth_Research_CV.pdf            built from cv/Dineth_Research_CV.tex
404.html, robots.txt, sitemap.xml
cv/                                         CV source (not deployed)
tools/sync_chrome.py                        stamps the shared header and footer (not deployed)
tools/build_assets.py                       regenerates assets/img and assets/og (not deployed)
tools/build_home_figures.py                 hero mosaic, homepage publication grids, portrait (not deployed)
tools/build_motifs.py                       abstract SVG motifs for the project pages (not deployed)
images/                                     source images for the build script (not deployed)
```

Pages work without JavaScript; the viewers and the chart only add to content already in the HTML.

## What gets published

`.github/workflows/pages.yml` deploys only the paths listed in `PUBLIC`. Everything else stays out of the site, including `tools/`, `cv/`, `images/` and any other PDF. Never add `Documents/` as a whole. Anything inside `assets/` is public even when no page links to it, so do not leave unpublished figures there. `Documents/Transcript.pdf` and `images/Orbitmamba.png` are listed in `.gitignore` and must not be committed again.

## Design system

The visual language follows paper companion sites such as EAGLE: full-width bands that alternate between white and a pale blue-grey (`band`, `band--muted`), centred section heads with a small label (`head`, `label`), framed figures (`media-frame`, `fig-wrap`), result tables in cards with the paper's own row highlighted (`table-card`, `tr.ours`), numbered method stages (`stages`), headline numbers (`stats`) and a dark BibTeX block (`code-card`). Type is Google Sans for headings and controls and Noto Sans for text. Colours are the tokens at the top of `css/site.css`.

Every headline number in a `stat` or `kpi` must be copied from a table on the same paper page. The hero mosaic is made only from released paper imagery; rebuild it with `python tools/build_home_figures.py`.

## Project identities

Each research page sets `<body class="proj proj--KEY">` (orbit, refine, igarss, jstars, hazard, audit) and loads `css/projects.css` after `site.css`. The theme re-points the shared colour tokens (`--brand`, `--ink`, `--line`, ...), so buttons, tables, viewers and the BibTeX block follow it. It also gives the page its own hero composition (`ph-KEY`), background and heading face:

| Page | Identity | Heading face |
|---|---|---|
| ORBIT-Mamba | dark navy introduction with abstract orbit lines, margin labels | Google Sans, IBM Plex Mono |
| MambaRefine-CD | real change pair in the hero, deep-green band for the viewer | Google Sans |
| IGARSS benchmark | ivory technical report, numbered sections, ruled tables | Source Serif 4, IBM Plex Mono |
| JSTARS extension | cool palette with an abstract graticule | Source Serif 4 |
| Multi-hazard dataset | atlas plate: earth tones, synthetic contours, a map-style key | Newsreader |
| Active auditing | mathematical paper: STIX type, numbered sections, "Remark", sampling lattice | STIX Two Text |

The motifs in `assets/img/motifs/` are generated (`python tools/build_motifs.py`) and depict no model, dataset, place or result. Keep scientific colours (masks, class colours, chart families) unchanged whatever the theme. On the homepage, each project's accent appears only as the kicker colour and a 3 px line (`acc-KEY`).

## Shared header and footer

Each page has empty marker pairs, `<!-- site-header --><!-- /site-header -->` and `<!-- site-footer --><!-- /site-footer -->`. After editing the navigation or footer in `tools/sync_chrome.py`, run `python tools/sync_chrome.py`.

## Common edits

- **News item.** Copy an `<li>` in the News list on `index.html`. Newest first, real dates only, three to five items.
- **New publication.** Copy an `<article class="paper">` block on `index.html` (thumbnail, title, authors with your name in `<strong>`, venue, status, summary and links). Link the title to the portfolio overview and use the Project Page button for the official companion site.
- **ORBIT-Mamba status.** Keep the homepage, `research/orbit-mamba/`, and the CV synchronized. The manuscript is under review at IEEE TGRS and the preprint is available as [arXiv:2612.32018](https://arxiv.org/abs/2612.32018).
- **JSTARS extension.** Name the encoders and the second dataset, and add numbers, only once they are approved for release.
- **CV.** Edit `cv/Dineth_Research_CV.tex`, run `pdflatex` twice, and copy the PDF to `Documents/`.
- **"Last updated"** is in the footer template in `tools/sync_chrome.py`.

## IGARSS chart

The chart is drawn from Table I, which is the single source of truth. Each numeric column needs a `data-key` on its `<th>`, and each row needs `data-family` and `data-short`.

## Images

Run `python tools/build_assets.py "<path to MY Publications>"` after a figure changes. Keep scientific figures uncropped. Masks are saved lossless.

## Preview locally

From the folder that contains `Research_portfolio/`, run `python -m http.server 8765` and open http://localhost:8765/Research_portfolio/.

## Rules worth keeping

- Only published numbers go on the site. Unpublished manuscripts, ablations and reviewer material stay out.
- Say plainly whether each item is published, under review, ongoing or prospective.
- When in doubt, remove rather than add. Remove a link rather than leave it dead.
