#!/usr/bin/env python3
"""Parse Sicherman's C5 cube2 5x5x5 pentacube-pair catalogue table.

The HTML uses *implicit* cell closing (no </TD>/</TH> tags), so the parser
flushes the currently open cell whenever a new cell/row/table starts.

Preserves COLSPAN semantics so every <td>/<th> maps to the correct
(row, col) index in the matrix. Extracts:
  - all yellow cells (BGCOLOR="#ffdd00")  -> unique tilings
  - red 'x' cells (<FONT COLOR="#cc0000">&times;</FONT>) -> no solution
  - first <A href> inside a cell           -> published tiling image
  - header background colours (green #ccff99 => mono-tiler)
"""
import html.parser
import json
import sys

YELLOW = "#ffdd00"
RED = "#cc0000"
GREEN = "#ccff99"


class TableParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.cur_table = None
        self.cur_row = None
        self.cur_cell = None
        self.cell_text = []
        self.cell_href = ""
        self.cell_red = False
        self.tables = []

    # -- helpers ----------------------------------------------------------
    def _flush_cell(self):
        if self.cur_cell is not None:
            self.cur_cell["text"] = "".join(self.cell_text).strip()
            if self.cell_href:
                self.cur_cell["href"] = self.cell_href
            if self.cell_red:
                self.cur_cell["red"] = True
        self.cur_cell = None

    def _start_cell(self, tag, attrs):
        self._flush_cell()
        self.cur_cell = {
            "type": tag,
            "colspan": int(attrs.get("colspan", "1")),
            "bgcolor": attrs.get("bgcolor", attrs.get("BGCOLOR", "")).lower(),
            "href": "",
            "red": False,
            "text": "",
        }
        self.cell_text = []
        self.cell_href = ""
        self.cell_red = False
        self.cur_row["cells"].append(self.cur_cell)

    # -- parser callbacks --------------------------------------------------
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self._flush_cell()
            self.in_table = True
            self.cur_table = {"rows": []}
            self.tables.append(self.cur_table)
        elif tag == "tr" and self.in_table:
            self._flush_cell()
            if self.cur_row is not None:
                self.cur_row = None
            self.cur_row = {"cells": []}
            self.cur_table["rows"].append(self.cur_row)
        elif tag in ("td", "th") and self.cur_row is not None:
            self._start_cell(tag, attrs)
        elif tag == "a" and self.cur_cell is not None:
            href = attrs.get("href", "")
            if href and not self.cell_href:
                self.cell_href = href
        elif tag == "font" and self.cur_cell is not None:
            color = attrs.get("color", "").lower()
            if color == RED:
                self.cell_red = True

    def handle_endtag(self, tag):
        if tag == "tr" and self.in_table:
            self._flush_cell()
            # keep row for reference; a new row will replace it
        elif tag == "table":
            self._flush_cell()
            self.in_table = False
            self.cur_row = None
        elif tag in ("td", "th"):
            self._flush_cell()

    def handle_data(self, data):
        if self.cur_cell is not None:
            self.cell_text.append(data)

    def handle_entityref(self, name):
        if self.cur_cell is not None:
            import html
            try:
                self.cell_text.append(html.unescape("&%s;" % name))
            except Exception:
                self.cell_text.append("&%s;" % name)

    def handle_charref(self, name):
        if self.cur_cell is not None:
            import html
            try:
                self.cell_text.append(html.unescape("&#%s;" % name))
            except Exception:
                self.cell_text.append("&#%s;" % name)


def expand_rows(rows):
    """Expand each row into a dict mapping column index -> cell."""
    expanded = []
    for r in rows:
        out = {}
        col = 0
        for c in r["cells"]:
            for _ in range(c["colspan"]):
                out[col] = c
                col += 1
        expanded.append(out)
    return expanded


def main(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        html_text = f.read()
    p = TableParser()
    p.feed(html_text)
    if not p.tables:
        print("NO TABLE FOUND", file=sys.stderr)
        sys.exit(1)
    table = max(p.tables, key=lambda t: sum(len(r["cells"]) for r in t["rows"]))
    rows = table["rows"]
    if not rows:
        print("EMPTY TABLE", file=sys.stderr)
        sys.exit(1)

    # header row
    header_row = rows[0]["cells"]
    headers = []
    for c in header_row:
        for _ in range(c["colspan"]):
            headers.append(c["text"])

    data_rows = rows[1:]
    row_labels = []
    data_cells = []
    for r in data_rows:
        cells = r["cells"]
        row_labels.append(cells[0]["text"] if cells else "")
        data_cells.append(cells[1:])

    expanded = expand_rows([{"cells": c} for c in data_cells])
    ncols = len(headers)

    yellow = []
    red = []
    solved = []
    matrix = {}
    for ri, rlab in enumerate(row_labels):
        row = expanded[ri]
        for ci in range(ncols - 1):
            if ci not in row:
                continue
            cell = row[ci]
            clab = headers[ci + 1] if ci + 1 < ncols else "?"
            key = (rlab, clab)
            matrix[key] = cell
            if cell["bgcolor"] == YELLOW:
                yellow.append({"row": rlab, "col": clab, "href": cell["href"],
                               "text": cell["text"]})
            if cell.get("red") or cell["text"].replace("\u00d7", "x") in ("x", "X"):
                red.append({"row": rlab, "col": clab, "href": cell["href"],
                            "text": cell["text"]})
            if cell["href"]:
                solved.append({"row": rlab, "col": clab, "href": cell["href"]})

    return {
        "headers": headers,
        "row_labels": row_labels,
        "yellow": yellow,
        "red": red,
        "solved": solved,
        "solved_count": len(solved),
        "ncols": ncols,
        "nrows": len(row_labels),
    }


if __name__ == "__main__":
    res = main(sys.argv[1])
    print(json.dumps(res, indent=2))
