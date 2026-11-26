# blocos-carnaval-2027

A searchable table of the São Paulo street-carnival blocos for 2027, published with GitHub Pages.
The source is the PDF `Publicação DO 26112026 - Lista_de_Blocos.pdf` (31 pages, 780 blocos).
The page interface is in pt-BR.

## Files

| File | Contents |
|---|---|
| `docs/` | The GitHub Pages site. The workflow publishes this folder only. |
| `docs/index.html` | The page. It is standalone: no external files. You can also open it with a double-click. |
| `docs/data/lista-de-blocos-2027.csv` | The same rows as CSV (UTF-8). The page links to it. |
| `docs/data/lista-de-blocos-2027.json` | The same rows as JSON. The page links to it. |
| `docs/og-image.jpg` | The 1200×630 preview image for shared links. |
| `.github/workflows/pages.yml` | Deploys `docs/` to GitHub Pages. |
| `template.html` | The page layout, CSS, and script. `build.py` fills it with the data. |
| `build.py` | Reads the PDF, checks the rows, and writes `docs/index.html` and `docs/data/`. |

## Page features

- One search field for all columns. Case and accents do not matter. All words must match. Quotes make a phrase.
- A filter for the subprefeitura and a filter for the parade date. The date list is grouped by period.
- Sort by any column: click the column title. A second click reverses the order.
- The URL hash keeps the search and the filters, for example `#q=ibirapuera&date=06/02/2027`.
- On a phone (700 px or less), each row shows as a card.
- The design uses red, orange and yellow on a light background. Each period has a color: Pré Carnaval = yellow, Período Carnaval = orange, Pós Carnaval = red. The color shows as a bar at the start of each row and as a badge in the "Período" column.
- Link-preview tags (Open Graph) give a title, a description, and the preview image when the link is shared.

## Deploy to GitHub Pages

GitHub Pages on a free account needs a public repository.

1. Create the repository on GitHub and add it as the `origin` remote. Do not push yet:

   ```sh
   gh repo create blocos-carnaval-2027 --public --source=. --remote=origin
   ```

2. Set the Pages source to GitHub Actions:

   ```sh
   gh api -X POST "repos/{owner}/{repo}/pages" -f build_type=workflow
   ```

   You can also do this step in the web interface: Settings > Pages > Build and deployment > Source: "GitHub Actions".

3. Push the branch. The workflow starts and deploys `docs/`:

   ```sh
   git push -u origin main
   ```

4. Open the site at `https://<user>.github.io/blocos-carnaval-2027/`. The workflow run shows the URL.

If the first run fails because Pages was not on, do step 2 and then run `gh workflow run pages.yml`.

The workflow runs on each push to `main` that changes `docs/` or the workflow. It replaces the `%SITE_URL%` placeholder in the link-preview tags with the site URL, because link previews need absolute URLs. The page in the repository keeps the placeholder.

## Rebuild

If a new list is published, run the build with the new PDF:

```sh
uv run --no-project --with pdfplumber python -I build.py <path-to-pdf> docs
```

The build stops with an error if the table layout changes. It checks these items:

- Each page has one table with the 9 expected columns.
- No cell is empty.
- The `nº` column runs from 1 with no gap.
- Each `ID 2027` is unique.
- Each date and time has the expected format.
- Each entry in `CORRECTIONS` finds its old text.

If the publication date changes, change the source line in `template.html`.

To make the preview image again, take a 1200×630 screenshot of the page and convert it to JPEG:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --virtual-time-budget=4000 \
  --screenshot=/tmp/og.png "file://$PWD/docs/index.html"
sips -s format jpeg -s formatOptions 85 /tmp/og.png --out docs/og-image.jpg
```

If Chrome does not stop after it writes the PNG, stop it with Ctrl-C.

## Changes from the PDF

- Line breaks inside a cell are joined. A hyphen at the end of a line stays.
- The column "Data desfile" is split into the date and the period.
- "Período carnaval" and "Pré carnaval" are written as "Período Carnaval" and "Pré Carnaval" (47 rows).
- The `CORRECTIONS` list in `build.py` corrects errors in the source. Now it has one correction: rows 377 and 378 write "R. Arthur de Azevedo" two times each; the page uses "R. Artur de Azevedo", the spelling of the 14 other rows.
