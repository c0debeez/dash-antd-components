"""Longest-match literal translation without a large compiled regular expression."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


def is_chinese(character: str) -> bool:
    return "\u3400" <= character <= "\u9fff"


@dataclass
class TranslationNode:
    children: dict[str, TranslationNode] = field(default_factory=dict)
    replacement: str | None = None


class ContentTranslator:
    def __init__(self, translations: Mapping[str, str]) -> None:
        self.root = TranslationNode()
        for source, replacement in translations.items():
            if not source:
                raise ValueError("Content translation keys must not be empty")
            node = self.root
            for character in source:
                node = node.children.setdefault(character, TranslationNode())
            node.replacement = replacement

    def replace(self, source: str) -> str:
        parts: list[str] = []
        cursor = copied = 0
        while cursor < len(source):
            node = self.root.children.get(source[cursor])
            if node is None or (is_chinese(source[cursor]) and cursor > 0 and is_chinese(source[cursor - 1])):
                cursor += 1
                continue
            end = cursor + 1
            match_end = cursor
            replacement = None
            while node is not None:
                if node.replacement is not None and not (
                    is_chinese(source[end - 1]) and end < len(source) and is_chinese(source[end])
                ):
                    match_end = end
                    replacement = node.replacement
                if end == len(source):
                    break
                node = node.children.get(source[end])
                end += 1
            if replacement is None:
                cursor += 1
                continue
            parts.extend((source[copied:cursor], replacement))
            cursor = copied = match_end
        parts.append(source[copied:])
        return "".join(parts)
