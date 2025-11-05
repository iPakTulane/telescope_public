# LexUz Content Detection Rules

**Purpose:**  
These guidelines define how to automatically distinguish between Lex.uz document pages that contain **embedded PDF text** and those that provide **plain HTML text**.  
They are intended for use by automated scrapers, parsers, or AI coding agents that process Lex.uz legislative content.

---

## 1. Overview

Lex.uz hosts legal documents in two distinct formats:

| Type | Description | Example |
|------|--------------|----------|
| **Plain HTML text** | The full text of the law is directly rendered as structured HTML elements. | [`https://lex.uz/docs/7788351`](https://lex.uz/docs/7788351) |
| **Embedded PDF text** | The law is displayed through an embedded PDF viewer; no textual HTML content is present. | [`https://lex.uz/docs/7804375`](https://lex.uz/docs/7804375) |

The distinction affects text extraction:  
- HTML documents can be parsed directly from the DOM.  
- PDF-based documents require downloading and parsing `/pdffile/{id}`.

---

## 2. Detection Algorithm

### Step 1 — Fetch the page HTML

Retrieve `https://lex.uz/docs/{document_id}` using a standard HTTP GET request **without following redirects yet**.

---

### Step 2 — Check for HTML text markers

Search the HTML source for **structural Lex.uz classes**.  
If *any* of the following appear, the document is **plain HTML**:

```html
<div class="ACT_TEXT lx_elem">
<div class="TEXT_HEADER_DEFAULT">
<div class="CLAUSE_DEFAULT">
```

These elements hold the law text, sections, and clause headers.

**Result:**  
✅ `is_html = true`  
❌ `is_pdf = false`

---

### Step 3 — Check for embedded PDF markers

If no `ACT_TEXT` or related HTML classes are found, look for **PDF embedding patterns**:

| Indicator | Example HTML snippet | Meaning |
|------------|---------------------|----------|
| `<embed src="/pdffile/{id}" ... type="application/pdf">` | `<embed src="/pdffile/7804375" class="pdfobject" type="application/pdf">` | Page renders PDF directly |
| `PDFObject.embed("/pdffile/{id}", "#pdfBody")` | JavaScript call in page source | Script injects embedded PDF |
| `<iframe src="/pdffile/{id}">` | (sometimes used for older documents) | PDF loaded in iframe |

If any of these are present → **embedded PDF**.

**Result:**  
✅ `is_pdf = true`  
❌ `is_html = false`

---

### Step 4 — Check for redirects to `/pdffile/{id}`

Some pages automatically redirect based on language or document type.  
If fetching `https://lex.uz/docs/{id}` returns an HTTP redirect to `/pdffile/{id}`, classify it as **PDF-only**.

Example:
```
GET /docs/7794313?lang=en  → 302 → /pdffile/7794313
```

---

## 3. Optional Validation (Content-Type Probe)

Perform a `HEAD` request to `/pdffile/{id}`.

If the response header includes:

```
Content-Type: application/pdf
```
then confirm that the document is **PDF-based**.

---

## 4. Summary of Detection Logic

| Condition | Type |
|------------|------|
| Contains `ACT_TEXT` or `TEXT_HEADER_DEFAULT` | **HTML text** |
| Contains `<embed>` or `<iframe>` with `/pdffile/{id}` | **Embedded PDF** |
| Redirects to `/pdffile/{id}` | **PDF-only document** |
| `HEAD` request → `Content-Type: application/pdf` | **Confirm PDF** |

---

## 5. Known Examples

| Document ID | Type | Description |
|--------------|------|--------------|
| `7788351` | HTML | Law text fully visible as HTML |
| `7794313` | Hybrid | HTML in Uzbek/Russian; PDF for English |
| `7804375` | Embedded PDF | Entire document served via PDF viewer |

---

## 6. Implementation Hint (Python)

```python
import requests

def detect_lexuz_content_type(doc_id):
    url = f"https://lex.uz/docs/{doc_id}"
    r = requests.get(url)
    html = r.text.lower()

    if any(x in html for x in ["act_text", "text_header_default", "clause_default"]):
        return "html"
    if any(x in html for x in ["pdfobject", "/pdffile/", "<embed", "<iframe"]):
        return "pdf"
    return "unknown"
```

---

## 7. Notes

- The same document ID may serve different formats depending on language selection.
- Always normalize to the Uzbek or Russian versions first for reliable HTML extraction.
- Some newly published decrees (e.g., presidential orders) are initially PDF-only and may later be converted to HTML.

---

**Last verified:** October 2025  
**Maintained by:** LexAI project — Legal Data Processing Team