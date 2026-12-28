import re
from pathlib import Path
from typing import Dict, List


PLACEHOLDER_PATTERN = re.compile(
    r"\[[^\]]+\]"
)


def count_tokens(text: str, tokenizer) -> int:
    return len(
        tokenizer.encode(
            text,
            add_special_tokens=False
        )
    )


def parse_document_sections(text: str) -> List[Dict]:
    """Extract Markdown content under heading-based sections."""

    lines = text.splitlines()

    sections = []
    heading_stack = []
    current_lines = []
    current_heading = "Introduction"
    section_index = 0

    for line in lines:

        match = re.match(
            r"^(#{1,6})\s+(.+)$",
            line.strip()
        )

        if match:
            content = "\n".join(current_lines).strip()

            if content:
                sections.append({
                    "section": current_heading,
                    "section_index": section_index,
                    "text": content
                })
                section_index += 1

            level = len(match.group(1))
            heading = match.group(2).strip()

            heading_stack = heading_stack[:level - 1]
            heading_stack.append(heading)

            current_heading = " > ".join(heading_stack)
            current_lines = []

        else:
            current_lines.append(line)

    remaining = "\n".join(current_lines).strip()

    if remaining:
        sections.append({
            "section": current_heading,
            "section_index": section_index,
            "text": remaining
        })

    return sections


def split_into_blocks(text: str) -> List[str]:
    """Separate paragraphs, lists and tables into blocks."""

    lines = text.splitlines()

    blocks = []
    current = []
    current_type = None

    def flush():
        nonlocal current, current_type

        if current:
            block = "\n".join(current).strip()

            if block:
                blocks.append(block)

        current = []
        current_type = None

    for line in lines:

        stripped = line.strip()

        if not stripped:
            flush()
            continue

        if stripped.startswith("|"):
            line_type = "table"

        elif re.match(r"^([-*+]|\d+\.)\s+", stripped):
            line_type = "list"

        else:
            line_type = "paragraph"

        if current_type and current_type != line_type:
            flush()

        current_type = line_type
        current.append(line)

    flush()

    return blocks


def split_text_by_tokens(
    text: str,
    tokenizer,
    max_tokens: int
) -> List[str]:
    """Split an oversized block into token windows."""

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    if len(token_ids) <= max_tokens:
        return [text]

    pieces = []

    for start in range(0, len(token_ids), max_tokens):

        window = token_ids[start:start + max_tokens]

        piece = tokenizer.decode(
            window,
            skip_special_tokens=True
        ).strip()

        if piece:
            pieces.append(piece)

    return pieces


def split_table(
    table_text: str,
    tokenizer,
    max_tokens: int
) -> List[str]:
    """Split a large Markdown table while repeating its header."""

    lines = table_text.splitlines()

    if len(lines) < 3:
        return split_text_by_tokens(
            table_text,
            tokenizer,
            max_tokens
        )

    header = lines[0]
    separator = lines[1]
    data_rows = lines[2:]

    if not separator.strip().startswith("|"):
        return split_text_by_tokens(
            table_text,
            tokenizer,
            max_tokens
        )

    chunks = []
    current_rows = []

    for row in data_rows:

        candidate = "\n".join(
            [header, separator] + current_rows + [row]
        )

        if (
            count_tokens(candidate, tokenizer) > max_tokens
            and current_rows
        ):
            chunks.append(
                "\n".join(
                    [header, separator] + current_rows
                )
            )

            current_rows = [row]

        else:
            current_rows.append(row)

    if current_rows:
        chunks.append(
            "\n".join(
                [header, separator] + current_rows
            )
        )

    final_chunks = []

    for chunk in chunks:

        if count_tokens(chunk, tokenizer) <= max_tokens:
            final_chunks.append(chunk)

        else:
            final_chunks.extend(
                split_text_by_tokens(
                    chunk,
                    tokenizer,
                    max_tokens
                )
            )

    return final_chunks


def infer_category(document_name: str, text: str) -> str:

    combined = (
        document_name + " " + text[:500]
    ).lower()

    categories = {
        "Acceptable Use": [
            "acceptable use"
        ],
        "AI Usage": [
            "ai acceptable",
            "artificial intelligence",
            "ai usage"
        ],
        "Device Management": [
            "byod",
            "device management"
        ],
        "Incident Response": [
            "incident response",
            "security incident"
        ],
        "Remote Work": [
            "remote work",
            "work from home"
        ],
        "IT Offboarding": [
            "offboarding"
        ],
        "IT Onboarding": [
            "onboarding"
        ],
        "Identity and Access": [
            "mfa",
            "password",
            "identity",
            "access"
        ]
    }

    for category, keywords in categories.items():

        if any(keyword in combined for keyword in keywords):
            return category

    return "General IT"


def get_content_types(text: str) -> List[str]:

    types = []

    if re.search(r"(?m)^\s*\|", text):
        types.append("table")

    if re.search(r"(?m)^\s*[-*+]\s+", text):
        types.append("list")

    if re.search(r"(?m)^\s*[-*+]\s+\[[ xX]\]", text):
        types.append("checklist")

    if not types:
        types.append("text")

    return types


def create_chunks(
    file_path: Path,
    tokenizer,
    chunk_size: int = 220,
    chunk_overlap: int = 40
) -> List[Dict]:

    text = file_path.read_text(
        encoding="utf-8"
    ).strip()

    document_name = file_path.stem
    document_id = document_name.upper()

    category = infer_category(
        document_name,
        text
    )

    sections = parse_document_sections(text)

    chunks = []
    chunk_index = 0

    # Reserve space for overlap so final chunks stay within chunk_size.
    core_size = chunk_size - chunk_overlap

    for section in sections:

        blocks = split_into_blocks(section["text"])

        prepared_blocks = []

        for block in blocks:

            if count_tokens(block, tokenizer) <= core_size:
                prepared_blocks.append(block)

            elif block.lstrip().startswith("|"):

                prepared_blocks.extend(
                    split_table(
                        block,
                        tokenizer,
                        core_size
                    )
                )

            else:

                prepared_blocks.extend(
                    split_text_by_tokens(
                        block,
                        tokenizer,
                        core_size
                    )
                )

        section_chunks = []
        current_text = ""

        for block in prepared_blocks:

            candidate = (
                current_text + "\n\n" + block
                if current_text
                else block
            )

            if count_tokens(candidate, tokenizer) <= core_size:
                current_text = candidate

            else:

                if current_text:
                    section_chunks.append(current_text)

                current_text = block

        if current_text:
            section_chunks.append(current_text)

        # Add overlap from the previous chunk in the same section.
        for i, core_text in enumerate(section_chunks):

            final_text = core_text

            if i > 0 and chunk_overlap > 0:

                previous_tokens = tokenizer.encode(
                    section_chunks[i - 1],
                    add_special_tokens=False
                )

                overlap_ids = previous_tokens[-chunk_overlap:]

                overlap_text = tokenizer.decode(
                    overlap_ids,
                    skip_special_tokens=True
                ).strip()

                final_text = (
                    overlap_text + "\n\n" + core_text
                )

            placeholder_matches = PLACEHOLDER_PATTERN.findall(
                final_text
            )

            chunks.append({
                "chunk_id": f"{document_id}_CH{chunk_index:04d}",
                "document_id": document_id,
                "document_name": document_name,
                "category": category,
                "section": section["section"],
                "section_index": section["section_index"],
                "chunk_index": chunk_index,
                "version": "1.0",
                "content_types": get_content_types(final_text),
                "has_placeholder": bool(placeholder_matches),
                "placeholder_count": len(placeholder_matches),
                "token_count": count_tokens(final_text, tokenizer),
                "character_count": len(final_text),
                "text": final_text
            })

            chunk_index += 1

    return chunks