# OneForge Check

**Check one workflow before you ship.** Run a browser test against your own local web app. Get a standalone HTML report, six example screenshots and structured JSON for replay and triage.

[Compare two screenshots in your browser](https://oneforge-check.pointycamel8.chatgpt.site/compare.html) · [See a real before and after](https://oneforge-check.pointycamel8.chatgpt.site/#sample) · [Download v0.1.0](https://github.com/flew20001/oneforge-check/releases/tag/v0.1.0) · [Request a $10 pilot](https://oneforge-check.pointycamel8.chatgpt.site/#pilot) · [中文说明](guide-zh.md)

**Already have screenshots?** Choose two images of equal dimensions, adjust the color tolerance and download a PNG highlighting the changed pixels. The comparison runs in your tab without uploading files or requiring a login.

**Would a learner lose progress on reload?** [Read the one-page sample report (PDF)](https://github.com/flew20001/oneforge-check/blob/main/examples/lesson-progress.pdf) to see what a phone-sized Chromium run caught that the desktop run missed. This fictional classroom has one intentional bug. [Replay the example](https://github.com/flew20001/oneforge-check/tree/main/examples/lesson).

[![Regression examples](https://github.com/flew20001/oneforge-check/actions/workflows/qa.yml/badge.svg)](https://github.com/flew20001/oneforge-check/actions/workflows/qa.yml)

[Inspect a completed CI run](https://github.com/flew20001/oneforge-check/actions/runs/49219093627). The browser test verifies that the deliberately broken demo fails four checks, then the corrected version passes all six. A separate [workspace API example](https://github.com/flew20001/oneforge-check/tree/main/examples/workspace) checks what happens to stored data when a request is rejected. Both demos use fictional data.

## Try the booking example

Use Python 3.10+ in a clean virtual environment. Install Playwright and Chromium once. The runner can also use an existing Chrome or Edge installation. No model, key or separate account is required.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python check.py --demo broken --out before
python check.py --demo fixed --out after
```

Run each command individually. The broken demo deliberately exits with 1. Open `before/report.html` and `after/report.html`. The first run passes 2/6 and the second 6/6 on the reference host. Two intentional problems cause four failed runs. A 443px document overflows a 390px viewport and a $48 reservation disappears on reload. The example is fictional. All images in the reports are real browser captures.

## Check your app

Start a self-contained test copy bound to 127.0.0.1. Use a disposable database with fake data and no live integrations. Write a JSON plan like this one, replacing the selectors and text to match your application.

```json
{
  "title": "Booking form",
  "flows": [{
    "name": "Show a confirmation",
    "steps": [
      ["fill", "#seats", "2"],
      ["click", "#book"],
      ["expect", "#result", "Reserved 2 seats · $48"]
    ]
  }]
}
```

```sh
python check.py --url http://127.0.0.1:8000/ --plan plan.json --out runs/first
```

Use a new output directory on every run. The tool refuses to overwrite existing directories. See [the full example](examples/studio.json) for rejection and reload tests.

| Action | Arguments | What it does |
| --- | --- | --- |
| fill | selector, text | Replace a field value |
| click | selector | Click one visible element |
| select | selector, value | Choose a native select option |
| reload | none | Reload and wait for DOM readiness |
| expect | selector, text | Compare rendered text with normalized whitespace. An empty expected value requires an attached, empty element. |
| visible | selector | Wait for a visible element |

Use strings for all arguments and unique Playwright selectors. Each of up to 20 flows has 1–30 steps and must finish with an assertion. Each flow runs twice at 1280 × 840 and 390 × 844 in fresh browser contexts. The server is shared across runs. Use repeatable fixtures. Exit codes are 0 for all passing, 1 for findings and 2 for setup errors.

## What stays local

The CLI writes `report.html`, `results.json` and a last-view JPEG per run when available. The HTML embeds images for offline viewing. Review screenshots, selectors, assumptions and expected or observed text before sharing. Input values are not copied into step labels but can appear on screen. Never use real credentials, personal data or production endpoints.

The runner restricts page requests to one local HTTP origin and blocks WebSockets. This is a compatibility constraint and does not sandbox an untrusted app. Use only trusted code. External fonts, analytics, embedded services and additional tabs can produce findings. Supply mocks. The checker does not reset server data, inspect permissions, verify real payments, audit security, test physical phones or certify readiness. Findings describe observed behavior and may need manual diagnosis.

## Test the runner

```sh
python -m unittest discover -s tests -v
```

Set the environment variable `CHECK_BROWSER=1` for the two real demo runs. Report reproducible issues with synthetic inputs only. Never attach private reports to public issues.
