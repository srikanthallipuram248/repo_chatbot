from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from src.core.logging import get_logger

logger = get_logger(__name__)

from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


@dataclass(slots=True)
class DependencyAnalysis:

    modules: int

    internal_imports: int

    external_imports: int

    dependency_graph: dict[str, list[str]]

    reverse_dependency_graph: dict[str, list[str]]

    circular_dependencies: list[list[str]]

    most_connected_modules: list[str]

    leaf_modules: list[str]

    isolated_modules: list[str]

    dependency_count: int

    average_dependencies_per_module: float

    max_dependencies: int

    most_dependent_module: str | None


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

        # -------------------------------------------------
        # Build dependency graph
        # -------------------------------------------------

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

        # -------------------------------------------------
        # Dependency Statistics
        # -------------------------------------------------

        dependency_count = sum(
            len(dependencies)
            for dependencies in graph.values()
        )

        average_dependencies = (
            round(
                dependency_count / len(graph),
                2,
            )
            if graph
            else 0.0
        )

        max_dependencies = 0
        most_dependent_module = None

        for module, dependencies in graph.items():

            if len(dependencies) > max_dependencies:

                max_dependencies = len(dependencies)

                most_dependent_module = module

        # -------------------------------------------------
        # Reverse dependency graph
        # -------------------------------------------------

        reverse_graph: dict[str, list[str]] = defaultdict(list)

        for module, dependencies in graph.items():

            for dependency in dependencies:
                reverse_graph[dependency].append(module)

        # -------------------------------------------------
        # Most connected modules
        # -------------------------------------------------

        connectivity: dict[str, int] = {}

        for module in graph:

            connectivity[module] = (
                len(graph[module])
                + len(reverse_graph.get(module, []))
            )

        most_connected_modules = sorted(
            connectivity,
            key=connectivity.get,
            reverse=True,
        )[:10]

        # -------------------------------------------------
        # Leaf modules
        # -------------------------------------------------

        leaf_modules = sorted(
            [
                module
                for module, dependencies in graph.items()
                if len(dependencies) == 0
            ]
        )

        # -------------------------------------------------
        # Isolated modules
        # -------------------------------------------------

        isolated_modules = sorted(
            [
                module
                for module in graph
                if (
                    len(graph[module]) == 0
                    and len(reverse_graph.get(module, [])) == 0
                )
            ]
        )

        # -------------------------------------------------
        # Circular dependency detection
        # -------------------------------------------------

        circular_dependencies: list[list[str]] = []

        def dfs(
            node: str,
            visited: set[str],
            stack: list[str],
        ) -> None:

            visited.add(node)
            stack.append(node)

            for dependency in graph.get(node, []):

                if dependency not in graph:
                    continue

                if dependency not in visited:

                    dfs(
                        dependency,
                        visited,
                        stack,
                    )

                elif dependency in stack:

                    cycle = stack[
                        stack.index(dependency):
                    ] + [dependency]

                    if cycle not in circular_dependencies:
                        circular_dependencies.append(cycle)

            stack.pop()

        visited: set[str] = set()

        for module in graph:

            if module not in visited:

                dfs(
                    module,
                    visited,
                    [],
                )

        logger.info(
            (
                "Dependency analysis completed | "
                "modules=%d "
                "dependencies=%d "
                "cycles=%d"
            ),
            len(parsed_modules),
            dependency_count,
            len(circular_dependencies),
        )

        # -------------------------------------------------
        # Return analysis
        # -------------------------------------------------

        return DependencyAnalysis(
            modules=len(parsed_modules),
            internal_imports=internal_imports,
            external_imports=external_imports,

            dependency_count=dependency_count,
            average_dependencies_per_module=average_dependencies,
            max_dependencies=max_dependencies,
            most_dependent_module=most_dependent_module,

            dependency_graph=dict(graph),
            reverse_dependency_graph=dict(reverse_graph),
            circular_dependencies=circular_dependencies,
            most_connected_modules=most_connected_modules,
            leaf_modules=leaf_modules,
            isolated_modules=isolated_modules,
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