# Balagondla Bhanu Prasad — Data Analyst Portfolio

A single-page static portfolio website for **Balagondla Bhanu Prasad**, an aspiring
Data Analyst. It presents his profile, experience, projects, skills, education,
and a contact form — with no backend, no build step, and no dependencies to install.

Live content is served from `index.html`; open it in a browser or serve the
folder with any static file server.

## Key Features

- **Hero section** — name, tagline, skill tags, and contact links, plus a profile
  photo (`profile-photo.png`, 1696×2528) with a text fallback if the image fails
  to load.
- **Animated stats** — counters for rows analyzed (100k+), records modeled in
  SQL (10k+), revenue identified in the Olist dashboard (13.59M), and the
  current internship year. Counters animate on scroll and render instantly
  when reduced motion is preferred.
- **Experience timeline** — Acaders Placement Internship (Data Analyst, Feb 2026).
- **Projects** — Sales Insights Analytics, Brazilian E-Commerce Sales Analysis
  (Olist, 100k+ orders), and a Smart Attendance System. Project links point to
  the GitHub profile, as no per-project repositories are linked in the source.
- **Skills orbit ring** — three rotating rings of 30 technologies (Python, SQL,
  Power BI, Tableau, MySQL, Excel, Pandas, NumPy, statistics, and more) with a
  plain-text legend below for screen readers and small screens.
- **Education** — B.E. in Artificial Intelligence (2022–2026, CGPA 7.5/10),
  Class 12th (69%), Class 10th (100%).
- **Contact form** — validates name, email, and message in the browser and opens
  the visitor's email app with a pre-filled message (`mailto:`). There is no
  server-side submission; messages are never stored by this site.
- **Accessibility** — skip-to-content link, visible keyboard focus styles,
  `prefers-reduced-motion` support (animations and reveal effects disabled),
  alt text on the profile photo, and semantic landmarks.

## Architecture & Visual Layout

```mermaid
flowchart LR
    A["index.html\n(Semantic Sections + Form)"] --> B["styles.css\n(Responsive Grid & Orbit Ring)"]
    A --> C["portfolio.js\n(IntersectionObserver + Validation)"]
    C --> D["Animated Counters & Reveals\n(prefers-reduced-motion aware)"]
    C --> E["Contact Form Gate\n(mailto: URI Builder)"]
```

### Desktop Layout Wireframe

```text
+-------------------------------------------------------------------------+
| BhanuPrasad0999 [Data Analyst]   About  Exp  Projects  Skills  Edu  Contact |
+-------------------------------------------------------------------------+
| ASPIRING DATA ANALYST                  | +---------------------------+  |
| Balagondla Bhanu Prasad                | |   [2:3 Profile Photo]     |  |
| [Python] [SQL] [Power BI] [Tableau]    | |   Objective summary...    |  |
| [View Projects]  [Hire Me]             | +---------------------------+  |
+-------------------------------------------------------------------------+
| [ 100k+ Rows ]   [ 10k+ SQL ]   [ 13.59M Revenue ]   [ 2026 Intern ]    |
+-------------------------------------------------------------------------+
| Projects: [Sales Insights]  [Olist E-Commerce]  [Smart Attendance]      |
| Skills:   (( (  Data Analyst Core  ) ))  + Technology Legend            |
| Contact:  Direct Links  |  [Name / Email / Message -> mailto: Submit]   |
+-------------------------------------------------------------------------+
```

## Technology Stack

- HTML5 — `index.html`
- CSS3 — `styles.css` (custom properties, responsive breakpoints at 1100px /
  920px / 700px, no frameworks)
- Vanilla JavaScript — `portfolio.js` (no libraries, no build step)
- Fonts — Sora and JetBrains Mono via Google Fonts (external, loaded over HTTPS)

## Repository Structure

```text
.
├── index.html                  # Page markup for all sections
├── styles.css                  # All styling (renamed from the old hashed filename)
├── portfolio.js                # Reveal animations, counters, tilt, contact form
├── profile-photo.png           # Hero profile photo, 1696x2528, 6.8 MB
├── tests/
│   └── smoke_test.py           # Stdlib-only static checks (see Testing)
├── .github/
│   └── workflows/
│       └── ci.yml              # Runs the smoke test on push / PR
└── README.md
```

## Installation and Configuration

No installation is needed. Clone the repository and open the page:

```bash
git clone https://github.com/VIKRAM-1318/bhanuprasad.git
cd bhanuprasad
```

Then either open `index.html` directly in a browser, or serve the folder
(recommended, so relative paths resolve exactly as they do when hosted):

```bash
python3 -m http.server 8000
# open http://localhost:8000/
```

There are no environment variables and no secrets. The only external
requests the page makes are the Google Fonts stylesheet and font files.

## Usage

- Browse the sections from the top navigation: About, Experience, Projects,
  Skills, Education, Contact.
- The contact form requires a name, a valid email address, and a message
  (max 2000 characters). Submitting opens the visitor's default email app
  addressed to the email shown on the page.

## Testing

A stdlib-only static smoke test checks the site without executing its
JavaScript and without network access:

```bash
python3 tests/smoke_test.py
```

It verifies that:

- `index.html`, `styles.css`, `portfolio.js`, and `README.md` exist, and the
  old hashed stylesheet (`5ed328609a0569a7.css`) is gone.
- The HTML has no mismatched or unclosed tags, no duplicate `id`s, and no
  inline event handlers.
- Every `#anchor` link resolves to a real element `id`.
- Every local file reference (stylesheet, script, photo) exists on disk.
- Every `<img>` has non-empty `alt` text and every external link uses HTTPS.
- The contact form has `autocomplete` attributes and a length-bounded message
  field; the skip link targets `#main`.
- `portfolio.js` has balanced delimiters and handles the profile-photo error
  fallback in script (not via an inline handler).
- `styles.css` has balanced braces, skip-link and `:focus-visible` styles, and
  a photo frame aspect ratio matching the real 2:3 photo.

The same test runs in CI on every push and pull request
(`.github/workflows/ci.yml`).

## Deployment

This is a static site: deploy by serving the repository root from any static
host (for example GitHub Pages). No build command is required. Note the
`profile-photo.png` file is 6.8 MB, so the first load is dominated by that
image; see Limitations.

## Security

- No secrets, API keys, tokens, or credentials are present in the repository
  (verified by a regex scan of all tracked text files).
- No backend, no database, and no user data is stored. The contact form only
  composes a `mailto:` link in the visitor's own browser.
- All external links use HTTPS and open with `rel="noopener noreferrer"`.
- The former inline `onerror` handler on the profile photo was moved into
  `portfolio.js`, so the markup contains no inline JavaScript.
- Form input is length-bounded (`maxlength`) and validated before the mail
  link is composed.

## Limitations and Future Development

- **Large profile photo** — `profile-photo.png` is 6.8 MB (1696×2528). It is
  the real, referenced hero photo, so it was kept. Compressing/resizing it to
  a web-sized JPEG/WebP (for example ~800 px wide) would cut first-load time
  substantially; that needs the owner's approval because it replaces the
  original image file.
- **Project links go to the GitHub profile**, not to per-project repositories —
  no per-project repository URLs exist in the source. Link each project card
  to its real repository once those URLs are known.
- **No hosted contact backend** — the form depends on the visitor having an
  email app configured. A form service or backend endpoint would make
  submissions work for every visitor.
- **Email address spelling** — the address shown on the page is
  `bhaunbalagondla@gmail.com` (spelled "bhaun", not "bhanu") in the page, the
  form handler, and the footer consistently. Confirm with the owner that this
  is the intended address before "fixing" it.
- **Stat claims are as stated on the page** (100k+ rows, 13.59M revenue, and so
  on) and were not independently verified against source data.
