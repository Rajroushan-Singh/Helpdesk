from src.helpdesk.chunker import (
    parse_document_sections,
    split_into_blocks,
    infer_category
)


def test_heading_sections():

    text = """
# Password Policy

Password requirements are defined here.

## MFA

MFA must be enabled.
"""

    sections = parse_document_sections(text)

    assert len(sections) == 2

    assert sections[0]["section"] == "Password Policy"

    assert (
        sections[1]["section"]
        == "Password Policy > MFA"
    )


def test_paragraph_splitting():

    text = """
First paragraph.

Second paragraph.
"""

    blocks = split_into_blocks(text)

    assert len(blocks) == 2


def test_category_inference():

    category = infer_category(
        "POL014_Password_Policy",
        "Password requirements and password management"
    )

    assert category == "Identity and Access"