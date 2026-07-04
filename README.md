<div align="center">

<img src="assets/banner.png" alt="AlgoLens banner" width="100%" />

# AlgoLens

**A desktop GUI that races Brute-Force against Knuth-Morris-Pratt (KMP) while searching text across multiple files — live results, live timings.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-blue)](https://docs.python.org/3/library/tkinter.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational)](#getting-started)
[![Status](https://img.shields.io/badge/Status-Complete-success)](#)

[Overview](#overview) • [Screenshots](#screenshots) • [How It Works](#how-it-works) • [Getting Started](#getting-started) • [Project Structure](#project-structure) • [Team](#team)

</div>

---

## Overview

AlgoLens is a Python/Tkinter desktop application built for a **Design & Analysis of Algorithms** course assignment. It lets you search for a word or phrase across one or many `.txt` files simultaneously, and answers a very practical question every CS student eventually asks:

> *"Big-O looks nice on paper — but how much does it actually matter?"*

Every search is executed twice — once with the naive **Brute-Force** algorithm and once with **Knuth-Morris-Pratt (KMP)** — and the app reports the exact execution time for each, side by side, along with the file name, row, column, and matching line for every hit.

## Features

- 🔍 **Multi-file search** — select and search dozens of `.txt` files in one pass
- ⚡ **Two algorithms, one query** — Brute-Force (`O(n·m)`) vs. KMP (`O(n+m)`) run back-to-back with real timing
- 🎯 **Precise match location** — file name, row, column, and full matching line
- 🔠 **Case-sensitive toggle** — exact case vs. case-insensitive matching
- 🧩 **Whole-word toggle** — match `pak` as a standalone word, not inside `Pakistan`
- 🧭 **Built-in Help window** — a scrollable in-app user guide
- 🛡️ **Graceful error handling** — missing search terms, missing files, unreadable/binary files

## Screenshots

<table>
<tr>
<td width="50%">

**Selecting multiple files**
<img src="assets/screenshots/select-files.jpeg" alt="Selecting multiple files" />
</td>
<td width="50%">

**Search results with live algorithm timings**
<img src="assets/screenshots/search-results.jpeg" alt="Search results across 10 files" />
</td>
</tr>
<tr>
<td width="50%">

**Case-sensitive matching**
<img src="assets/screenshots/case-sensitive.jpeg" alt="Case sensitive search" />
</td>
<td width="50%">

**Whole-word matching**
<img src="assets/screenshots/whole-word-match.jpeg" alt="Whole word search" />
</td>
</tr>
<tr>
<td width="50%">

**Friendly input validation**
<img src="assets/screenshots/error-handling.jpeg" alt="Error handling" />
</td>
<td width="50%">

**Built-in user guide**
<img src="assets/screenshots/help-guide.png" alt="Help window" />
</td>
</tr>
</table>

## How It Works

Both algorithms answer the same question — *"where does pattern `P` occur in text `T`?"* — but they get there very differently.

### Brute-Force Search

Slides the pattern over the text one position at a time and compares character by character, restarting the comparison from scratch on every mismatch.

```python
def brute_force_search(self, text, pattern):
    matches = []
    n, m = len(text), len(pattern)
    for i in range(n - m + 1):
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            matches.append(i)
    return matches
```

| | Complexity |
|---|---|
| Time | `O(n·m)` |
| Space | `O(1)` |

### Knuth-Morris-Pratt (KMP) Search

Pre-computes a **"longest proper prefix which is also a suffix"** (LPS) table for the pattern, so that on a mismatch the search never re-examines a text character it has already matched.

```python
def kmp_search(self, text, pattern):
    matches = []
    n, m = len(text), len(pattern)
    lps = self.kmp_preprocess(pattern)
    i = j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
        if j == m:
            matches.append(i - j)
            j = lps[j - 1]
        elif i < n and pattern[j] != text[i]:
            j = lps[j - 1] if j != 0 else 0
            if j == 0:
                i += 1
    return matches
```

| | Complexity |
|---|---|
| Time | `O(n + m)` |
| Space | `O(m)` (the LPS table) |

Both algorithms run against the exact same text and pattern for every search, so the app's timing panel is effectively a live micro-benchmark rather than a theoretical claim.

## Getting Started

### Prerequisites

- Python **3.8+** with Tkinter (bundled with the standard Windows/macOS installers; on Linux install `python3-tk` if it's missing)
- No third-party dependencies — see [`requirements.txt`](requirements.txt)

### Run it

```bash
git clone https://github.com/alihashim786/AlgoLens.git
cd AlgoLens
python src/algolens.py
```

### Try it with the bundled sample corpus

The [`sample_data/`](sample_data) folder ships with 10 real research-paper excerpts (~430 KB of text) so you can try multi-file search immediately:

1. Launch the app and click **Select Files**
2. Navigate to `sample_data/` and select all 10 `research-*.txt` files
3. Type a search term (e.g. `solution`), optionally toggle **Whole Word** / **Case Sensitive**
4. Click **Search** and compare the Brute-Force vs. KMP timings

## Project Structure

```
AlgoLens/
├── src/
│   └── algolens.py          # Application entry point (GUI + both search algorithms)
├── notebook/
│   └── python_code.ipynb    # Original Jupyter notebook this app was developed in
├── sample_data/
│   └── research-01..10.txt  # Sample multi-file text corpus for testing search
├── assets/
│   ├── banner.png           # README hero banner
│   ├── social-preview.png   # GitHub social preview image
│   └── screenshots/         # App screenshots used in this README
├── docs/
│   └── Assignment_Report.pdf  # Original course submission report
├── LICENSE
├── requirements.txt
└── README.md
```

## Improvements Over the Original Submission

While packaging this project for GitHub, a few small issues from the original coursework version were cleaned up:

- **Fixed whole-word matching** — the original code appended literal `\b` word-boundary markers into the search pattern itself instead of using them as regex metacharacters, which silently suppressed most whole-word results. It now checks the character immediately before/after each match to confirm a true word boundary.
- **Higher-resolution timings** — swapped `time.time()` for `time.perf_counter()` for more accurate sub-millisecond benchmarking.
- Reorganized the single Jupyter notebook into a proper `src/` module, added a `LICENSE`, `.gitignore`, and this documentation.

The core Brute-Force and KMP implementations are unchanged from the original assignment.

## Tech Stack

- **Language:** Python 3
- **GUI:** Tkinter / ttk
- **Standard library only:** `time`, `os` — no external dependencies

## Team

This project was built for a Design & Analysis of Algorithms assignment at **FAST-NUCES, Islamabad** by team **The Grinders**:

| Name | Roll Number |
|---|---|
| Muhammad Ali Hashim | 22i-0554 |
| Hamza Jaffer | 22i-0583 |
| Ayyan Ahmad | 22i-0540 |

Full write-up (application overview, technical specs, references): [`docs/Assignment_Report.pdf`](docs/Assignment_Report.pdf)

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to improve the project — additional search algorithms (Boyer-Moore, Rabin-Karp), a dark theme, or a CLI mode would all be great additions.

## License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

### About Me

This repository is maintained by **Muhammad Ali Hashim**, a BS (Artificial Intelligence) graduate of FAST-NUCES, Islamabad.

Check out my final year project, **Takhleeqx** → [takhleeqx-live.vercel.app](https://takhleeqx-live.vercel.app/)

Feel free to connect with me on [LinkedIn](https://www.linkedin.com/in/alihashimraza).
If you have any queries, feel free to email me at **muhammadalihashim514@gmail.com**.

</div>
