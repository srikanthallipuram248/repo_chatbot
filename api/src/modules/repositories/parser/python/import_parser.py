from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)


class ImportParser:
    """
    Parses Python import statements into language-independent
    ParsedImport models.
    """

    def parse(
        self,
        tree: ast.AST,
    ) -> list[ParsedImport]:

        imports: list[ParsedImport] = []

        seen: set[tuple[str, str | None]] = set()

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                imports.extend(
                    self._parse_import(
                        node,
                        seen,
                    )
                )

            elif isinstance(node, ast.ImportFrom):

                imports.extend(
                    self._parse_import_from(
                        node,
                        seen,
                    )
                )

        return imports

    @staticmethod
    def _parse_import(
        node: ast.Import,
        seen: set[tuple[str, str | None]],
    ) -> list[ParsedImport]:

        results: list[ParsedImport] = []

        for alias in node.names:

            key = (
                alias.name,
                alias.asname,
            )

            if key in seen:
                continue

            seen.add(key)

            results.append(
                ParsedImport(
                    module=alias.name,
                    alias=alias.asname,
                    is_relative=False,
                    metadata={
                        "imported_name": alias.name,
                        "wildcard": "false",
                    },
                )
            )

        return results

    @staticmethod
    def _parse_import_from(
        node: ast.ImportFrom,
        seen: set[tuple[str, str | None]],
    ) -> list[ParsedImport]:

        results: list[ParsedImport] = []

        module = node.module or ""

        prefix = "." * node.level

        for alias in node.names:

            full_module = (
                f"{prefix}{module}.{alias.name}"
            ).rstrip(".")

            key = (
                full_module,
                alias.asname,
            )

            if key in seen:
                continue

            seen.add(key)

            results.append(
                ParsedImport(
                    module=full_module,
                    alias=alias.asname,
                    is_relative=node.level > 0,
                    metadata={
                        "imported_name": alias.name,
                        "parent_module": module,
                        "wildcard": str(
                            alias.name == "*"
                        ).lower(),
                    },
                )
            )

        return results