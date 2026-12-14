---
name: browser-check
description: Use Playwright MCP to check web interfaces, navigation, forms, keyboard access, and mobile layouts.
metadata:
  opencode/autoinvoke: false
---

Identify the URL and intended flow. Prefer an existing local server or test environment. When no URL is provided, inspect the project for a development command and start it only when appropriate. Read the actual port from the server output.

1. Navigate with Playwright and inspect the accessibility tree. Target roles and labels. Refresh the tree after navigation or major changes.
2. Test the main flow with synthetic data and one edge case. Stop before payments, messages, deletions, or changes to live data without authorization.
3. For layout checks, try widths near 390 and 1440 pixels. Inspect horizontal overflow, hidden controls, and focus order. Check console and network errors when relevant.
4. Record the URL without sensitive parameters, dimensions, reproduction steps, and outcome. Save screenshots only when useful and keep personal data out of them.

If MCP or a browser is unavailable, review the code when useful and explicitly mark browser behavior as unverified.
