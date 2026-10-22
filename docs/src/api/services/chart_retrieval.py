"""Local hybrid retrieval over JSON-safe dac.Chart examples."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from dash_antd_components.validators.chart import validate_options

from ...config import CHART_EXAMPLES_PATH, CHART_REFERENCES_PATH

WORD_PATTERN = re.compile(r"[a-z0-9_]+|[\u3400-\u4dbf\u4e00-\u9fff]+", re.IGNORECASE)
CHART_ALIASES = {
    "面积图": "area",
    "柱状图": "bar interval",
    "条形图": "bar interval transpose",
    "箱线图": "box boxplot",
    "热力图": "heatmap cell",
    "环形图": "donut pie theta",
    "横向条形": "bar interval transpose",
    "雷达图": "radar polar line area",
    "矩形树图": "treemap",
    "气泡图": "bubble point",
    "散点图": "scatter point",
    "桑基图": "sankey",
    "旭日图": "sunburst",
    "饼图": "pie theta interval",
    "折线图": "line",
    "帕累托": "pareto interval line",
    "词云": "wordcloud",
    "仪表盘": "gauge",
}
CHART_INTENTS = {
    "area": {"area"},
    "bar": {"interval"},
    "bars": {"interval"},
    "bubble": {"point"},
    "box": {"box", "boxplot"},
    "cell": {"cell", "heatmap"},
    "donut": {"interval"},
    "gauge": {"gauge"},
    "heatmap": {"cell", "heatmap"},
    "line": {"line"},
    "pie": {"interval"},
    "pareto": {"interval", "line"},
    "point": {"point"},
    "radar": {"area", "line"},
    "sankey": {"sankey"},
    "scatter": {"point"},
    "sunburst": {"sunburst"},
    "theta": {"interval"},
    "treemap": {"treemap"},
    "wordcloud": {"wordCloud"},
}


def tokenize(text: str) -> list[str]:
    """Create bilingual word and CJK character n-gram features."""
    normalized = text.casefold()
    for source, target in CHART_ALIASES.items():
        if source in normalized:
            normalized = f"{normalized} {target}"

    terms: list[str] = []
    for match in WORD_PATTERN.finditer(normalized):
        token = match.group(0)
        if re.fullmatch(r"[\u3400-\u4dbf\u4e00-\u9fff]+", token):
            terms.extend(token)
            terms.extend(token[index : index + 2] for index in range(len(token) - 1))
        else:
            terms.append(token)
            terms.extend(part for part in token.split("_") if part != token)
    return terms


def example_text(example: dict[str, Any]) -> str:
    """Flatten searchable metadata and options into one document."""
    values = [
        example.get("title", ""),
        example.get("description", ""),
        example.get("category", ""),
        " ".join(example.get("tags", [])),
        " ".join(example.get("useCases", [])),
        " ".join(example.get("retrieveQueries", [])),
        json.dumps(example.get("options", {}), ensure_ascii=False, separators=(",", ":")),
    ]
    return "\n".join(str(value) for value in values)


def option_types(value: Any) -> set[str]:
    """Collect mark types from a declarative G2 options tree."""
    if not isinstance(value, dict):
        return set()
    types = {value["type"]} if isinstance(value.get("type"), str) else set()
    for child in value.get("children", []):
        types.update(option_types(child))
    return types


def vectorize(terms: list[str], idf: dict[str, float], fallback_idf: float) -> tuple[dict[str, float], float]:
    """Build a normalized sparse TF-IDF embedding."""
    counts = Counter(terms)
    vector = {term: (1 + math.log(count)) * idf.get(term, fallback_idf) for term, count in counts.items()}
    norm = math.sqrt(sum(value * value for value in vector.values()))
    return vector, norm


@dataclass(frozen=True)
class ChartSearchDocument:
    example: dict[str, Any]
    terms: frozenset[str]
    vector: dict[str, float]
    norm: float


class ChartExampleIndex:
    """In-memory local embedding index backed by bundled examples."""

    def __init__(self, examples: list[dict[str, Any]]):
        tokenized = [tokenize(example_text(example)) for example in examples]
        document_frequency = Counter(term for terms in tokenized for term in set(terms))
        count = max(1, len(examples))
        self.idf = {term: math.log((count + 1) / (frequency + 1)) + 1 for term, frequency in document_frequency.items()}
        self.fallback_idf = math.log(count + 1) + 1
        self.documents = []
        for example, terms in zip(examples, tokenized, strict=True):
            vector, norm = vectorize(terms, self.idf, self.fallback_idf)
            self.documents.append(ChartSearchDocument(example, frozenset(terms), vector, norm))

    def search(self, query: str, limit: int = 5, category: str | None = None) -> list[dict[str, Any]]:
        """Return examples ranked by local embedding and token overlap."""
        query_terms = tokenize(query)
        if not query_terms or limit <= 0:
            return []
        query_vector, query_norm = vectorize(query_terms, self.idf, self.fallback_idf)
        query_set = set(query_terms)
        intended_types = set().union(*(CHART_INTENTS.get(term, set()) for term in query_set))
        ranked = []
        for document in self.documents:
            if category and document.example.get("category") != category:
                continue
            dot = sum(value * document.vector.get(term, 0) for term, value in query_vector.items())
            cosine = dot / (query_norm * document.norm) if query_norm and document.norm else 0
            overlap = len(query_set & document.terms) / len(query_set)
            type_match = bool(intended_types & option_types(document.example.get("options")))
            options = document.example.get("options", {})
            bubble_match = "bubble" in query_set and options.get("type") == "point" and "size" in options.get("encode", {})
            bubble_title_match = bubble_match and "bubble" in document.example.get("title", "").casefold()
            score = 0.75 * cosine + 0.15 * overlap + 0.1 * type_match
            if bubble_match:
                score += (1 - score) * 0.15
            if bubble_title_match:
                score += (1 - score) * 0.05
            if score >= 0.12:
                ranked.append((score, document.example))
        ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
        return [{**example, "score": round(score, 6)} for score, example in ranked[:limit]]


@lru_cache(maxsize=1)
def load_chart_index() -> ChartExampleIndex:
    """Index generated examples and maintained references once per process."""
    examples = []
    for path in (CHART_EXAMPLES_PATH, CHART_REFERENCES_PATH):
        examples.extend(json.loads(path.read_text(encoding="utf-8"))["examples"])
    return ChartExampleIndex(examples)


def search_chart_examples(query: str, limit: int = 5, category: str | None = None) -> list[dict[str, Any]]:
    """Search the bundled dac.Chart example corpus."""
    return load_chart_index().search(query, limit, category)


def format_chart_retrieval_context(examples: list[dict[str, Any]], max_chars: int = 16000) -> str:
    """Deduplicate references within a serialized character budget, without truncating JSON."""
    references = []
    seen = set()
    for example in examples:
        if validate_options(example["options"]):
            continue
        options_key = json.dumps(example["options"], sort_keys=True, ensure_ascii=False)
        if options_key in seen:
            continue
        seen.add(options_key)
        reference = {
            "title": example["title"],
            "useCases": example["useCases"],
            "options": example["options"],
        }
        candidate = json.dumps([*references, reference], ensure_ascii=False, separators=(",", ":"))
        if len(candidate) <= max_chars:
            references.append(reference)
    if not references:
        return ""
    return (
        "Use these retrieved JSON-safe dac.Chart examples only as structural references. "
        "Adapt them to the user's data and return one complete options object.\n"
        "Localize every visible title, legend, label and per-mark tooltip name to the user's requested language, "
        "or otherwise the language of their natural-language request, not the language of these references or data keys.\n"
        f"<chart_examples>{json.dumps(references, ensure_ascii=False, separators=(',', ':'))}</chart_examples>"
    )


__all__ = ["format_chart_retrieval_context", "load_chart_index", "search_chart_examples"]
