# qualbloco

A searchable table of the São Paulo street-carnival blocos for 2027, published with GitHub Pages at <https://qualbloco.com.br/>.
The source is the PDF `Publicação DO 26112026 - Lista_de_Blocos.pdf` (31 pages, 780 blocos).
The page interface is in pt-BR.

## Files

| File | Contents |
|---|---|
| `docs/` | The GitHub Pages site. The workflow publishes this folder only. |
| `docs/index.html` | The page. You can also open it with a double-click. When no Google ID is set, it has no external files. |
| `docs/data/lista-de-blocos-2027.csv` | The same rows as CSV (UTF-8). The page links to it. |
| `docs/data/lista-de-blocos-2027.json` | The same rows as JSON. The page links to it. |
| `docs/data/lista-de-blocos-2027.pdf` | An exact copy of the source PDF (SHA-256 `194007d29ca73efbc2f03d12f328d730eecd66d9dc40e8e5456d706de8078ffc`). The page links to it, and the download keeps the original file name. |
| `docs/og-image.jpg` | The 1200×630 preview image for shared links. |
| `docs/privacidade.html` | The privacy policy page (pt-BR). The main page footer links to it. |
| `docs/ads.txt` | Only when `ADSENSE_CLIENT` is set. The AdSense authorized-seller line. |
| `.github/workflows/pages.yml` | Deploys `docs/` to GitHub Pages. |
| `template.html` | The page layout, CSS, and script. `build.py` fills it with the data. |
| `privacy-template.html` | The privacy policy text. `build.py` keeps the sections that match the settings. |
| `build.py` | Reads the PDF, checks the rows, and writes `docs/index.html` and `docs/data/`. The settings (`SITE_URL`, `PDF_NAME`, and the Google IDs) are at the top. |

## Page features

- One search field for all columns. Case and accents do not matter. All words must match. Quotes make a phrase.
- A filter for the subprefeitura and a filter for the parade date. The date list is grouped by period.
- Sort by any column: click the column title. A second click reverses the order.
- The URL hash keeps the search and the filters, for example `#q=ibirapuera&date=06/02/2027`.
- On a phone (700 px or less), each row shows as a card.
- The design uses red, orange and yellow on a light background. Each period has a color: Pré Carnaval = yellow, Período Carnaval = orange, Pós Carnaval = red. The color shows as a bar at the start of each row and as a badge in the "Período" column.
- Downloads: CSV, JSON, and the original PDF.
- Link-preview tags (Open Graph) give a title, a description, and the preview image when the link is shared. They use absolute URLs on `https://qualbloco.com.br/`, so previews work after the domain is live.

## Analytics and ads

The page has optional Google Tag Manager, Google Analytics 4 and Google AdSense code. To turn them on, set the IDs at the top of `build.py`, run the build, then commit and push `docs/`:

- `GTM_CONTAINER_ID`: the Google Tag Manager container ID (`GTM-...`). The build adds the official Tag Manager snippet: a script at the top of the head and a `<noscript>` iframe after `<body>`. The site uses `GTM-TR7WG2WC`. Its version 2 sends data to the GA4 streams `G-NRJYRWE0F5` and `G-GWYPTDYCTS`. Add GA4 streams inside this container; a second container that sends to the same streams counts each visit two times.
- `GA_MEASUREMENT_ID`: a GA4 measurement ID (`G-...`), for GA4 without Tag Manager. The build adds the GA4 tag to the page head. Set this or `GTM_CONTAINER_ID`, not both: the build stops, because each visit would count two times.
- `ADSENSE_CLIENT`: the AdSense publisher ID (`ca-pub-` and 16 digits). The build adds the AdSense script and the `google-adsense-account` meta tag, which AdSense uses to verify the site. It also writes `docs/ads.txt`. The site uses `ca-pub-2886980295110566`.
- `ADSENSE_FOOTER_SLOT`: the ID of a display ad unit. The build adds a small ad slot, with the label "Publicidade", at the top of the footer. If AdSense has no ad to show, the page hides the slot.

If an ID is empty, the build leaves out its code. The build stops if an ID has the wrong format.

In GA4 (also when Tag Manager loads it), turn off "Page changes based on browser history events": go to the web data stream, then Enhanced measurement > Page views > advanced settings. The page writes the search to the URL hash with `history.replaceState`. If this option is on, GA4 can count each search update as a page view.

AdSense requires a privacy policy that tells visitors that Google and other third parties use cookies to show ads. The build writes `docs/privacidade.html` with the sections that match the IDs: with no ID, the policy says that the site has no cookies; with `GA_MEASUREMENT_ID` or `ADSENSE_CLIENT`, it adds the Google Analytics or the AdSense section, with the AdSense disclosures that Google requires.

The privacy settings are also at the top of `build.py`:

- `PRIVACY_UPDATED`: the date at the top of the policy. Change it each time that the policy text changes, also when you set or remove a Google ID.
- `OPERATOR_NAME`: the person or company that runs the site. If it is empty, the policy gives no name.
- `CONTACT_URL` and `CONTACT_LABEL`: the contact for visitors (`https://` or `mailto:`). The default is the GitHub issues page of the repository. Issues are public, so an e-mail address is better for privacy requests.

The policy text is a starting point, not legal advice.

## Deploy to GitHub Pages

Run the `gh` commands in this folder. `gh` fills `{owner}` and `{repo}` from the `origin` remote.

1. Create the public repository on GitHub and add it as the `origin` remote. Do not push yet:

   ```sh
   gh repo create qualbloco --public --source=. --remote=origin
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

   The site is now at `https://bbcoimbra.github.io/qualbloco/`. If the first run fails because Pages was not on, do step 2 and then run `gh workflow run pages.yml`.

   The workflow runs only when a push changes `docs/` or the workflow. The first push of a new repository can start no run, because GitHub compares the branch with itself. In that case, start the workflow by hand: `gh workflow run pages.yml`.

## Rebuild

To rebuild from the PDF in the repository:

```sh
uv run --no-project --with pdfplumber python -I build.py docs/data/lista-de-blocos-2027.pdf docs
```

If a new list is published, give the path of the new PDF. The build copies it to `docs/data/lista-de-blocos-2027.pdf`. Then do these changes:

1. Set `PDF_NAME` in `build.py` to the file name of the new PDF.
2. Change the publication date in the source line and in the footer of `template.html`.
3. Run the build again.

The build stops with an error if the table layout changes. It checks these items:

- Each page has one table with the 9 expected columns.
- No cell is empty.
- The `nº` column runs from 1 with no gap.
- Each `ID 2027` is unique.
- Each date and time has the expected format.
- Each entry in `CORRECTIONS` finds its old text.
- The PDF copy in `docs/data/` is identical to the source PDF.
- The page has no placeholder without a value.

To make the preview image again, take a 1200×630 screenshot of the page and convert it to JPEG:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --virtual-time-budget=4000 \
  --screenshot=/tmp/og.png "file://$PWD/docs/index.html"
sips -s format jpeg -s formatOptions 85 /tmp/og.png --out docs/og-image.jpg
```

If Chrome does not stop after it writes the PNG, stop it with Ctrl-C.

## Changes from the PDF

The PDF in `docs/data/` has no changes. The table on the page has these changes:

- Line breaks inside a cell are joined. A hyphen at the end of a line stays.
- The column "Data desfile" is split into the date and the period.
- "Período carnaval" and "Pré carnaval" are written as "Período Carnaval" and "Pré Carnaval" (47 rows).
- The `CORRECTIONS` list in `build.py` corrects errors in the source. Now it has one correction: rows 377 and 378 write "R. Arthur de Azevedo" two times each; the page uses "R. Artur de Azevedo", the spelling of the 14 other rows.
