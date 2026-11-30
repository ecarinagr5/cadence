"""Smoke test: the package and its core dependencies import correctly."""


def test_package_imports() -> None:
    import langgraph  # noqa: F401
    import pydantic  # noqa: F401

    import cadence  # noqa: F401
