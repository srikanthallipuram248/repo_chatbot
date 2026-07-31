from __future__ import annotations

import json
from dataclasses import asdict

from src.modules.repositories.analysis.architecture_analyzer import (
    ArchitectureAnalysis
)
from src.modules.repositories.analysis.dependency_analyzer import (
    DependencyAnalysis
)

from src.modules.repositories.analysis.framework_analyzer import (
    FrameworkAnalysis
)

from src.modules.repositories.analysis.health_analyzer import (
    HealthAnalysis
)

from src.modules.repositories.analysis.language_analyzer import (
    LanguageAnalysis
)

from src.modules.repositories.analysis.statistics_analyzer import (
    StatisticsAnalysis
)

class AISummaryGenerator:
    """
    Builds the prompt used by the LLM to generate
    a repository summary.

    This class is responsible only for prompt construction.
    It never calls an LLM.
    """

    def build_prompt(
        self,
        repository_name: str,
        statistics: StatisticsAnalysis,
        languages: LanguageAnalysis,
        frameworks: FrameworkAnalysis,
        architecture: ArchitectureAnalysis,
        dependencies: DependencyAnalysis,
        health: HealthAnalysis,
    ) -> str:

        sections = {
            "Repository Name": repository_name,
            "Statistics": asdict(statistics),
            "Languages": asdict(languages),
            "Frameworks": asdict(frameworks),
            "Architecture": asdict(architecture),
            "Dependencies": asdict(dependencies),
            "Health": asdict(health),
        }

        prompt = [
            "You are an expert software architect.",
            "",
            "Analyze the repository metadata below and generate a professional repository report.",
            "",
        ]

        for title, data in sections.items():

            prompt.append(f"{title}:")

            if isinstance(data, str):
                prompt.append(data)
            else:
                prompt.append(
                    json.dumps(
                        data,
                        indent=2,
                    )
                )

            prompt.append("")

        prompt.extend(
            [
                "Generate the report using the following sections:",
                "",
                "1. Repository Overview",
                "2. Repository Purpose",
                "3. Technology Stack",
                "4. Architecture Summary",
                "5. Main Modules",
                "6. API Layer",
                "7. Database Layer",
                "8. Strengths",
                "9. Weaknesses",
                "10. Improvement Suggestions",
                "",
                "Rules:",
                "- Keep the report concise.",
                "- Use professional language.",
                "- Base conclusions only on the provided metadata.",
                "- Do not invent missing information.",
                "- Use bullet points where appropriate.",
                "- The report should be suitable for an enterprise dashboard.",
            ]
        )

        return "\n".join(prompt)
    