# QRForge

A free, open-source, offline desktop and client-side web QR code generator built with **Python (PyQt6, qrcode, Pillow)** and **HTML / CSS / JavaScript / jQuery**. Create crisp, high-resolution QR codes with live previews, custom dimensions, and instant export to **PNG**, **JPG**, or **WEBP**.

- **Live Web App**: [qrforge-zeta.vercel.app](https://qrforge-zeta.vercel.app/)

<p align="center">
  <img width="1180" height="688" alt="QRForge - Free Open-Source Offline QR Code Generator" src="https://github.com/user-attachments/assets/5f5ded68-1b12-404d-8c1b-b71148fdf4fe" />
</p>

---

## Features

- **6 QR Code Types**:
  - **URL**: Validates web links and automatically prepends `https://` when omitted.
  - **Contact (vCard 3.0)**: Supports First name (required), Last name, Prefix, Organization, Job title, Email, Phone, Mobile phone, Fax, Street, City, Region, Postcode, Country, and multiple dynamic URL/Website/Social entries (`+ Add URL`), with a live contact badge preview.
  - **Social**: Quick platform presets for Facebook, YouTube, Instagram, WhatsApp, X (Twitter), LinkedIn, Snapchat, TikTok, and Spotify (accepts either full URLs or handles).
  - **Plain Text**: Multi-line text editor with live character count.
  - **Phone**: Encodes direct-dial `tel:` QR codes with international format support.
  - **Custom**: Supports raw custom strings/URIs as well as structured templates for **Wi-Fi**, **Email (`mailto:`)**, **SMS (`SMSTO:`)**, and **Geo Coordinates (`geo:`)**.
- **Customization & Export**:
  - Live QR code preview that updates as you type.
  - Preset resolutions (`256×256`, `512×512`, `1024×1024`, `2048×2048` px) or any custom size from `128` to `4096` px.
  - Output formats: **PNG** (`.png`), **JPG** (`.jpg`), and **WEBP** (`.webp`).
  - Custom foreground/background colors, quiet-zone margin (`0`–`12` modules), and Reed-Solomon error correction levels (`L`, `M`, `Q`, `H`).
  - Saves to the `Output/` folder by default with custom file names, auto-name suggestions, and collision-safe auto-numbering (with optional overwrite).

---

## Prerequisites

- **Python** `3.10` or higher
- Dependencies listed in `requirements.txt`:
  - `PyQt6>=6.5.0`
  - `qrcode>=7.4`
  - `Pillow>=10.0.0`

---

## Setup & Installation

1. **Clone or open the repository**:

   ```bash
   git clone https://github.com/Deadpool2000/QRForge.git
   cd QRForge
   ```

2. **Create and activate a virtual environment** (recommended):

   On Linux / macOS:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies from `requirements.txt`**:

   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

Launch the GUI application with:

```bash
python3 main.py
```

Alternatively, run it as a Python module:

```bash
PYTHONPATH=src python3 -m qr_generator
```

*(On Windows PowerShell, use `$env:PYTHONPATH="src"; python -m qr_generator`.)*

---

## Usage

1. Select a QR category from the top bar (**URL**, **Contact**, **Social**, **Plain Text**, **Phone**, or **Custom**).
2. Fill in the content fields and check the live preview on the right.
3. Choose your desired **Size Preset** or enter a **Custom Size (px)**, select **Image Format** (`PNG`, `JPG`, or `WEBP`), and optionally adjust **Error Correction**, **QR Color**, **Background**, or **Margin**.
4. Enter a **Custom File Name** (or click **Auto** to generate one from the content).
5. Click **Generate & Save QR Code**. The image is saved inside the `Output/` folder (or a custom folder selected via **Browse**).

---

## Running Tests

Run the unit and offscreen PyQt6 UI test suite:

```bash
PYTHONPATH=src QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
```

---

## Web Version (HTML / CSS / JS / jQuery)

QRForge includes a full-featured, **100% client-side web version** ([qrforge-zeta.vercel.app](https://qrforge-zeta.vercel.app/)) with the same UI, payload validation, and customization options:

- **Zero Backend & 100% Offline-Ready**: All QR generation runs locally in your browser via HTML5 `<canvas>` with nearest-neighbor pixel scaling (`128`–`4096` px). Both **jQuery (`3.7.1`)** and **qrcode-generator (`2.0.4`)** are bundled locally in `web/vendor/`, so you can open `index.html` directly from anywhere without internet access.
- **Export & Clipboard**: Download QR images directly in **PNG**, **JPG**, or **WEBP**, or click **Copy** to copy the rendered QR image to your clipboard.
- **Responsive Mobile & Tablet UI**: Adapts cleanly to tablets and smartphones with sticky swipeable category tabs, touch-friendly controls, and quick **Preview QR** / **Edit Form** jump buttons.
- **SEO & AI/LLM Ready**: Configured with canonical/OG/Twitter meta tags, `Schema.org` JSON-LD (`WebApplication` + `FAQPage`), `robots.txt`, `sitemap.xml`, and `llms.txt`.
- **Web Files**:
  - `index.html` — Main entry point (can be opened directly in any browser or hosted statically)
  - `web/styles.css` — Desktop, tablet, and mobile responsive stylesheet
  - `web/payloads.js` — Client-side payload builders & validation for all 6 QR types
  - `web/qr.js` — Nearest-neighbor `<canvas>` QR renderer, file download, and clipboard copy
  - `web/app.js` — jQuery UI controller
  - `web/vendor/` — Local `jquery-3.7.1.min.js` and `qrcode.min.js`
- **Deploy on Vercel**:
  - `vercel.json` is included (`"framework": null`, `"buildCommand": ""`, `"outputDirectory": "."`).
  - If importing in the Vercel dashboard alongside `requirements.txt`, select **Application Preset: Other** with empty Build/Install commands so Vercel serves `index.html` as a static site.

---

## Author

- **GitHub**: [github.com/Deadpool2000](https://github.com/Deadpool2000)
