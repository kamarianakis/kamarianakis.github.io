# kamarianakis.eu: personal academic website

Plain static site served by GitHub Pages from the **root of this repository** (custom domain in `CNAME`).
No Hugo, no Node, no packages. The only tool is `python3 build.py` (standard library only), and
the output sits right next to the sources, so deploying is just commit + push.

## Layout

| Path | What it is | Edit by hand? |
|---|---|---|
| `_src/pages/index.html` | Home page: about, CV, selected publications, contact | **yes** |
| `_src/pages/students.html` | Students page (one `<li>` per thesis) | **yes** |
| `_src/pages/teaching.html` | Teaching page (one `<li>` per course) | **yes** |
| `_src/publications.json` | Every publication (drives list page, one page per paper, home highlights) | **yes** |
| `_src/template.html` | Shared layout: `<head>`, nav bar, footer, cite dialog | **yes** |
| `css/style.css`, `js/*.js` | Styling and small scripts | **yes** |
| `img/`, `files/myCV.pdf`, `fonts/` | Images, CV, icon fonts | **yes** |
| `publication/<slug>/*.pdf`, `cite.bib` | Paper PDFs and BibTeX, one folder per paper | **yes** (add files) |
| `index.html`, `students/`, `teaching/`, `publication/index.html`, `publication/<slug>/index.html`, `404.html`, `sitemap.xml`, `robots.txt` | **Generated** | **no**: change `_src/` and rebuild |

## Everyday tasks

After any change under `_src/` run `python3 build.py`, then look at the result (e.g. `python3 -m http.server 8000`
and open http://localhost:8000), then commit and push.

**Edit text on the home page**: change `_src/pages/index.html`. Page files start with a few `<!-- key: value -->`
lines (title, output path, which nav item is highlighted, extra scripts, description); keep them.

**Add a publication**
1. Create the folder `publication/<slug>/`, with `<slug>` like `2026-short-name-venue` (lowercase, dashes; it becomes the URL).
2. Put the PDF and a `cite.bib` in it (file names are case-sensitive on GitHub!).
3. Add an object to `_src/publications.json` (newest first is tidy but not required, the build sorts by date):
   ```json
   {
     "slug": "2026-short-name-venue",
     "title": "Full title",
     "authors": ["Manos Kamarianakis", "Someone Else"],
     "date": "2026-05-01",
     "type": "conference",
     "featured": true,
     "venue": "<em>Journal or Proceedings name</em>, vol. 1, pp. 1-10, Publisher. <ins>Best Paper Award</ins>",
     "doi": "10.1000/xyz123",
     "url": "https://publisher.example/paper",
     "preprint": "paper.pdf",
     "abstract": "Plain text abstract."
   }
   ```
   - `type` is one of `conference`, `journal`, `preprint`, `book-section`, `thesis`.
   - Required: `slug`, `title`, `authors`, `date`, `type`. Everything else is optional; a button (Preprint, Cite, DOI, URL) only appears when its data exists.
   - `doi` is the bare DOI (no `https://doi.org/`). `venue` may contain `<em>` and `<ins>`.
   - `"featured": true` puts it in the **Selected Publications** block on the home page (the 5 newest featured ones are shown).
   - `"draft": true` keeps an entry in the file but out of the site.
4. Build.

**Edit a publication**: change its object in `publications.json`; build.

**Students / Teaching**: edit the `<li>` lists in `_src/pages/students.html` / `teaching.html`.
The filters read the text of each item: a student line must end with the year or `ongoing`;
a course line needs an academic year like `2024-2025`, the word `undergraduate` or `graduate`, and `TUC-ECE` or `UoC-CSD`.

**Change the nav bar or footer**: `_src/template.html` (links in the `NAV` list at the top of `build.py`).

**Colours, fonts, sizes**: variables at the top of `css/style.css`.

## Rules and gotchas

- **Never publish students' thesis PDFs.** The university asked for them to be taken down (Nov 2026), so the Students page lists titles only, with no PDF links, and `files/` must not contain thesis files.
- File names on GitHub Pages are case-sensitive, macOS is not. `build.py` warns when a `preprint` file name does not match exactly.
- The site loads Google Fonts, the Academicons icon font (Google Scholar, ORCID, arXiv, CV icons) and Google Analytics from external hosts; everything else is local.
- Canonical URL and sitemap use `SITE_URL` in `build.py` (the custom domain).
- Large PDFs live in git history; do not commit new large binaries casually.
