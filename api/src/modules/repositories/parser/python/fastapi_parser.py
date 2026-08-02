from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_api import (
    ParsedAPI,
)


class FastAPIParser:
    """
    Parse FastAPI endpoints into ParsedAPI models.
    """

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

            if api is not None:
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
                metadata={
                    "router": self._extract_router(
                        decorator,
                    ),
                    "summary": self._extract_keyword(
                        decorator,
                        "summary",
                    ),
                    "response_model": self._extract_keyword(
                        decorator,
                        "response_model",
                    ),
                    "operation_id": self._extract_keyword(
                        decorator,
                        "operation_id",
                    ),
                    "tags": self._extract_tags(
                        decorator,
                    ),
                },
            )

        return None

    @staticmethod
    def _extract_path(
        decorator: ast.Call,
    ) -> str:

        if not decorator.args:
            return ""

        arg = decorator.args[0]

        if isinstance(arg, ast.Constant):
            return str(arg.value)

        return ""

    @staticmethod
    def _extract_router(
        decorator: ast.Call,
    ) -> str | None:

        if isinstance(
            decorator.func,
            ast.Attribute,
        ):

            if isinstance(
                decorator.func.value,
                ast.Name,
            ):
                return decorator.func.value.id

        return None

    @staticmethod
    def _extract_keyword(
        decorator: ast.Call,
        name: str,
    ) -> str | None:

        for keyword in decorator.keywords:

            if keyword.arg != name:
                continue

            if isinstance(
                keyword.value,
                ast.Constant,
            ):
                return str(keyword.value.value)

        return None

    @staticmethod
    def _extract_tags(
        decorator: ast.Call,
    ) -> str | None:

        for keyword in decorator.keywords:

            if keyword.arg != "tags":
                continue

            if isinstance(
                keyword.value,
                (
                    ast.List,
                    ast.Tuple,
                ),
            ):

                values = []

                for item in keyword.value.elts:

                    if isinstance(
                        item,
                        ast.Constant,
                    ):
                        values.append(
                            str(item.value)
                        )

                return ", ".join(values)

        return None