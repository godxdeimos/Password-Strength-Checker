# Password Strength Checker (PassGuard)

Privacy-first educational cybersecurity project using Python, Flask, HTML, CSS, JavaScript and SQLite.

## Features
Responsive white-and-emerald dashboard with keyboard focus indicators, reduced-motion support and local SVG branding. Real-time strength meter, Weak/Medium/Strong classifications, 0–100 heuristic score, length and character analysis, common-password blocklist, predictable-pattern detection, recommendations, show/hide and clear controls, and Web Crypto random password generator. Anonymous aggregate counts are automatically saved to SQLite on explicit Analyze actions. Live typing and generation do not save results.

## Run locally
Python 3.10+ and a modern browser:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
Linux/macOS: activate with `source .venv/bin/activate`. Open http://127.0.0.1:5000. Do not expose the development server publicly.

## Algorithm
Length adds five points per character; character diversity adds up to 12 supporting points. Each pattern subtracts 18 points. Common or very short passwords are capped at Weak; passwords below 15 characters or with patterns cannot be Strong. Scores below 40 are Weak, 40–74 Medium, 75–100 Strong. This score is educational, not a calibrated guessability estimate or security guarantee.

## Privacy
Analysis runs entirely in the browser. Flask serves pages and the educational blocklist; no raw-password API is implemented. Only an explicit Analyze action sends a strength category to Flask, which stores aggregate counts without individual timestamps, passwords, hashes or identifiers. Standard access logs may contain connection metadata. No third-party services or scripts. Use synthetic examples, not real account credentials.

## Tests
```bash
python -m unittest discover -s tests -v
node --test tests/test_analyzer.cjs tests/test_history_ui.cjs
```
CI runs Python and JavaScript tests, including history interaction tests, a dependency audit and real Chromium browser smoke tests against a temporary local Flask server. Browser tests check navigation, responsive layout, privacy and history persistence. There is no deployment target configured.

## Limitations
Small educational blocklist; no live breach check or zxcvbn integration; heuristic only; Python and JavaScript may differ on unusual Unicode mappings. Personal information cannot reliably be detected without collecting it. History is shared aggregate counts, not individual activity. Screenshots and demonstration video must be captured from the running application.

References: [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html).
