# Anas Mohamed Farouk — PDF redesign

This repository includes an automated PDF redesign workflow using Anas's own logo and watermark.

## Required input files

Upload these two files to the repository (create the folders if needed):

- `source/answer-key.pdf` — the original answer key PDF.
- `assets/anas-logo.png` — Anas's supplied blue-and-silver logo image.

Then open **Actions → Build Anas Branded PDF → Run workflow**.

The workflow creates:

`output/Anas_Mohamed_Farouk_Answer_Key.pdf`

It also uploads the PDF as a downloadable Actions artifact and commits the generated PDF to the repository.

The redesign uses a fresh navy/blue/silver visual identity, a softened image watermark derived from the supplied logo, and sequential page numbering. Original answer text is extracted from the source PDF and flowed into the new layout.
