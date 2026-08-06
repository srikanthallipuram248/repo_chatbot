from __future__ import annotations


class RepositoryPrompt:
    """
    Repository AI prompts.

    All repository-related prompts are centralized here to keep the
    codebase simple and easy to maintain.
    """

    @staticmethod
    def explain_file(
        *,
        file_path: str,
        content: str,
    ) -> str:

        return f"""
You are an expert Software Architect and Senior Developer.

Analyze the following repository file.

File:
{file_path}

Source Code:
{content}

Provide your response using the following sections.

# Purpose

Explain what this file is responsible for.

# Responsibilities

List the major responsibilities.

# Workflow

Explain how execution flows.

# Main Classes

Describe important classes.

# Main Functions

Describe important functions.

# External Dependencies

List imported libraries and frameworks.

# Potential Issues

Mention possible bugs or design problems.

# Suggestions

Suggest improvements.

Keep the explanation concise, technical and professional.
"""

    @staticmethod
    def explain_function(
        *,
        file_path: str,
        function_name: str,
        content: str,
    ) -> str:

        return f"""
You are an expert Software Engineer.

Explain this function.

File:
{file_path}

Function:
{function_name}

Source Code:
{content}

Return:

# Purpose

# Parameters

# Return Value

# Workflow

# Time Complexity

# Possible Edge Cases

# Suggested Improvements
"""

    @staticmethod
    def explain_class(
        *,
        file_path: str,
        class_name: str,
        content: str,
    ) -> str:

        return f"""
You are an experienced Software Architect.

Analyze this class.

File:
{file_path}

Class:
{class_name}

Source Code:
{content}

Return:

# Purpose

# Responsibilities

# Public Methods

# Private Methods

# Dependencies

# Design Pattern

# Improvements
"""

    @staticmethod
    def generate_tests(
        *,
        file_path: str,
        content: str,
    ) -> str:

        return f"""
Generate production-quality unit tests.

File:
{file_path}

Code:
{content}

Requirements:

- Cover success cases
- Cover failure cases
- Cover edge cases
- Use the standard testing framework for the language
- Follow clean coding practices
"""

    @staticmethod
    def generate_docs(
        *,
        file_path: str,
        content: str,
    ) -> str:

        return f"""
Generate developer documentation.

File:
{file_path}

Code:
{content}

Include:

# Overview

# Architecture

# Public API

# Usage

# Example

# Notes
"""

    @staticmethod
    def review_code(
        *,
        file_path: str,
        content: str,
    ) -> str:

        return f"""
Perform a professional code review.

File:
{file_path}

Code:
{content}

Review:

# Code Quality

# Readability

# Maintainability

# Performance

# Security

# Bugs

# Best Practices

# Overall Score (1-10)
"""

    @staticmethod
    def refactor_code(
        *,
        file_path: str,
        content: str,
    ) -> str:

        return f"""
Refactor this code while preserving functionality.

File:
{file_path}

Code:
{content}

Goals:

- Improve readability
- Reduce duplication
- Follow SOLID principles
- Improve naming
- Improve performance where appropriate

Return the refactored code with explanations.
"""