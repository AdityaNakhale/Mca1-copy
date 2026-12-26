# -*- coding: utf-8 -*-
"""
Universal Duplex Front/Back Card Imposer — Works with ANY PDF file!

Pairs every consecutive page front-to-back so when printed double-sided and cut out:
  Page 2 prints on the exact BACK of Page 1
  Page 4 prints on the exact BACK of Page 3
  Page 6 prints on the exact BACK of Page 5 ... and so on!

Supports ANY count from 1 to 12 cards per sheet side on A4 Landscape (plus Portrait 1-up).
Handles ANY page count (even or odd — automatically pads 1 blank page if odd).

Ways to run:
  1. Interactive File Picker (double-click or no arguments):
       python make_duplex_cards.py
     -> Opens a Windows dialog to pick ANY PDF file, then asks cards per side (1-12).

  2. Command Line (pick any PDF + count 1-12):
       python make_duplex_cards.py "C:\\path\\to\\file.pdf" 6
       python make_duplex_cards.py "C:\\path\\to\\file.pdf" 9
       python make_duplex_cards.py "C:\\path\\to\\file.pdf" 10

  3. Command Line (custom COLS ROWS [PER_SIDE]):
       python make_duplex_cards.py "C:\\path\\to\\file.pdf" 3 2 5

  Optional flag:
       --trim    Trims 24pt left/right & 12pt top/bottom whitespace (good for wide-margin docs)
       --qmode   Special pairing for MCA 48p sheet: (Q1,Q2)..(Q45,Q46) then (Cover, Cheat Sheet)

Print the generated PDF with:
  - Orientation: Landscape  (Portrait for 1-up)
  - Scale: 100% / Actual Size  |  Pages per sheet: 1
  - Double-sided: Flip on SHORT edge (Landscape)  |  Flip on LONG edge (Portrait)
"""

import io
import os
import sys
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
from pypdf.generic import RectangleObject, NameObject, ContentStream

# A4 page dimensions in points
PORT_W = 595.28
PORT_H = 841.89
LAND_W = 841.89
LAND_H = 595.28

# Best upright A4 Landscape (cols, rows) grid for every count 1..12 per side
BEST_GRID_LAND = {
    1:  (1, 1),  # 1x1
    2:  (2, 1),  # 2x1
    3:  (3, 1),  # 3x1
    4:  (2, 2),  # 2x2
    5:  (5, 1),  # 5x1 (or custom: 3 2 5)
    6:  (3, 2),  # 3x2
    7:  (4, 2),  # 4x2 (7 cards, 1 blank)
    8:  (4, 2),  # 4x2
    9:  (3, 3),  # 3x3
    10: (5, 2),  # 5x2
    11: (6, 2),  # 6x2 (11 cards, 1 blank)
    12: (6, 2),  # 6x2
}

# Best upright A4 Portrait (cols, rows) grid for every count 1..12 per side
# (chosen mathematically to maximize card text size!)
BEST_GRID_PORT = {
    1:  (1, 1),  # 1x1
    2:  (1, 2),  # 1x2
    3:  (2, 2),  # 2x2 (50% bigger than 1x3; 1 blank slot)
    4:  (2, 2),  # 2x2 (exact A4 ratio!)
    5:  (2, 3),  # 2x3 (1 blank slot)
    6:  (2, 3),  # 2x3
    7:  (3, 3),  # 3x3 (31% bigger than 2x4; 2 blank slots)
    8:  (3, 3),  # 3x3 (1 blank slot)
    9:  (3, 3),  # 3x3 (exact A4 ratio!)
    10: (3, 4),  # 3x4 (2 blank slots)
    11: (3, 4),  # 3x4 (1 blank slot)
    12: (3, 4),  # 3x4
}


def build_pairs(total_pages: int, qmode: bool = False) -> list:
    """
    Build list of (front_idx, back_idx) 0-based page pairs.
    back_idx = None means a clean blank back page (when total_pages is odd).
    """
    if qmode and total_pages == 48:
        # Special pairing: (Q1, Q2) .. (Q45, Q46), then (Cover, Back Cheat Sheet)
        pairs = [(q, q + 1) for q in range(1, 47, 2)]
        pairs.append((0, 47))
        return pairs

    pairs = []
    for i in range(0, total_pages, 2):
        back = i + 1 if (i + 1) < total_pages else None
        pairs.append((i, back))
    return pairs


def make_cut_overlay(sheet_w: float, sheet_h: float, cell_boxes: list, col_guides: list, row_guides: list) -> PageObject:
    """Draw thin subtle frame borders and dashed cut lines symmetrically for front & back."""
    cmds = ["q", "0.35 w", "0.45 G"]
    for (x, y, w, h) in cell_boxes:
        cmds.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")
    cmds.append("0.3 w")
    cmds.append("0.65 G")
    cmds.append("[4 3] 0 d")
    for gx in col_guides:
        cmds.append(f"{gx:.2f} 6.00 m {gx:.2f} {sheet_h - 6.00:.2f} l S")
    for gy in row_guides:
        cmds.append(f"6.00 {gy:.2f} m {sheet_w - 6.00:.2f} {gy:.2f} l S")
    cmds.append("Q")

    overlay = PageObject.create_blank_page(width=sheet_w, height=sheet_h)
    cs = ContentStream(None, None)
    cs.set_data(("\n".join(cmds) + "\n").encode("ascii"))
    overlay[NameObject("/Contents")] = cs
    return overlay


def generate_1up_paired(src_bytes: bytes, pairs: list, out_path: str):
    """Standard sequential 1-per-side PDF ordered front, back, front, back..."""
    reader = PdfReader(io.BytesIO(src_bytes))
    writer = PdfWriter()
    ref_mb = reader.pages[0].mediabox
    for front_i, back_i in pairs:
        writer.add_page(reader.pages[front_i])
        if back_i is not None:
            writer.add_page(reader.pages[back_i])
        else:
            writer.add_blank_page(width=float(ref_mb.width), height=float(ref_mb.height))
    with open(out_path, "wb") as f:
        writer.write(f)
    print(f"Saved: {out_path}")
    print(f"  1/side | {len(writer.pages)} PDF pages = {len(writer.pages)//2} physical double-sided sheets")
    print("  Print: Portrait | Pages per sheet: 1 | Scale: 100% | Flip on LONG edge")


def generate_nup_duplex(
    src_bytes: bytes,
    pairs: list,
    cols: int,
    rows: int,
    out_path: str,
    per_side: int = None,
    trim_x: float = 0.0,
    trim_y: float = 0.0,
    orientation: str = "landscape",
):
    """
    Generate A4 Landscape OR Portrait PDF with COLS x ROWS layout (up to per_side cards per side).
    FRONT places pair fronts at (row, col); BACK mirrors horizontally to (row, cols - 1 - col).
    - Landscape + Flip on SHORT edge  -> exact front/back match!
    - Portrait  + Flip on LONG edge   -> exact front/back match!
    """
    if per_side is None:
        per_side = cols * rows
    assert 1 <= per_side <= cols * rows, "per_side must be between 1 and cols * rows"

    is_port = orientation.lower().startswith("p")
    sheet_w, sheet_h = (PORT_W, PORT_H) if is_port else (LAND_W, LAND_H)
    orient_label = "Portrait" if is_port else "Landscape"
    flip_label = "LONG edge" if is_port else "SHORT edge"

    outer_x = 12.0
    outer_y = 12.0
    gap_x = 6.0
    gap_y = 8.0

    cell_w = (sheet_w - 2 * outer_x - (cols - 1) * gap_x) / cols
    cell_h = (sheet_h - 2 * outer_y - (rows - 1) * gap_y) / rows

    col_guides = [outer_x + c * (cell_w + gap_x) - gap_x / 2.0 for c in range(1, cols)]
    row_guides = [sheet_h - outer_y - r * (cell_h + gap_y) + gap_y / 2.0 for r in range(1, rows)]

    writer = PdfWriter()
    layout_report = []

    for s_start in range(0, len(pairs), per_side):
        chunk = pairs[s_start:s_start + per_side]
        front_sheet = writer.add_blank_page(width=sheet_w, height=sheet_h)
        back_sheet = writer.add_blank_page(width=sheet_w, height=sheet_h)
        front_boxes = []
        back_boxes = []
        front_grid = [["" for _ in range(cols)] for _ in range(rows)]
        back_grid = [["" for _ in range(cols)] for _ in range(rows)]

        for local_idx, (f_idx, b_idx) in enumerate(chunk):
            r = local_idx // cols
            c_front = local_idx % cols
            c_back = cols - 1 - c_front  # exact horizontal mirror!

            for sheet, c_pos, src_idx, boxes, grid in [
                (front_sheet, c_front, f_idx, front_boxes, front_grid),
                (back_sheet,  c_back,  b_idx, back_boxes,  back_grid),
            ]:
                if src_idx is None:
                    grid[r][c_pos] = "BLANK"
                    continue

                src = PdfReader(io.BytesIO(src_bytes)).pages[src_idx]
                mb = src.mediabox
                tx = min(trim_x, float(mb.width) * 0.08)
                ty = min(trim_y, float(mb.height) * 0.05)
                crop_l = float(mb.left) + tx
                crop_b = float(mb.bottom) + ty
                crop_r = float(mb.right) - tx
                crop_t = float(mb.top) - ty
                eff_w = crop_r - crop_l
                eff_h = crop_t - crop_b

                scale = min(cell_w / eff_w, cell_h / eff_h)
                dw = eff_w * scale
                dh = eff_h * scale

                cx = outer_x + c_pos * (cell_w + gap_x) + (cell_w - dw) / 2.0
                cy = sheet_h - outer_y - (r + 1) * cell_h - r * gap_y + (cell_h - dh) / 2.0

                src.cropbox = RectangleObject((crop_l, crop_b, crop_r, crop_t))
                src.mediabox = RectangleObject((crop_l, crop_b, crop_r, crop_t))
                op = Transformation().translate(-crop_l, -crop_b).scale(scale, scale).translate(cx, cy)
                sheet.merge_transformed_page(src, op, expand=False)
                boxes.append((cx, cy, dw, dh))
                grid[r][c_pos] = f"P{src_idx + 1}"

        front_sheet.merge_page(make_cut_overlay(sheet_w, sheet_h, front_boxes, col_guides, row_guides))
        back_sheet.merge_page(make_cut_overlay(sheet_w, sheet_h, back_boxes, col_guides, row_guides))
        layout_report.append((front_grid, back_grid))

    with open(out_path, "wb") as f:
        writer.write(f)

    sheets_phys = len(writer.pages) // 2
    print(f"Saved: {out_path}")
    print(f"  {orient_label} | Grid: {cols}x{rows} ({per_side}/side) | {len(writer.pages)} PDF pages = {sheets_phys} physical A4 sheets")
    fg, bg = layout_report[0]
    print("  Sheet 1 FRONT:", fg)
    print("  Sheet 1 BACK :", bg)

    # Verify exact mirror pairing across every single sheet
    for s_idx, (fg, bg) in enumerate(layout_report, 1):
        for r in range(rows):
            for c in range(cols):
                fl = fg[r][c]
                bl = bg[r][cols - 1 - c]
                assert (fl == "") == (bl == ""), f"Sheet {s_idx} empty-slot mismatch at ({r},{c})"
    print(f"  Mirror alignment VERIFIED on all {len(layout_report)} physical sheets!")
    print(f"  Print: {orient_label} | Pages per sheet: 1 | Scale: 100% | Flip on {flip_label}")


def pick_pdf_dialog() -> str:
    """Open native Windows file picker to choose any PDF file."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title="Select a PDF file for Duplex Front/Back Cards",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
        )
        root.destroy()
        return path
    except Exception:
        return input("Enter full path to PDF file: ").strip().strip('"')


def main():
    raw_args = sys.argv[1:]
    do_trim = "--trim" in raw_args
    do_qmode = "--qmode" in raw_args
    force_port = "--portrait" in raw_args
    force_land = "--landscape" in raw_args
    args = [a for a in raw_args if not a.startswith("--")]

    orientation = "portrait" if force_port else ("landscape" if force_land else None)

    # Mode A: Interactive file picker (no CLI args)
    if not args:
        pdf_path = pick_pdf_dialog()
        if not pdf_path:
            print("No file selected. Exiting.")
            return
        if not os.path.isfile(pdf_path):
            print(f"File not found: {pdf_path}")
            return
        n_str = input("How many cards per sheet side? (1 to 12, default 6): ").strip() or "6"
        orient_ans = input("Orientation — (L)andscape or (P)ortrait? [default L]: ").strip().lower()
        orientation = "portrait" if orient_ans.startswith("p") else "landscape"
        args = [pdf_path, n_str]
        trim_ans = input("Trim wide blank margins slightly for bigger text? (y/N): ").strip().lower()
        if trim_ans == "y":
            do_trim = True

    # Mode B: Backward-compatible numeric-only arg (uses default MCA 48p PDF if present)
    if args[0].isdigit():
        default_pdf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MCA_Python_Exam_Answer_Sheet_48p.pdf")
        if not os.path.isfile(default_pdf):
            print("Default PDF not found. Pass a PDF path first!")
            return
        pdf_path = default_pdf
        grid_args = [int(x) for x in args]
        do_trim = True
        do_qmode = True
    else:
        pdf_path = args[0].strip('"')
        if not os.path.isfile(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        if len(args) == 1:
            n_str = input("How many cards per sheet side? (1 to 12, default 6): ").strip() or "6"
            grid_args = [int(n_str)]
            if orientation is None:
                orient_ans = input("Orientation — (L)andscape or (P)ortrait? [default L]: ").strip().lower()
                orientation = "portrait" if orient_ans.startswith("p") else "landscape"
        else:
            grid_args = [int(x) for x in args[1:]]

    if orientation is None:
        orientation = "portrait" if (len(grid_args) == 1 and grid_args[0] == 1) else "landscape"

    with open(pdf_path, "rb") as f:
        src_bytes = f.read()

    total_pages = len(PdfReader(io.BytesIO(src_bytes)).pages)
    if total_pages == 0:
        raise ValueError("Selected PDF has 0 pages!")
    print(f"Input PDF: {pdf_path} ({total_pages} pages)")

    if os.path.basename(pdf_path) == "MCA_Python_Exam_Answer_Sheet_48p.pdf" and "--notrim" not in raw_args:
        do_qmode = True
        do_trim = True

    pairs = build_pairs(total_pages, qmode=do_qmode)
    stem, _ = os.path.splitext(pdf_path)
    tx, ty = (24.0, 12.0) if do_trim else (0.0, 0.0)
    orient_tag = "Portrait" if orientation == "portrait" else "Landscape"
    grid_map = BEST_GRID_PORT if orientation == "portrait" else BEST_GRID_LAND

    if len(grid_args) == 1:
        n = grid_args[0]
        if n == 1:
            generate_1up_paired(src_bytes, pairs, f"{stem}_1perSide_Portrait.pdf")
            return
        if n not in grid_map:
            raise ValueError("Please choose a number from 1 to 12, or pass COLS ROWS [PER_SIDE].")
        cols, rows = grid_map[n]
        out_path = f"{stem}_{n}perSide_{orient_tag}.pdf"
        generate_nup_duplex(src_bytes, pairs, cols, rows, out_path, per_side=n, trim_x=tx, trim_y=ty, orientation=orientation)
    elif len(grid_args) in (2, 3):
        cols, rows = grid_args[0], grid_args[1]
        per_side = grid_args[2] if len(grid_args) == 3 else cols * rows
        out_path = f"{stem}_{per_side}perSide_{cols}x{rows}_{orient_tag}.pdf"
        generate_nup_duplex(src_bytes, pairs, cols, rows, out_path, per_side=per_side, trim_x=tx, trim_y=ty, orientation=orientation)
    else:
        raise ValueError("Usage: python make_duplex_cards.py [PDF_PATH] [1-12 | COLS ROWS [PER_SIDE]] [--portrait|--landscape]")


if __name__ == "__main__":
    main()
