# qualbloco

A searchable table of the São Paulo street-carnival blocos for 2027, published with GitHub Pages at <https://qualbloco.com.br/>.
The source is the PDF `Publicação DO 26112026 - Lista_de_Blocos.pdf` (31 pages, 780 blocos).
The page interface is in pt-BR.

## Files

| File | Contents |
|---|---|
| `docs/` | The GitHub Pages site. The workflow publishes this folder only. |
| `docs/index.html` | The page. It is standalone: no external files. You can also open it with a double-click. |
| `docs/data/lista-de-blocos-2027.csv` | The same rows as CSV (UTF-8). The page links to it. |
| `docs/data/lista-de-blocos-2027.json` | The same rows as JSON. The page links to it. |
| `docs/data/lista-de-blocos-2027.pdf` | An exact copy of the source PDF (SHA-256 `194007d29ca73efbc2f03d12f328d730eecd66d9dc40e8e5456d706de8078ffc`). The page links to it, and the download keeps the original file name. |
| `docs/og-image.jpg` | The 1200×630 preview image for shared links. |
| `.github/workflows/pages.yml` | Deploys `docs/` to GitHub Pages. |
| `template.html` | The page layout, CSS, and script. `build.py` fills it with the data. |
| `build.py` | Reads the PDF, checks the rows, and writes `docs/index.html` and `docs/data/`. `SITE_URL` and `PDF_NAME` are at the top. |

## Page features

- One search field for all columns. Case and accents do not matter. All words must match. Quotes make a phrase.
- A filter for the subprefeitura and a filter for the parade date. The date list is grouped by period.
- Sort by any column: click the column title. A second click reverses the order.
- The URL hash keeps the search and the filters, for example `#q=ibirapuera&date=06/02/2027`.
- On a phone (700 px or less), each row shows as a card.
- The design uses red, orange and yellow on a light background. Each period has a color: Pré Carnaval = yellow, Período Carnaval = orange, Pós Carnaval = red. The color shows as a bar at the start of each row and as a badge in the "Período" column.
- Downloads: CSV, JSON, and the original PDF.
- Link-preview tags (Open Graph) give a title, a description, and the preview image when the link is shared. They use absolute URLs on `https://qualbloco.com.br/`, so previews work after the domain is live.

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

## Custom domain: qualbloco.com.br

Do these steps in this sequence. Domain verification comes first, so that no other GitHub account can take the domain while the DNS records point to GitHub.

1. Verify the domain for your GitHub account. Go to the account Settings > Pages > "Add a domain", and type `qualbloco.com.br`. GitHub shows a TXT record:

   | Name | Type | Value |
   |---|---|---|
   | `_github-pages-challenge-bbcoimbra.qualbloco.com.br` | TXT | the code that GitHub shows |

   Add the record at the DNS provider of the domain (for a `.com.br` domain, this is usually Registro.br). Then click "Verify".

2. Add the site records at the DNS provider:

   | Name | Type | Value |
   |---|---|---|
   | `qualbloco.com.br` | A | `185.199.108.153` |
   | `qualbloco.com.br` | A | `185.199.109.153` |
   | `qualbloco.com.br` | A | `185.199.110.153` |
   | `qualbloco.com.br` | A | `185.199.111.153` |
   | `qualbloco.com.br` | AAAA | `2606:50c0:8000::153` |
   | `qualbloco.com.br` | AAAA | `2606:50c0:8001::153` |
   | `qualbloco.com.br` | AAAA | `2606:50c0:8002::153` |
   | `qualbloco.com.br` | AAAA | `2606:50c0:8003::153` |
   | `www.qualbloco.com.br` | CNAME | `bbcoimbra.github.io` |

   Remove other A, AAAA, or CNAME records for these names, for example a parking page of the registrar.

3. Set the custom domain on the repository:

   ```sh
   gh api -X PUT "repos/{owner}/{repo}/pages" -f cname=qualbloco.com.br
   ```

   You can also do this step in Settings > Pages > Custom domain. A workflow deployment does not use a `CNAME` file, so the repository has none.

4. When the DNS check passes, GitHub issues the HTTPS certificate. DNS changes can take up to 24 hours. Then enforce HTTPS:

   ```sh
   gh api -X PUT "repos/{owner}/{repo}/pages" -F https_enforced=true
   ```

5. Open <https://qualbloco.com.br/> and <https://www.qualbloco.com.br/>. The `www` address redirects to the apex domain.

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
