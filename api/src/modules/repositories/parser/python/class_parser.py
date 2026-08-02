from __future__ import annotations

import ast

from src.modules.repositories.parser.models.parsed_class import (
    ParsedClass,
)
from src.modules.repositories.parser.models.parsed_function import (
    ParsedFunction,
)
from src.modules.repositories.parser.python.function_parser import (
    FunctionParser,
)


class ClassParser:
    """
    Parses Python class definitions into ParsedClass models.
    """

    def __init__(
        self,
        function_parser: FunctionParser | None = None,
    ) -> None:
        self._function_parser = (
            function_parser or FunctionParser()
        )

    def parse(
        self,
        tree: ast.AST,
        source: str,
    ) -> list[ParsedClass]:

        classes: list[ParsedClass] = []

        for node in ast.walk(tree):

            if not isinstance(node, ast.ClassDef):
                continue

            classes.append(
                ParsedClass(
                    name=node.name,
                    line=node.lineno,
                    base_classes=self._get_base_classes(node),
                    decorators=self._get_decorators(node),
                    methods=self._get_methods(
                        node,
                        source,
                    ),
                    attributes=self._get_attributes(node),
                    docstring=ast.get_docstring(node),
                    source_code=ast.get_source_segment(
                        source,
                        node,
                    ),
                    metadata={
                        "is_dataclass": str(
                            "dataclass"
                            in self._get_decorators(node)
                        ),
                        "is_abstract": str(
                            "ABC"
                            in self._get_base_classes(node)
                        ),
                    },
                )
            )

        return classes

    @staticmethod
    def _get_base_classes(
        node: ast.ClassDef,
    ) -> list[str]:

        base_classes: list[str] = []

        for base in node.bases:

            if isinstance(base, ast.Name):
                base_classes.append(base.id)

            elif isinstance(base, ast.Attribute):
                base_classes.append(base.attr)

            elif isinstance(base, ast.Call):

                if isinstance(base.func, ast.Name):
                    base_classes.append(base.func.id)

                elif isinstance(base.func, ast.Attribute):
                    base_classes.append(base.func.attr)

        return base_classes

    @staticmethod
    def _get_decorators(
        node: ast.ClassDef,
    ) -> list[str]:

        decorators: list[str] = []

        for decorator in node.decorator_list:

            if isinstance(decorator, ast.Name):
                decorators.append(decorator.id)

            elif isinstance(decorator, ast.Attribute):
                decorators.append(decorator.attr)

            elif isinstance(decorator, ast.Call):

                if isinstance(decorator.func, ast.Name):
                    decorators.append(decorator.func.id)

                elif isinstance(decorator.func, ast.Attribute):
                    decorators.append(decorator.func.attr)

        return decorators

    def _get_methods(
        self,
        node: ast.ClassDef,
        source: str,
    ) -> list[ParsedFunction]:

        methods: list[ParsedFunction] = []

        for child in node.body:

            if not isinstance(
                child,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            ):
                continue

            methods.append(
                self._function_parser.parse_node(
                    child,
                    source,
                    is_method=True,
                )
            )

        return methods

    @staticmethod
    def _get_attributes(
        node: ast.ClassDef,
    ) -> list[str]:

        attributes: list[str] = []

        for child in node.body:

            if isinstance(child, ast.Assign):

                for target in child.targets:

                    if isinstance(target, ast.Name):
                        attributes.append(target.id)

            elif isinstance(child, ast.AnnAssign):

                if isinstance(child.target, ast.Name):
                    attributes.append(child.target.id)

        return attributes