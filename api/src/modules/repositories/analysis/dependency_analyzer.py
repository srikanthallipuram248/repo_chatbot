from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


@dataclass(slots=True)
class DependencyAnalysis:
    """
    Repository dependency analysis result.
    """

    modules: int
    internal_imports: int
    external_imports: int
    dependency_graph: dict[str, list[str]]


class DependencyAnalyzer:
    """
    Analyze dependencies between parsed modules.
    """

    def analyze(
        self,
        parsed_modules: list[ParsedModule],
    ) -> DependencyAnalysis:

        graph: dict[str, list[str]] = defaultdict(list)

        known_modules = self._build_module_lookup(
            parsed_modules,
        )

        internal_imports = 0
        external_imports = 0

        for module in parsed_modules:

            module_key = self._get_module_key(
                module,
            )

            dependencies = sorted(
                set(
                    self._extract_dependencies(
                        module.imports,
                    )
                )
            )

            graph[module_key] = dependencies

            for dependency in dependencies:

                if dependency in known_modules:
                    internal_imports += 1
                else:
                    external_imports += 1

        return DependencyAnalysis(
            modules=len(parsed_modules),
            internal_imports=internal_imports,
            external_imports=external_imports,
            dependency_graph=dict(graph),
        )

    @staticmethod
    def _build_module_lookup(
        parsed_modules: list[ParsedModule],
    ) -> set[str]:

        modules: set[str] = set()

        for module in parsed_modules:

            key = module.file_path or module.module_name

            if key:
                modules.add(key)

            if module.module_name:
                modules.add(module.module_name)

        return modules

    @staticmethod
    def _get_module_key(
        module: ParsedModule,
    ) -> str:

        return module.file_path or module.module_name

    @staticmethod
    def _extract_dependencies(
        imports: list[ParsedImport],
    ) -> list[str]:

        dependencies: list[str] = []

        for parsed_import in imports:

            if parsed_import.module:
                dependencies.append(
                    parsed_import.module,
                )

        return dependencies