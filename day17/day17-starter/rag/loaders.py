"""Day 17, Challenge A: load the client's real documents.

Stage L1 Load. Every loader returns a list of documents. A document is a dict with exactly these keys:

    "text"      the words of this piece of the file
    "source"    the file name, for example "promo_rules_2015.md"
    "doc_type"  "dictionary", "sop", "rules" or "email"   (from doc_type_for)
    "section"   the heading, column name or email subject this text belongs to
    "page"      page number (int) for files exported from PDF, else None
    "row"       row number (int) as a spreadsheet shows it (header = row 1), else None
    "version"   the version text from the top of the file, for example "2015", else None

Why every key: on Day 18 the answer cites these fields. A field you drop here can never be cited later.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

CLIENT_DOCS = Path(__file__).parent.parent / "data" / "client_docs"
PAGE_MARK = re.compile(r"^=== Page (\d+) ===$")
NUMBERED_HEADING = re.compile(r"^\d+\. \S")


def doc_type_for(file_name: str) -> str:
    """Given. Which kind of document a file is, from its name."""
    if file_name.startswith("data_dictionary"):
        return "dictionary"
    if file_name.startswith("sop_"):
        return "sop"
    if file_name.startswith("email_"):
        return "email"
    return "rules"


def make_doc(text: str, source: str, section: str, page=None, row=None, version=None) -> dict:
    """Given. Build one document dict with every key, in the order listed at the top."""
    return {"text": text, "source": source, "doc_type": doc_type_for(source), "section": section,
            "page": page, "row": row, "version": version}


# ---------- Challenge A ----------

def load_markdown(path: Path) -> list[dict]:
    """A1. One document per "## " section of a .md file.

    - Line 1 is the title ("# Promotion Rules 2015"). It is not a document.
    - If line 2 starts with "Version: ", version is the first word after it ("2015"). Otherwise None.
    - Each "## Heading" starts a new section. section = the heading text without "## ".
    - text = the lines under the heading joined with one space, with no empty lines.
    - page and row are None. source is the file name only (path.name).
    """
    raise NotImplementedError("A1: replace this line with your code")


def load_csv_dictionary(path: Path) -> list[dict]:
    """A2. One document per data row of the data dictionary CSV.

    - Read with csv.DictReader (it handles commas inside quotes).
    - row = the row number a spreadsheet shows: the header is row 1, so the first data row is row 2.
    - section = the value in the "column" field, for example "Sales".
    - text = "Column Sales: <meaning> Values: <values>."  and, only if example is not empty,
      " Example: <example>."  at the end.
    - page and version are None.
    """
    raise NotImplementedError("A2: replace this line with your code")


def load_paged_text(path: Path) -> list[dict]:
    """A3. A text file exported from a PDF: one document per (page, section).

    - Line 2 is "Version 4.2": version = the word after "Version " ("4.2").
    - A line "=== Page 2 ===" starts a new page. Lines before page 1 are the file header: skip them.
    - A line like "3. State holidays" (a number, a dot, a space, a word) starts a new section.
      section = the whole heading line, for example "3. State holidays".
    - A section can continue on the next page. Text at the top of a page, before any heading,
      belongs to the last heading seen (carry it over the page break).
    - text = the lines of that section on that page, joined with one space, no empty lines.
      Skip a piece with no text.
    - row is None.
    """
    raise NotImplementedError("A3: replace this line with your code")


def load_email(path: Path) -> list[dict]:
    """A4. One document per message in an email thread.

    - Messages are separated by a line "-----Original Message-----". The newest message is first.
    - Each message starts with header lines "From: ", "To: ", "Date: ", "Subject: ".
    - section = "<Subject> (from <From>, <Date>)",
      for example "Christmas trading 2015 (from Regional Office North, 2015-06-02)".
    - text = the lines after the headers, joined with one space, no empty lines.
    - page, row and version are None.
    """
    raise NotImplementedError("A4: replace this line with your code")


def load_all(folder: Path = CLIENT_DOCS) -> list[dict]:
    """A5. Load every file in folder, in file-name order, with the right loader.

    .md -> load_markdown   .csv -> load_csv_dictionary
    .txt whose name starts with "email_" -> load_email   any other .txt -> load_paged_text
    Any other file type: raise ValueError naming the file, so a new format is never skipped quietly.
    """
    raise NotImplementedError("A5: replace this line with your code")
