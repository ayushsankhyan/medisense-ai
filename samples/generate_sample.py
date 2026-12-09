"""Regenerate the bundled synthetic report PDF (requires PyMuPDF)."""

from pathlib import Path

import pymupdf

document = pymupdf.open()
page = document.new_page(width=612, height=792)
page.insert_textbox(
    pymupdf.Rect(54, 54, 558, 740),
    "SYNTHETIC TRAINING DOCUMENT — NOT A REAL MEDICAL RECORD\n\n"
    "Example Laboratory Report\n"
    "Patient: Sample Patient\n"
    "Collection date: 2026-05-18\n\n"
    "COMPLETE BLOOD COUNT\n"
    "Hemoglobin: 13.8 g/dL (reference interval 12.0–16.0 g/dL)\n"
    "White blood cells: 6.2 x10^9/L (reference interval 4.0–11.0 x10^9/L)\n"
    "Platelets: 250 x10^9/L (reference interval 150–400 x10^9/L)\n\n"
    "Notes: These fictional values are provided only to test document upload, "
    "page extraction, summary, and evidence citations. They do not describe a real person.",
    fontsize=12,
    lineheight=1.5,
)
document.save(Path(__file__).with_name("synthetic_lab_report.pdf"))
document.close()
