"""Refresh the documentation's prerecorded LLM responses offline.

Run locally with OPENAI_API_KEY, OPENAI_BASE_URL, and OPENAI_MODEL configured.
The deployed documentation app only reads the generated JSON files.
"""

import asyncio
import json
from hashlib import sha256
from pathlib import Path

from src.api.services.chart import generate_chart_options
from src.config import RESOURCES_PATH, Settings
from src.extensions.init_openai import create_openai_client
from src.layouts.extensions.chart.layout import OPENAI_PROMPT_SCENARIOS
from src.layouts.extensions.infographic.layout import INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN

from dash_antd_components.prompts import infographic


def prompt_key(prompt: str) -> str:
    return sha256(prompt.strip().encode("utf-8")).hexdigest()


async def main() -> None:
    settings = Settings(chart_retrieval_top_k=0)
    client = create_openai_client(settings)
    if client is None or not settings.openai_model:
        raise RuntimeError("Configure OPENAI_API_KEY and OPENAI_MODEL before refreshing fixtures")

    chart_results = {}
    infographic_results = {}
    try:
        for scenario, translations in OPENAI_PROMPT_SCENARIOS.items():
            for locale, item in translations.items():
                prompt = item["prompt"]
                print(f"Generating Chart: {scenario} ({locale})", flush=True)
                options = await generate_chart_options(prompt, client, settings)
                if options.get("type") == "view" and not options.get("children"):
                    raise ValueError(f"Chart {scenario} ({locale}) has a view without child marks")
                chart_results[prompt_key(prompt)] = options

        for locale, prompt in (("zh-cn", INFOGRAPHIC_LLM_PROMPT), ("en-us", INFOGRAPHIC_LLM_PROMPT_EN)):
            print(f"Generating Infographic: {locale}", flush=True)
            stream = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": infographic.system_prompt},
                    {"role": "user", "content": prompt},
                ],
                stream=True,
            )
            chunks = []
            async for event in stream:
                chunks.append(event.choices[0].delta.content or "")
            infographic_results[prompt_key(prompt)] = "".join(chunks).strip()
    finally:
        await client.close()

    output_dir = RESOURCES_PATH / "llm"
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, results in (("chart", chart_results), ("infographic", infographic_results)):
        path = Path(output_dir / f"{name}.json")
        path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {path} ({len(results)} prompts)")


if __name__ == "__main__":
    asyncio.run(main())
