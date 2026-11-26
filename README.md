# blocos-carnaval-2027

A searchable table of the São Paulo street-carnival blocos for 2027.
The source is the PDF `Publicação DO 26112026 - Lista_de_Blocos.pdf` (31 pages, 780 blocos).

## Files

| File | Contents |
|---|---|
| `lista-de-blocos-do-20261126.html` | The page. Open it with a double-click. It has no external files. |
| `data/lista-de-blocos-2027.csv` | The same rows as CSV (UTF-8). |
| `data/lista-de-blocos-2027.json` | The same rows as JSON. |
| `template.html` | The page layout, CSS, and script. `build.py` fills it with the data. |
| `build.py` | Reads the PDF, checks the rows, and writes the three output files. |

## Page features

- One search field for all columns. Case and accents do not matter. All words must match. Quotes make a phrase.
- A filter for the subprefeitura and a filter for the parade date. The date list is grouped by period.
- Sort by any column: click the column title. A second click reverses the order.
- The URL hash keeps the search and the filters, for example `#q=ibirapuera&date=06/02/2027`.
- On a phone (700 px or less), each row shows as a card.
- The design uses red, orange and yellow on a light background. Each period has a color: Pré Carnaval = yellow, Período Carnaval = orange, Pós Carnaval = red. The color shows as a bar at the start of each row and as a badge in the "Período" column.

## Rebuild

If a new list is published, run the build with the new PDF:

```sh
uv run --no-project --with pdfplumber python -I build.py <path-to-pdf> .
```

The build stops with an error if the table layout changes. It checks these items:

- Each page has one table with the 9 expected columns.
- No cell is empty.
- The `nº` column runs from 1 with no gap.
- Each `ID 2027` is unique.
- Each date and time has the expected format.

If the publication date changes, change the output file name in `build.py` and the source line in `template.html`.

## Changes from the PDF

- Line breaks inside a cell are joined. A hyphen at the end of a line stays.
- The column "Data desfile" is split into the date and the period.
- "Período carnaval" and "Pré carnaval" are written as "Período Carnaval" and "Pré Carnaval" (47 rows).
- The `CORRECTIONS` list in `build.py` corrects errors in the source. Now it has one correction: rows 377 and 378 write "R. Arthur de Azevedo" two times each; the page uses "R. Artur de Azevedo", the spelling of the 14 other rows.
