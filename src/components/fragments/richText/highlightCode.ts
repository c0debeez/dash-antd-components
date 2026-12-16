import { Prism } from "prism-react-renderer";
import { normalizeHighlightLanguage } from "utils/highlight";
import { Decoration } from "@tiptap/pm/view";
export function highlightCode(text: string, language: string | null, start: number) {
    const grammar = Prism.languages[normalizeHighlightLanguage(language || "javascript")];
    const decorations: Decoration[] = [];
    if (!grammar) return decorations;
    let offset = start;
    for (const token of Prism.tokenize(text, grammar)) {
        const end = offset + token.length;
        if (typeof token !== "string" && end > offset)
            decorations.push(Decoration.inline(offset, end, { class: "token " + token.type }));
        offset = end;
    }
    return decorations;
}
