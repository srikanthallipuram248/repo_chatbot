from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_function import (
    ParsedFunction,
)


class FunctionParser:
    """
    Parses Python functions into language-independent ParsedFunction models.
    """

    def parse(
        self,
        tree: ast.Module,
        source: str,
    ) -> list[ParsedFunction]:

        functions: list[ParsedFunction] = []

        for node in tree.body:

            if not isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            ):
                continue

            functions.append(
                self.parse_node(
                    node=node,
                    source=source,
                    is_method=False,
                )
            )

        return functions

    def parse_node(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        source: str,
        *,
        is_method: bool,
    ) -> ParsedFunction:
        """
        Parse a single function or method.
        """

        decorators = self._get_decorators(node)

        return ParsedFunction(
            name=node.name,
            line=node.lineno,
            arguments=self._get_arguments(node),
            decorators=decorators,
            return_type=self._get_return_type(node),
            is_async=isinstance(
                node,
                ast.AsyncFunctionDef,
            ),
            is_method=is_method,
            docstring=ast.get_docstring(node),
            source_code=ast.get_source_segment(
                source,
                node,
            ),
            metadata={
                "is_generator": str(
                    self._is_generator(node)
                ),
                "is_staticmethod": str(
                    "staticmethod" in decorators
                ),
                "is_classmethod": str(
                    "classmethod" in decorators
                ),
                "is_property": str(
                    "property" in decorators
                ),
            },
        )

    @staticmethod
    def _get_arguments(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> list[str]:

        arguments: list[str] = []

        arguments.extend(
            arg.arg
            for arg in node.args.posonlyargs
        )

        arguments.extend(
            arg.arg
            for arg in node.args.args
        )

        if node.args.vararg:
            arguments.append(
                f"*{node.args.vararg.arg}"
            )

        arguments.extend(
            arg.arg
            for arg in node.args.kwonlyargs
        )

        if node.args.kwarg:
            arguments.append(
                f"**{node.args.kwarg.arg}"
            )

        return arguments

    @staticmethod
    def _get_decorators(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> list[str]:

        decorators: list[str] = []

        for decorator in node.decorator_list:

            if isinstance(
                decorator,
                ast.Name,
            ):
                decorators.append(
                    decorator.id,
                )

            elif isinstance(
                decorator,
                ast.Attribute,
            ):
                decorators.append(
                    decorator.attr,
                )

            elif isinstance(
                decorator,
                ast.Call,
            ):

                if isinstance(
                    decorator.func,
                    ast.Name,
                ):
                    decorators.append(
                        decorator.func.id,
                    )

                elif isinstance(
                    decorator.func,
                    ast.Attribute,
                ):
                    decorators.append(
                        decorator.func.attr,
                    )

        return decorators

    @staticmethod
    def _get_return_type(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> str | None:

        if node.returns is None:
            return None

        try:
            return ast.unparse(
                node.returns,
            )
        except Exception:
            return None

    @staticmethod
    def _is_generator(
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> bool:

        return any(
            isinstance(
                child,
                (
                    ast.Yield,
                    ast.YieldFrom,
                ),
            )
            for child in ast.walk(node)
        )