# VioletClip — Violet Midnight Clipboard Shelf & Snippet Vault

A lightweight, 100% user-space Windows 11 clipboard shelf, rich-text hyperlink stripper, and snippet vault with its own original **Violet Midnight** pixel-art icons. It never modifies Windows system files, `System32`, or Start Menu system shortcuts, so it cannot trigger Windows Update or file-integrity errors.

## Quick Start
1. Extract `the project ZIP` to any normal folder (for example, `Documents\VioletClip`).
2. Double-click **`Launch-VioletClip.cmd`**. On first launch it automatically installs `PySide6` if needed, then starts cleanly with no console window.
3. Optional: Double-click **`Toggle-Startup.cmd`** to add or remove VioletClip from your Windows Startup folder.

## Features
- **Docked Right-Edge Live Drawer + Edge-Peek Auto-Slide:** Keep **`Pin`** checked to watch every copy appear live along the right edge of your screen, or uncheck **`Pin`** to collapse it to a slim glowing purple edge handle that slides out when your mouse touches the right screen edge.
- **Built-in Strip Hyperlinks (`No Links` toggle, ON by default):** Keeps rich-text formatting (bold, headings, italics, lists, tables) while cleanly removing clickable `<a href="...">` hyperlinks. Normal click/drag pastes Rich Text; **`Shift+Click`** (or the **Plain** button) pastes clean Plain Text.
- **Unified Drag-and-Drop Shelf:** Captures **Rich Text, Plain Text, Screenshots/Images, and Copied Files** (PDFs, ZIPs, images, scripts). Grab any card and drag it straight into Firefox, Word, OneNote, VS Code, Discord, or File Explorer.
- **Pinboards & Source-App Filter:** Organize clips into boards (`General`, `School`, `Code`, `Media`) and filter instantly by the source app you copied from (`Firefox`, `VS Code`, `File Explorer`, etc.).
- **Paste Queue (`Ctrl+Shift+Q`):** Enable **Queue**, copy multiple items in sequence, and press **`Ctrl+Shift+Q`** to paste them one-by-one in order.
- **Snippet Vault & Encrypted Private Vault:** Save reusable templates with `{{date}}`, `{{time}}`, `{{datetime}}`, and `{{clipboard}}` placeholders, and lock sensitive notes in the local PBKDF2-SHA256 encrypted **Private** tab.
- **Native Windows 11 Screenshot OCR:** Right-click any copied image → **Extract Text (Windows 11 OCR)** (uses Windows 11's built-in OCR engine—no Tesseract needed).
- **Multi-Item Merge & Cleaners:** `Ctrl+Click` multiple clips to merge them, or right-click to remove bare URLs, strip `utm_*` tracking parameters, format JSON, or change text case.

## Hotkeys
- `Ctrl + Shift + V` — Toggle Clipboard Shelf
- `Ctrl + Shift + S` — Open Snippet Vault
- `Ctrl + Shift + Q` — Paste next item in Paste Queue
- `Shift + Click` — Paste selected card as Plain Text
- `Esc` — Collapse to right-edge handle (when unpinned)

## Cloud Sync (GitHub & Base44)
VioletClip works 100% offline with its local SQLite database (`%LOCALAPPDATA%\VioletClip\violetclip.db`), and optionally syncs your **Snippets**, **Pinned Clips**, and **Smart Hyperlink Rules** via the **Sync** button (or Tray Menu -> *Cloud Sync*):

- **GitHub Sync (Secret Gist or Private Repo File):** Paste a GitHub Personal Access Token (`gist` scope for Secret Gist, or `repo` scope for a private repository file). Leave Gist ID blank on your first push to auto-create a private Secret Gist.
- **Base44 REST API Sync:** Use the project’s `optional-sync/functions/violetclipSync` function and snapshot entity, set `VIOLETCLIP_SYNC_KEY` in Base44 environment secrets, and enter the function URL + key in VioletClip's **Base44 API** tab.
- **Privacy Guarantee:** Your encrypted **Private Vault** and sync credentials are never included in cloud sync payloads.
