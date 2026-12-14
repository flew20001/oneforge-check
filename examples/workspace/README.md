# Workspace API sample

This fictional create-and-list service is separate from the browser runner. It uses a temporary in-memory store and runs on loopback. It needs only the Python standard library.

From the repository root, run `python -m unittest discover -s examples/workspace -v`. Three unit tests use a mock store. Three integration tests start a local HTTP server. The duplicate test creates “Blue”, tries “ blue ”, expects HTTP 409 and confirms the original list is intact.

To see what an actual regression looks like, in a disposable copy replace `key = name.casefold()` with `key = name` in `examples/workspace/app.py`. Two checks should fail. Restore the original line and rerun.

The [booking example](../../README.md#try-the-booking-example) includes browser screenshots and HTML reports. Neither example uses customer data.
