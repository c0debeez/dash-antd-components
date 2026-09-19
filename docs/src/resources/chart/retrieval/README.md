# G2 Options Source Archive

Refresh from the project root with `pnpm run fetch:g2-options`.
This archive is separate from `../examples.json`, the curated JSON-safe runtime corpus.

- `manifest.json`: retrieval queries, coverage, failures and unresolved related IDs.
- `documents.json`: original retrieved documents and metadata, deduplicated by ID.
- `blocks.json`: every JavaScript/TypeScript fenced block, source line, section and parser diagnostics.
- `options.json`: every discovered options setter argument (`optionsCode`) and full call (`callCode`), linked to its containing block and document.
- `SKILL.md`: upstream skill snapshot used to obtain the Quick Reference queries.

Use `blockId` to recover declarations, imports and callbacks needed by an options
expression. Source is extracted with the TypeScript parser, never executed.
Duplicate examples, functions, external variables, partial snippets and negative
examples are intentionally preserved. `needsReview=false` does not certify that
an example renders correctly or can be passed to `dac.Chart` as JSON.

The service exposes ranked search, not document enumeration or pagination. The
crawler queries the upstream Quick Reference with `topK=500`, full content and
no `maxTokens` truncation, then follows missing related IDs (up to 160 total
queries). The manifest reports the observed corpus, not a proven service-wide
total. Missing IDs and failed queries must not be interpreted as successful fetches.

完整源码档案与运行时 JSON 示例库分离。保留所有已发现文档中的 options 原文，
包括函数、外部变量、省略数据及错误示例；通过 blockId 可以找到完整代码块。
不执行远程代码，也不将 JavaScript 函数字符串自动转为 Dash 可执行配置。
检索接口不提供全量枚举能力，因此不保证覆盖服务端全部文档；抓取范围和缺失项
以 manifest.json 为准。原始内容与来源信息一并保留，使用时需核对上游许可。
