"""Day 17, Challenge A: the client's acceptance tests for loading their documents. Do not change."""
from rag.loaders import CLIENT_DOCS, load_all, load_csv_dictionary, load_email, load_markdown, load_paged_text

KEYS = ["text", "source", "doc_type", "section", "page", "row", "version"]


def test_a1_markdown_sections_and_version():
    docs = load_markdown(CLIENT_DOCS / "promo_rules_2015.md")
    assert [d["section"] for d in docs] == ["Daily Promo", "Promo2", "Combining promotions",
                                           "Holidays and promotions", "Measuring promotion impact"]
    assert list(docs[0]) == KEYS
    assert docs[0]["version"] == "2015" and docs[0]["doc_type"] == "rules"
    assert docs[0]["page"] is None and docs[0]["row"] is None and docs[0]["source"] == "promo_rules_2015.md"
    assert docs[0]["text"].startswith("A store-level Promo runs for a single day")
    assert "  " not in docs[0]["text"] and "\n" not in docs[0]["text"]


def test_a1_title_line_is_not_a_document():
    docs = load_markdown(CLIENT_DOCS / "kpi_definitions.md")
    assert len(docs) == 6 and all("KPI Definitions" not in d["text"] for d in docs)
    assert docs[0]["version"] == "3"


def test_a2_one_document_per_row_with_spreadsheet_row_number():
    docs = load_csv_dictionary(CLIENT_DOCS / "data_dictionary.csv")
    assert len(docs) == 14
    sales = docs[3]
    assert sales["section"] == "Sales" and sales["row"] == 5 and sales["doc_type"] == "dictionary"
    assert sales["text"] == ("Column Sales: The turnover of a store on one day, in euros. Days with Open = 0 "
                             "always have 0 sales. Values: 0 or more. Example: 5263.")


def test_a2_empty_example_is_left_out():
    last = load_csv_dictionary(CLIENT_DOCS / "data_dictionary.csv")[-1]
    assert last["section"] == "PromoInterval" and last["row"] == 15
    assert "Example" not in last["text"]


def test_a3_pages_sections_and_version():
    docs = load_paged_text(CLIENT_DOCS / "sop_store_operations_v4.2.txt")
    assert [(d["page"], d["section"]) for d in docs] == [
        (1, "1. Purpose"), (1, "2. Opening hours"), (2, "2. Opening hours"), (2, "3. State holidays"),
        (2, "4. School holidays"), (3, "5. Staff planning"), (3, "6. Refurbishment and unplanned closures"),
        (3, "7. Cash handling")]
    assert all(d["version"] == "4.2" and d["doc_type"] == "sop" and d["row"] is None for d in docs)


def test_a3_heading_carries_over_the_page_break():
    docs = load_paged_text(CLIENT_DOCS / "sop_store_operations_v4.2.txt")
    assert docs[2]["text"] == "Stores in railway stations may keep extended hours if the lease requires it."
    assert all("STORE OPERATIONS" not in d["text"] and "Exported" not in d["text"] for d in docs)


def test_a4_one_document_per_message():
    docs = load_email(CLIENT_DOCS / "email_regional_office.txt")
    assert [d["section"] for d in docs] == [
        "Christmas trading 2015 (from Regional Office North, 2015-06-02)",
        "Christmas trading 2015 (from Store manager, store 262, 2015-05-28)"]
    assert docs[0]["text"].startswith("Dear managers, Stores in the North region")
    assert "From:" not in docs[0]["text"] and "Subject" not in docs[1]["text"]
    assert docs[0]["doc_type"] == "email" and docs[0]["version"] is None


def test_a5_load_all_files_in_name_order():
    docs = load_all()
    assert len(docs) == 44
    sources = [d["source"] for d in docs]
    assert sources == sorted(sources)
    assert len(set(sources)) == 7


def test_a5_unknown_file_type_is_never_skipped_quietly(tmp_path):
    (tmp_path / "notes.docx").write_text("x")
    try:
        load_all(tmp_path)
    except ValueError as err:
        assert "notes.docx" in str(err)
    else:
        raise AssertionError("load_all must raise ValueError for a file it cannot read")
