#!/usr/bin/env python3
"""
assemble_email.py — Assembles a CoPlaPay cold email body from templates.

Usage:
    python3 assemble_email.py --salutation "Sehr geehrtes Team von lilin ag" --lang de --out /path/to/output.html
    python3 assemble_email.py --salutation "Dear Mr. Wenders" --lang en --out /path/to/output.html

The script reads all template files verbatim and does NOT modify them.
The only transformation applied is:
  - Stripping the <!DOCTYPE>/<html>/<head>/<body> wrapper from the how-it-works
    file before embedding it (necessary for valid email HTML; the file itself
    is never written to).
  - Converting Markdown **bold** and [link](url) syntax to HTML.
  - Converting newlines to <br> in text-only sections (not inside HTML blocks).
"""

import re
import sys
import argparse
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent / "example-skill" / "templates"


def load(filename: str) -> str:
    path = TEMPLATES_DIR / filename
    return path.read_text(encoding="utf-8")


def inline_and_extract_body(html: str) -> str:
    """Inline all CSS from <style> blocks into element style attributes,
    then return only the <body> content.

    Gmail strips <style> tags from email bodies, so we must inline first.
    The file on disk is never modified — this only transforms the in-memory string.
    """
    from premailer import transform
    # transform() inlines <style> rules into style="" attributes.
    # disable_link_tags=True prevents fetching external CSS (e.g. Google Fonts).
    inlined = transform(html, remove_classes=False, allow_network=False)
    # Extract just the body content
    body_match = re.search(r"(?si)<body[^>]*>(.*?)</body>", inlined)
    return body_match.group(1) if body_match else inlined


def md_to_html(text: str) -> str:
    """Convert **bold** and [label](url) Markdown to HTML."""
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def newlines_to_br(text: str, html_tokens: list[str]) -> str:
    """Replace \\n with <br> only in non-HTML sections."""
    # Split on HTML token placeholders so we don't touch HTML blocks
    pattern = "(" + "|".join(re.escape(t) for t in html_tokens) + ")"
    parts = re.split(pattern, text)
    result = []
    for part in parts:
        if part in html_tokens:
            result.append(part)
        else:
            result.append(part.replace("\n", "<br>\n"))
    return "".join(result)


def assemble(salutation: str, lang: str) -> tuple[str, str]:
    """Returns (subject, html_body)."""
    if lang == "de":
        template_file = "cold-email-template-de.md"
        slide_file = "coplapay_sme_slide-de.html"
        how_file = "how-it-works-email-de.html"
    elif lang == "en":
        template_file = "cold-email-template-en.md"
        slide_file = "coplapay_sme_slide-en.html"
        how_file = "how-it-works-email-en.html"
    else:
        raise ValueError(f"Unknown language: {lang!r}. Use 'de' or 'en'.")

    # Read all files verbatim — no modifications to the files themselves
    template = load(template_file)
    slide    = load(slide_file)
    how      = load(how_file)
    sig      = load("signature.html")

    # Unique sentinel tokens so we can split on them later
    SLIDE_TOKEN = "___COPLA_SLIDE___"
    HOW_TOKEN   = "___COPLA_HOW___"
    SIG_TOKEN   = "___COPLA_SIG___"
    HTML_TOKENS = [SLIDE_TOKEN, HOW_TOKEN, SIG_TOKEN]

    # Replace placeholders with sentinel tokens
    body = template
    body = body.replace("{{salutation}}", salutation)
    body = body.replace("{{coplapay_sme_slide}}", SLIDE_TOKEN)
    body = body.replace("{{coplapay_how_it_works}}", HOW_TOKEN)
    body = body.replace("{{Default_signature_from_my_email_client}}", SIG_TOKEN)

    # Extract subject from first line ("Subject: ..."), then drop it + blank line
    lines = body.split("\n")
    first_line = lines[0].strip()
    if first_line.lower().startswith("subject:"):
        email_subject = first_line[len("subject:"):].strip()
    else:
        raise ValueError(f"Expected 'Subject:' on first line of template, got: {first_line!r}")
    body = "\n".join(lines[2:])

    # Convert Markdown formatting in text sections only
    body = md_to_html(body)

    # Convert newlines → <br> in text sections only (not inside HTML blocks)
    body = newlines_to_br(body, HTML_TOKENS)

    # Inline CSS and extract body from how-it-works before embedding
    # (the file on disk is never modified)
    how_inner = inline_and_extract_body(how)

    # Substitute sentinel tokens with actual HTML content
    body = body.replace(SLIDE_TOKEN, slide)
    body = body.replace(HOW_TOKEN, how_inner)
    body = body.replace(SIG_TOKEN, sig)

    return email_subject, body


def main():
    parser = argparse.ArgumentParser(description="Assemble a CoPlaPay cold email body.")
    parser.add_argument("--salutation", required=True,
                        help='E.g. "Sehr geehrtes Team von lilin ag"')
    parser.add_argument("--lang", required=True, choices=["de", "en"],
                        help="Language: de or en")
    parser.add_argument("--out", required=True,
                        help="Output .html file path")
    args = parser.parse_args()

    email_subject, body = assemble(args.salutation, args.lang)
    out_path = Path(args.out)
    out_path.write_text(body, encoding="utf-8")

    print(f"Subject : {email_subject}")
    print(f"Body    : {out_path} ({len(body):,} chars)")
    print("Done.")


if __name__ == "__main__":
    main()
