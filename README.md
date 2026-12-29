# Duplex Front/Back Card Imposer (`make_duplex_cards.py`)

Convert **any PDF** into a print-ready **double-sided card / mini-booklet PDF** where every consecutive page lands directly behind its pair when printed front-and-back and cut out:

- **Page 2** prints on the exact **back of Page 1**
- **Page 4** prints on the exact **back of Page 3**
- **Page 6** prints on the exact **back of Page 5**, and so on!

Unlike standard Word/PDF "Pages per sheet" printing (which lays out `1, 2, 3, 4` on the front and `5, 6, 7, 8` on the back), this script **horizontally mirrors every back sheet** so each card aligns squarely behind its front pair:

```text
Example — 6 cards per side (3 x 2 grid):

  FRONT (Side 1)                BACK (Side 2, mirrored)
  +------+------+------+        +------+------+------+
  |  Q1  |  Q3  |  Q5  |        |  Q6  |  Q4  |  Q2  |
  +------+------+------+        +------+------+------+
  |  Q7  |  Q9  |  Q11 |        |  Q12 |  Q10 |  Q8  |
  +------+------+------+        +------+------+------+
```

---

## Files in This Folder

| File | Description |
|---|---|
| `make_duplex_cards.py` | Universal duplex card generator (works with **any PDF**, any page count, `1–12` cards/side, **Landscape or Portrait**) |
| `MCA_Python_Exam_Answer_Sheet.docx` | Clean black-and-white 48-page Word answer sheet (Cover + Q1–Q46, 1 page each + Back Cheat Sheet) |
| `MCA_Python_Exam_Answer_Sheet_48p.pdf` | Full-size 48-page A4 Portrait reference PDF |
| `MCA_Python_Exam_Answer_Sheet_48p_8perSide_Portrait.pdf` | Example generated 8-cards-per-side Portrait duplex PDF |

---

## Requirements

- **Python 3.10+**
- **`pypdf`** (install once if missing):
  ```powershell
  pip install pypdf
  ```
- `tkinter` (included with standard Windows Python installations) for the file picker popup.

---

## Quick Start

### Option 1: Interactive File Picker (Easiest)

Run with **no arguments**:

```powershell
python make_duplex_cards.py
```

*(If `python` is not on your Windows PATH, use:)*

```powershell
& "C:\Users\Lenovo\AppData\Local\Programs\Python\Python312\python.exe" "c:\Users\Lenovo\Downloads\Mca1 copy\make_duplex_cards.py"
```

You will be prompted step by step:
1. **Select any PDF file** in the Windows file picker dialog.
2. **Cards per sheet side** (`1` to `12`, default `6`).
3. **Orientation** — `(L)andscape` or `(P)ortrait` (default `L`).
4. **Trim wide blank margins?** (`y/N`, default `N` — keep `N` for unknown PDFs so no text gets clipped).

The output PDF is saved **right next to your chosen PDF** as:
`<original_name>_<N>perSide_<Orientation>.pdf`

### Option 2: Command Line

```powershell
# Basic usage (auto-picks best grid for 1-12 cards per side)
python make_duplex_cards.py "C:\path\to\notes.pdf" 6
python make_duplex_cards.py "C:\path\to\notes.pdf" 9 --portrait
python make_duplex_cards.py "C:\path\to\notes.pdf" 10 --landscape

# Custom grid: COLS ROWS [PER_SIDE]
python make_duplex_cards.py "C:\path\to\notes.pdf" 3 2 5 --landscape

# Trim slight blank outer margins for larger text
python make_duplex_cards.py "C:\path\to\notes.pdf" 6 --trim
```

### Optional Flags

| Flag | Effect |
|---|---|
| `--landscape` | Output **A4 Landscape** (`297 × 210 mm`) — default for `2–12` |
| `--portrait` | Output **A4 Portrait** (`210 × 297 mm`) — default for `1` |
| `--trim` | Trims `24 pt` left/right and `12 pt` top/bottom blank margin for larger text |
| `--notrim` | Forces zero margin trimming (disables auto-trim on `MCA_Python_Exam_Answer_Sheet_48p.pdf`) |
| `--qmode` | Pairs 48-page MCA sheet as `(Q1, Q2) … (Q45, Q46)`, then `(Cover, Back Cheat Sheet)` |

---

## Grid Reference (`1` to `12` Cards per Side)

The script automatically selects the **largest upright grid** for your chosen orientation:

| Cards / Side | Pages / Physical Sheet | Landscape Grid | Portrait Grid | Physical A4 Sheets *(for 48 pages)* |
|---:|---:|---|---|---:|
| **`1`** | 2 | `1 × 1` | `1 × 1` | 24 sheets |
| **`2`** | 4 | `2 × 1` | `1 × 2` | 12 sheets |
| **`3`** | 6 | `3 × 1` | `2 × 2` *(1 blank)* | 8 sheets |
| **`4`** | 8 | `2 × 2` | `2 × 2` *(exact A4 ratio)* | 6 sheets |
| **`5`** | 10 | `5 × 1` *(or `3 2 5`)* | `2 × 3` *(1 blank)* | 5 sheets |
| **`6`** | 12 | `3 × 2` | `2 × 3` | 4 sheets |
| **`7`** | 14 | `4 × 2` *(1 blank)* | `3 × 3` *(2 blank)* | 4 sheets |
| **`8`** | 16 | `4 × 2` | `3 × 3` *(1 blank)* | 3 sheets |
| **`9`** | 18 | `3 × 3` | `3 × 3` *(exact A4 ratio)* | 3 sheets |
| **`10`** | 20 | `5 × 2` | `3 × 4` *(2 blank)* | 3 sheets |
| **`11`** | 22 | `6 × 2` *(1 blank)* | `3 × 4` *(1 blank)* | 3 sheets |
| **`12`** | 24 | `6 × 2` | `3 × 4` | 2 sheets |

---

## Exact Print Settings (Important!)

Always print the **generated** PDF with these exact settings so alignment stays spot-on:

1. **Pages per sheet:** **`1`** *(do NOT select 2/4/6/12 again — the PDF is already arranged and mirrored!)*
2. **Scale:** **`100%` / `Actual Size`** *(avoid "Fit to page" if possible so front and back stay identically centered)*.
3. **Orientation & Double-Sided Flip:**
   - **Landscape PDF:** Orientation **`Landscape`** → **Print on Both Sides → `Flip on Short Edge`**
   - **Portrait PDF:** Orientation **`Portrait`** → **Print on Both Sides → `Flip on Long Edge`**
4. **Cut along the light dashed lines** — each card now holds matching front/back pages.

> **Tip:** Before printing the full stack, print **just pages 1–2** of the generated PDF and hold the sheet up to a light to confirm your printer aligns front and back as expected.

---

## Troubleshooting

- **Odd number of pages in input PDF?** Handled automatically — a blank back page is added to the final card so alignment never breaks.
- **Text looks cut off near the edges?** Re-run **without `--trim`** (or with **`--notrim`**).
- **Back side is upside down?** You selected the opposite flip edge — switch between **Short Edge** (Landscape) and **Long Edge** (Portrait).
- **Script runs with `No module named 'pypdf'`?** Install it via `pip install pypdf` (or run with the Python binary that already has `pypdf` installed).

---

## Master Prompt (For Generating New Answer Sheets from Images)

Copy and paste this prompt anytime you upload exam question images for a new subject:

```text
I have uploaded images of exam questions for [SUBJECT NAME].
Follow this exact 3-step workflow:

STEP 1 — Word Document (.docx) in Simple Text Format
1. Transcribe every single question accurately in order (grouping by Unit and Topic).
2. Think like a strict university examiner:
   - Write complete, well-structured model answers with a short step-wise Marking Scheme.
   - Use **bold + single underline** for all important keywords, definitions, methods, operators, and exam terms.
   - Keep it in SIMPLE BLACK-AND-WHITE text format only (pure #000000 text, white background, thin black/gray borders for code, output, and tables — NO colors, NO highlights, NO background shading).
   - For coding questions, include verified executable code (test Python snippets with syntax/runtime checks) and accurate Sample Output.
   - Expand shorter 5-mark answers with Step-by-Step Algorithm/Logic, Dry Run/Table, Complexity, or Key Points so every page looks full and exam-ready.
3. Booklet Page Layout (A4, Mirror Margins + 0.15 in inner binding gutter for double-sided printing):
   - Page 1: Cover Page + Unit-wise Question & Marks Summary Table.
   - Pages 2 to N-1: Start EVERY question on its own fresh page. Dynamically auto-scale each question's font size and line/paragraph spacing so EVERY question (both 5-mark and 10-mark) fits on EXACTLY 1 full page filling ~92–95% top-to-bottom (no wasted blank space, zero spillover).
   - Last Page: One-Page Quick-Revision Cheat Sheet (back cover) so total pages is EVEN (ideally a multiple of 12/24 if close).
4. Keep strict ISO/IEC 29500 OOXML element ordering (so Microsoft Word opens cleanly with zero repair warnings). Verify zero stray markdown (** or `) tokens.

STEP 2 — Export & Verify via Real Microsoft Word
1. Open the .docx in Microsoft Word (or LibreOffice), update all PAGE/NUMPAGES fields, and verify the EXACT real page count matches the target (1 Cover + all Qs on 1 page each + 1 Back Cheat Sheet). Fix any page that spills even 1 line.
2. Re-save the clean .docx and export a full-size Reference PDF (_Np.pdf).

STEP 3 — Generate Duplex Front/Back Paired PDF (via make_duplex_cards.py)
1. Pair every question front-to-back so when printed double-sided and cut out:
   - Q2 prints on the exact BACK of Q1
   - Q4 prints on the exact BACK of Q3
   - Q6 prints on the exact BACK of Q5 ... and Back Cheat Sheet behind Cover.
2. Horizontally mirror the BACK side columns (Front [row, col] <-> Back [row, COLS - 1 - col]), adding thin frame borders and subtle dashed cut lines.
3. Verify safe margin trimming (zero text clipping against real PDF text bounding boxes) and mathematically assert every single front/back pair matches.
4. Generate [PAGES_PER_SIDE] cards per side in [LANDSCAPE / PORTRAIT] A4, and tell me the exact print settings:
   - Landscape -> Pages per sheet: 1 | Scale: 100% | Flip on SHORT edge
   - Portrait  -> Pages per sheet: 1 | Scale: 100% | Flip on LONG edge
```

### Quick Pick for `[PAGES_PER_SIDE]`
- **`6` per side (`3 × 2` Landscape / `2 × 3` Portrait)** — Recommended: **12 pages per physical sheet**, good balance of readability and paper savings.
- **`4` per side (`2 × 2`)** — Bigger, super comfortable pocket cards (**8 pages per sheet**).
- **`9` per side (`3 × 3` Portrait)** — Exact A4 ratio (**18 pages per sheet**, 3 sheets for 48 pages).
- **`12` per side (`6 × 2` Landscape / `3 × 4` Portrait)** — Ultra-compact (**24 pages per sheet**, just 2 sheets for 48 pages).
#   M c a 1 - c o p y  
 