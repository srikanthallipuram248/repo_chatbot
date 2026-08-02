from __future__ import annotations

import json
from dataclasses import asdict

from src.modules.repositories.analysis.architecture_analyzer import (
    ArchitectureAnalysis,
)
from src.modules.repositories.analysis.dependency_analyzer import (
    DependencyAnalysis,
)
from src.modules.repositories.analysis.framework_analyzer import (
    FrameworkAnalysis,
)
from src.modules.repositories.analysis.health_analyzer import (
    HealthAnalysis,
)
from src.modules.repositories.analysis.language_analyzer import (
    LanguageAnalysis,
)
from src.modules.repositories.analysis.statistics_analyzer import (
    StatisticsAnalysis,
)


class AISummaryGenerator:
    """
    Enterprise Repository Summary Prompt Builder.

    Responsibilities
    ----------------
    - Convert repository analysis into an LLM prompt.
    - Keep prompts provider-independent.
    - Never invoke an LLM.
    - Never infer repository information.
    """

    def build_prompt(
        self,
        *,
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

        prompt: list[str] = [

            "You are a senior software architect and repository analysis expert.",

            "",

            (
                "Analyze ONLY the repository metadata provided below. "
                "Generate a professional technical report suitable for an "
                "enterprise engineering dashboard."
            ),

            "",

            (
                "The repository may use any programming language, framework, "
                "build system, architecture, or deployment model. "
                "Do not make language-specific assumptions."
            ),

            "",

            "Repository Metadata",
            "===================",
            "",
        ]

        for title, value in sections.items():

            prompt.append(f"{title}:")

            if isinstance(value, str):

                prompt.append(value)

            else:

                prompt.append(
                    json.dumps(
                        value,
                        indent=2,
                        ensure_ascii=False,
                    )
                )

            prompt.append("")

        prompt.extend(

            [

                "Generate the report using the following sections:",

                "",

                "1. Repository Overview",
                "2. Repository Purpose",
                "3. Primary Programming Languages",
                "4. Frameworks and Libraries",
                "5. Repository Structure",
                "6. Architecture Pattern",
                "7. Main Components",
                "8. API Layer (if detected)",
                "9. Database Layer (if detected)",
                "10. Dependency Analysis",
                "11. Repository Health",
                "12. Strengths",
                "13. Risks",
                "14. Improvement Suggestions",

                "",

                "Rules:",

                "- Use ONLY the supplied repository metadata.",
                "- Never invent files, folders, APIs, databases, services, frameworks, or implementation details.",
                "- Never guess technologies.",
                "- Never fabricate repository capabilities.",
                "- Never fabricate architecture patterns.",
                "- If information is unavailable, write 'Not detected.'",
                "- Base every conclusion on the provided metadata.",
                "- Keep explanations concise and technically accurate.",
                "- Prefer bullet points where appropriate.",
                "- Avoid marketing language.",
                "- Avoid repeating the same information.",
                "- Produce clean Markdown.",
                "- The report must be suitable for enterprise documentation.",
                "- The report must remain language-agnostic and framework-agnostic.",

                "",

                "Output Requirements:",

                "- Use Markdown headings.",
                "- Use bullet lists where appropriate.",
                "- Highlight important findings.",
                "- Keep the report well organized.",
                "- Do not include information outside the supplied metadata.",
            ]

        )

        return "\n".join(prompt)