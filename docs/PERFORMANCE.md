# Component Conversion Performance

Measured on 2026-10-18 with Node 24, React 18.3.1, Dash 4.4.1,
Ant Design 6.6.6, Chrome 153, and production Webpack assets.

## Implemented

- FunctionProps resolution shares unchanged JSON references, resolves repeated
  references once per traversal, and copies only branches containing conversions.
  Typography adapters copy configurations before modifying them. Function wrappers
  support registry replacement and late registration without rebuilding columns.
- Table uses the Dash dataSource directly instead of updating a local mirror in
  an effect. Editing callbacks and record-path lookups remain stable across data
  updates. Selection and expansion adapters are memoized independently.
- Chart/Sheet optional pointer events normalize details only after subscription,
  throttle, and debounce checks. Unsubscribe/unmount cancels pending work.
  Controlled selection, sort, and filter outputs retain their existing behavior.
- Chart/Sheet themes are memoized by their theme inputs. Engine configurations
  retain private working copies so engine mutations cannot modify Dash props.
- Fragment serializes tokens when token selection changes and publishes only
  changed fields. Resize updates do not resend unchanged tokens.
- Extra locales load by language rather than downloading every additional locale.
  English and simplified Chinese remain available synchronously.

## Measurements

The FunctionProps microbenchmark resolves 10,000 options, including nested
metadata, with 10 warmup calls and nine batches of 20 measured calls. These are
Node execution times, not browser frame times or end-to-end callback latency.

| Measurement | Before | After |
| --- | ---: | ---: |
| Resolution median, ms/call | 15.93 | 5.89 |
| Resolution batch P95, ms/call | 19.35 | 6.85 |
| Unchanged root reference retained | No | Yes |
| Detail conversions for 1,000 unsubscribed events | 1,000 at eager call sites | 0 |
| Detail conversions for 1,000 events in one throttle window | 1,000 at eager call sites | 1 |
| First French locale gzip payload | approximately 108 KiB | 2.7 KiB |

Language splitting produces 65 locale chunks. Downloading all of them would cost
approximately 176.8 KiB gzip instead of the previous combined 108 KiB; this trades
cross-language compression for much smaller individual-language downloads. The
main bundle remains approximately 203 KiB gzip.

The browser selection probe toggles a checkbox six times per locale. Each sample
includes polling and two animation frames. Both Chinese and English were tested.

| Table scenario | Before median / max, ms | After median / max, ms |
| --- | ---: | ---: |
| Standalone | 43.05 / 60.9 | 51.05 / 66.8 |
| With 30 tables and a virtual table | 67.6 / 97.1 | 50.1 / 65.6 |

All selection cases pass the existing 250 ms budget and preserve unchanged action
renderers. The standalone samples do not establish a latency improvement. These
small, polling-based samples are observations, not universal performance claims.

## Reproduce

```sh
node tests/js/conversion-performance.cjs --benchmark --baseline=11bbb14254d52982fc5ea998d75665eaa68441f9
node tests/js/conversion-performance.cjs --benchmark
uv run --no-sync pytest -q tests/test_conversion_performance.py
REACT_VERSION=18.3.1 uv run --no-sync pytest -q docs/tests/test_conversion_runtime.py --headless
REACT_VERSION=18.3.1 uv run --no-sync pytest -q docs/tests/test_table_selection_performance.py -s
```

The resolver baseline comes from the indicated commit. Browser baseline assets
were the worktree's production build before these conversion optimizations,
including the preceding drag-sorting fixes. Rebuild assets before browser tests.

## Retained Pending Evidence

- DefaultConfigProvider retains its stable component hierarchy. Dynamically
  adding/removing this boundary can remount stateful children. Removing it needs
  a separate mount-preservation design and measured benefit. Applications that
  switch themes should configure a theme object on the initial render too; Ant
  Design documents remounting when theme changes between undefined and an object.
- Upload progress and full selectedRows outputs retain their API and timing.
  Application callback dependencies determine whether these outputs cause HTTP
  requests. Changing publication frequency or omitting records requires an
  explicit contract and upload-load measurements.
- Icon variant chunks and the visualization common chunk retain their grouping.
  Further splitting needs cold/warm network traces for representative applications,
  including latency and repeated page visits. Smaller files alone are not proof
  of lower total loading cost.
- Complete cold/warm docs navigation, upload throughput, and large tree interaction
  profiling remain follow-ups; they were not measured in this change.

## Validation Notes

Production builds, TypeScript, ESLint, formatting, package-resource registration,
FunctionProps and event contracts, docs generation checks, and all 8,115
translation messages pass. Browser coverage includes data replacement, editing
state during theme/locale changes, breakpoint-only publication, scoped French
loading, table selection/expansion, prepared Select slots, and drag sorting.

Expanded static checks pass 166 cases and retain three existing failures:

- The table virtual-demo contract expects 10,000 initial rows, while the demo
  initializes four rows. The baseline commit has the same four-row initialization.
- The TreeSelect semantic-style example intentionally uses FunctionProps, while
  two older tests require all semantic styles to use Python dictionaries only.
  The baseline commit contains the same FunctionProps example.

Chart browser probes used an outdated `.chart-tooltip` selector. Inspection
confirmed that the installed G2 renders `.g2-tooltip` with the expected endpoint
labels/values and no console errors; the selectors now follow that actual DOM.
