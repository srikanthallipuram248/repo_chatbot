from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_api import (
    ParsedAPI,
)


class FastAPIParser:

    METHODS = frozenset(
        {
            "get",
            "post",
            "put",
            "delete",
            "patch",
            "options",
            "head",
        }
    )

    def parse(
        self,
        tree: ast.AST,
        source: str,
    ) -> list[ParsedAPI]:

        apis: list[ParsedAPI] = []

        for node in ast.walk(tree):

            if not isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            ):
                continue

            api = self._parse_endpoint(
                node,
                source,
            )

            if api:
                apis.append(api)

        return apis

    def _parse_endpoint(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        source: str,
    ) -> ParsedAPI | None:

        for decorator in node.decorator_list:

            if not isinstance(
                decorator,
                ast.Call,
            ):
                continue

            if not isinstance(
                decorator.func,
                ast.Attribute,
            ):
                continue

            method = decorator.func.attr.lower()

            if method not in self.METHODS:
                continue

            return ParsedAPI(
                method=method.upper(),
                path=self._extract_path(
                    decorator,
                ),
                function_name=node.name,
                line=node.lineno,
                source_code=ast.get_source_segment(
                    source,
                    node,
                ),
            )

        return None

    @staticmethod
    def _extract_path(
        decorator: ast.Call,
    ) -> str:

        if not decorator.args:
            return ""

        arg = decorator.args[0]

        if isinstance(
            arg,
            ast.Constant,
        ):
            return str(arg.value)

        return ""