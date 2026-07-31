from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)


class ImportParser:
    """
    Parses Python import statements into ParsedImport models.
    """

    def parse(
        self,
        tree: ast.AST,
    ) -> list[ParsedImport]:

        imports: list[ParsedImport] = []

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):
                imports.extend(
                    self._parse_import(node)
                )

            elif isinstance(node, ast.ImportFrom):
                imports.extend(
                    self._parse_import_from(node)
                )

        return imports

    @staticmethod
    def _parse_import(
        node: ast.Import,
    ) -> list[ParsedImport]:

        return [
            ParsedImport(
                module=alias.name,
                alias=alias.asname,
                is_relative=False,
            )
            for alias in node.names
        ]

    @staticmethod
    def _parse_import_from(
        node: ast.ImportFrom,
    ) -> list[ParsedImport]:

        module = node.module or ""

        prefix = "." * node.level

        return [
            ParsedImport(
                module=f"{prefix}{module}.{alias.name}".rstrip("."),
                alias=alias.asname,
                is_relative=node.level > 0,
            )
            for alias in node.names
        ]