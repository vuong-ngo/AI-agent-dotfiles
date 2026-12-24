# Frontend Performance

Use this reference when users report slow page loads, janky interactions, or layout jumps, or before/after optimizing frontend bundles, images, fonts, rendering, or third-party scripts. Measure what users experience; do not optimize a lab score in isolation.

## Metrics tied to users

- **Core Web Vitals concepts** (current thresholds are published on web.dev and may be updated; confirm there):
  - **LCP (Largest Contentful Paint):** loading performance, when the largest visible content element renders. Commonly "good" at ≤ 2.5 s, "poor" above 4.0 s at the 75th percentile.
  - **INP (Interaction to Next Paint):** responsiveness across interactions, from input to next painted frame. Commonly "good" at ≤ 200 ms, "poor" above 500 ms.
  - **CLS (Cumulative Layout Shift):** visual stability; commonly "good" at ≤ 0.1, "poor" above 0.25.
- Diagnostic metrics: TTFB, First Contentful Paint, Total Blocking Time (lab), long tasks, and resource timings help locate causes.
- **Field vs lab:** field data from real users (RUM or browser field data) reflects real devices, networks, caches, and interactions. Lab tools (Lighthouse, DevTools, synthetic browsers) are for reproducible diagnosis and regression checks, not direct predictions of field scores. Report field p75 by page/device type when available; use lab data to explain and test changes.

## Measurement setup and caveats

- Measure production builds served like production (compression, caching headers, CDN), not dev servers with unbundled modules or hot reload.
- Define device/network profile: Chrome DevTools and Lighthouse offer throttling/cold-cache presets; browser synthetic runs can differ from real low-end devices. Record CPU/network throttling settings.
- Use a fresh browser profile/context without extensions; extensions, existing caches, and logged-in state change results.
- Warm vs cold cache: measure both deliberately. Cold load reflects first visit; warm load reflects repeat visits. Do not mix runs.
- Run multiple times and report variability. Lighthouse scores and timings vary between runs and are sensitive to CPU load; use consistent CI hardware or compare trends/medians, not single runs.
- With Playwright/Puppeteer or similar: create a fresh context per run, set viewport/device emulation and throttling explicitly, navigate and wait for an explicit readiness condition (not arbitrary sleeps), and capture timings with the browser's Performance APIs or traces. Runner/browser startup CPU contention can affect results; avoid parallel heavy runs on the same machine and note browser version and headless/headed mode.
- Synthetic tools can miss real interaction patterns; pair with field metrics or explicit interaction scripts.
- Do not run load tests or synthetic traffic against production without permission.

## Network waterfall

Read the waterfall for: TTFB, redirects, DNS/TLS time, request count, sizes and compressed sizes, cache status, HTTP protocol, and the critical request chain.

- Reduce TTFB: server response time, caching, CDN. Avoid redirect chains on critical navigations.
- Identify render-blocking CSS/JS and critical request chains. Defer or async non-critical scripts; split or inline critical resources carefully, and measure the tradeoff.
- Establish connections early only for genuinely critical origins. Preconnect/preload hints compete for bandwidth and CPU; preloading unused resources hurts. Measure whether hints helped.
- Use content-hashed static asset names with long-lived cache headers, and cache HTML appropriately. Serve compressed responses (for example Brotli/gzip) where supported.
- Audit third-party scripts: analytics, chat widgets, ads, tag managers. Each adds network, CPU, and layout-shift risk; defer/async, load on interaction, or remove where possible.
- Prefer loading visible above-the-fold content first; lazy-load below-the-fold assets and non-critical widgets without delaying LCP.

## JavaScript and bundle size

- JavaScript costs download, parse, compile, and execute time. On low-end mobile devices, execution can dominate.
- Measure production bundle size per route/entry, and inspect what is inside (framework code, dependencies, polyfills, duplicated libraries, locales).
- Split code by route and interaction; lazy-load below-the-fold components and heavy widgets. Ensure the LCP element and initial viewport do not depend on lazy-loaded chunks.
- Remove unused code via tree shaking and dead-code elimination where the bundler supports it; keep dependencies deduplicated; avoid importing entire libraries for one function.
- Use analyzer plugins/stats from your bundler (for example webpack-bundle-analyzer, source-map-explorer, or rollup-plugin-visualizer when configured) to identify large modules; verify the tool is installed and compatible with your build.
- Defer non-critical scripts; avoid long synchronous scripts in the initial load and hydration. For server-rendered frameworks, hydration cost is part of main-thread work.
- Set bundle-size budgets in CI where practical, and watch regressions per route rather than only total bundle.

## Images and fonts

- Serve modern formats (for example WebP/AVIF) with fallbacks where browser support matters, compress appropriately, and use responsive `srcset`/`sizes` so mobile does not download desktop-sized assets.
- Always reserve space with `width`/`height` or CSS `aspect-ratio` to prevent layout shift.
- Lazy-load below-the-fold images, but do not lazy-load the LCP/hero image; load it eagerly with high priority where supported. Over-lazy-loading delays LCP.
- For fonts: limit families/weights, subset where possible, use `font-display` intentionally, preload only critical fonts, and use fallback metrics or `size-adjust` to reduce layout shift. Watch invisible/swap timing and third-party font requests.
- Optimize icons/SVGs; avoid huge inline data URIs where they bloat HTML/CSS and block parsing.

## Rendering and main-thread work

- **Layout thrash:** interleaving DOM reads and writes in loops forces synchronous layout. Batch reads, then writes, or catch up between frames.
- Keep the DOM size reasonable; very large trees slow style, layout, and updates. Virtualize long lists where appropriate.
- Animate transform/opacity where possible rather than properties that trigger layout or paint; measure paint/composite cost in traces.
- Break up long tasks that block input handling and painting; yield to the main thread between chunks, move heavy CPU work to Web Workers where supported, and defer non-urgent work.
- Reduce unnecessary framework re-renders and expensive synchronous work in event handlers; memoization and stable keys help where applicable, but verify in traces.
- Avoid synchronous heavy work (large JSON parsing, storage access, layout reads) inside input handlers; keep interactions responsive.
- Inspect traces in the browser Performance panel for long tasks, scripting, style/layout, paint, and compositing breakdown.

## Interaction (INP) and layout stability (CLS)

- **INP:** analyze slow interactions as input delay (main thread busy), processing time (event handlers), and presentation delay (rendering/paint). Optimize the slow interaction a user actually performs; reduce long tasks and heavy rendering.
- **CLS:** reserve space for images, video, ads, embeds, and dynamic banners. Do not insert content above existing content without reserved space. Check font swap shifts and late-loading third-party content. CSS transforms do not cause layout shift; changing geometry does.
- Measure layout shifts with browser tools or PerformanceObserver in supported browsers; check both load-time and post-load/scroll interactions.

## Pitfalls

- Chasing a perfect Lighthouse score while field LCP, INP, or CLS is poor.
- Testing single runs, dev builds, warm caches, or a clean desktop browser and generalizing to mobile users.
- Averaging field metrics when the p75 threshold is what matters.
- Lazy-loading the LCP image or preloading too many resources; optimizing load while ignoring slow interactions.
- Adding third-party scripts without measuring their main-thread and network cost; removing useful security/privacy controls to gain speed.
- Changing device throttling or test conditions between before/after measurements.
- Treating lab metric changes as guaranteed field wins; validate with RUM where available and state the gap.
