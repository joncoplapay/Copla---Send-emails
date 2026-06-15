---
name: send-copla-cold-emails-potential-clients
description: Use this skill whenever the user wants to compose a cold email to a potential client and save it to the email tool's drafts folder rather than sending it directly. Trigger on phrases like "reach out to [company]", "send a cold email to the companies from rows [x to y] in [file]", "send a cold email to the company from row [x] in [file]", or even when the user simply references row numbers from a prospects file (e.g., "rows 5-10 in leads.xlsx"). Also trigger when the user provides a recipient's email, name, and gender directly (e.g., "send a cold email to maria@example.com, her name is Maria Müller, she's female, in English"). Do NOT use for replies, follow-ups within an existing thread, status updates, or emails to clients the user already works with. Do NOT make up the email content, a template is provided, just fill the indicated placeholders.
---

# Send cold emails to potential clients
This skill captures the standard workflow for creating email drafts and keeping them in the email tool's drafts folder.

## When to use this skill
Trigger this skill when the user wants to compose a cold email to a potential client. Common phrasing:
- "reach out to [company]"
- "send a cold email to the companies from rows [x to y] in [file]"
- "send a cold email to the company in row [x] in [file]"
- The user simply references row numbers from a prospects file
- "send a cold email to [email], name is [name], gender is [male/female/neutral], language [english/german]"

## Workflow

There are two modes depending on how the user provides input:

---

### Mode A — Excel lookup (original mode)

Use this when the user references rows from the prospects file.

#### Step 1. Look up company name and contact email from the website
- The user will specify which rows of `dictionary_architects_data_profiles.xlsx` to process — either a single row ("row 7") or a range ("rows 5–10"). Row numbers refer to the actual Excel row numbers shown in the spreadsheet; row 1 is headers, so the first prospect is row 2.

- For every row (= company website URL):
  1. Read the website URL from column B ("website").
  2. Run a web search for that domain (e.g., search "hsb-architekten.ch Kontakt Impressum"). The results usually contain both the official company name and a contact email directly in the snippets — this is the fastest and most reliable source.
  The contact email's domain must match the website domain from column B. If a search returns a similarly-named firm on a different domain, discard it and search again — do not use an email from a domain that doesn't match.
  3. Determine the official company name from the search results, a page title, or a branded heading (e.g., "<Company> Architekten").
  4. Find a contact email. If the search snippets didn't already give one, open the site, start with the Impressum page (Swiss sites must publish contact info there), then Kontakt/Contact, then About/Team. Searching for the domain first is what makes those pages openable.
  5. If no email or company name can be found after the search and those pages, do NOT invent one. Skip the row and add the company to the "no email found" list to report at the end.

#### Step 2. Draft email using the template
- Language is always German in this mode.
- Use the template in `templates/cold-email-template-de.md`.
- Replace the placeholders:
  - {{salutation}}: use "Sehr geehrtes Team von [company name]"
  - {{coplapay_sme_slide}}: insert contents of `templates/coplapay_sme_slide-de.html` verbatim
  - {{coplapay_how_it_works}}: insert contents of `templates/how-it-works-email-de.html` verbatim
  - {{Default_signature_from_my_email_client}}: insert contents of `templates/signature.html` verbatim

#### Step 3. Create the draft in the email tool
- Use the email address fetched in step 1.
- Place the draft in Gmail's drafts folder using the Gmail connector.
- BCC: pablo@coplapay.com, christian@coplapay.com

#### Step 4. Report back
Report what happened: "Created N drafts for rows X–Y. Skipped M rows because no email could be found: [list of companies]."

---

### Mode B — Direct input mode

Use this when the user provides the recipient's email address, name, and gender directly.

#### Step 1. Collect inputs
The user must provide:
- **Email**: recipient's email address
- **Name**: recipient's full name (used to derive last name for salutation)
- **Gender**: `male`, `female`, or `neutral`
- **Language**: `german` or `english`

If any of these are missing, ask the user before proceeding.

#### Step 2. Determine the salutation
Use the last word of the provided name as the last name.

| Gender | German | English |
|---|---|---|
| male | Sehr geehrter Herr [Last name] | Dear Mr. [Last name] |
| female | Sehr geehrte Frau [Last name] | Dear Ms. [Last name] |
| neutral | Guten Tag [Full name] | Dear [Full name] |

#### Step 3. Draft email using the template
- If language is **German**: use `templates/cold-email-template-de.md`
- If language is **English**: use `templates/cold-email-template-en.md`

Replace the placeholders:
- {{salutation}}: use the salutation determined in step 2
- {{coplapay_sme_slide}}: 
  - If language is **German**: insert contents of `templates/coplapay_sme_slide-de.html` verbatim
  - If languate is **English**: insert contents of `templates/coplapay_sme_slide-en.html` verbatim
- {{coplapay_how_it_works}}: 
  - If language is **German**: insert contents of `templates/how-it-works-email-de.html` verbatim
  - If languate is **English**: insert contents of `templates/how-it-works-email-en.html` verbatim
- {{Default_signature_from_my_email_client}}: insert contents of `templates/signature.html` verbatim

#### Step 4. Create the draft in the email tool
- Use the email address provided by the user.
- Place the draft in Gmail's drafts folder using the Gmail connector.
- BCC: pablo@coplapay.com, christian@coplapay.com, jon@coplapay.com

#### Step 5. Report back
Confirm: "Draft created for [name] ([email]) in [language]."

---

## Rules
- Do not translate or rewrite template content — only fill placeholders
- Do not use previous versions of this skill or any other file (templates, etc...). Always load the current version of all files
- Do not invent email addresses, company names, or email content
- Always use the email connector, Don't fall back to another method to create the email draft
- Copy the content of the html files without modifying it
- Always create a draft, never send directly
- The Gmail draft must use an HTML body (not plain text) so formatting renders correctly

## Bundled resources
- `templates/cold-email-template-de.md` — German email template
- `templates/cold-email-template-en.md` — English email template
- `templates/how-it-works-email-de.html` — "How it works" section in German
- `templates/how-it-works-email-en.html` — "How it works" section in English
- `templates/signature.html` — HTML Gmail signature
- `templates/coplapay_sme_slide-de.html` — HTML sales slide in german
- `templates/coplapay_sme_slide-en.html` - HTML sales slide in english
- `dictionary_architects_data_profiles.xlsx` — prospect URLs (Mode A only)