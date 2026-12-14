# Does lesson progress survive a reload?

[Read the one-page report](../lesson-progress.pdf) · [Request a $10 workflow check](https://oneforge-check.pointycamel8.chatgpt.site/#pilot)

This fictional class has a deliberate bug. Clicking **Complete lesson** updates the counter and confirms the save at either width. Only windows wider than 480 pixels persist the result. There is no backend.

From the repository root, after [installing the runner](../../README.md#try-the-booking-example), serve just this directory in one terminal.

```sh
python -m http.server 8179 --bind 127.0.0.1 --directory examples/lesson
```

In another terminal at the repository root, use a fresh output directory.

```sh
python check.py --url http://127.0.0.1:8179/ --plan examples/lesson/plan.json --out runs/lesson
```

Expect exit code 1 and three passes out of four. Open `runs/lesson/report.html` to see the screenshots. The failed check is **Return to a completed lesson** at 390 × 844. The PDF compares the final screens from two separate phone-width runs. Neither run uses a physical phone.

To try the fix in your own copy, remove the width condition before `localStorage.complete='yes'` in `index.html`, then rerun with `--out runs/lesson-fixed`. Expect four passes and exit code 0. Stop the server with Ctrl+C.
