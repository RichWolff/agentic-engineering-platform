# Editable Python examples

Each kind has a module and behavior-test template stored as .py.txt package data.
The module-name placeholder is replaced only after name validation. Imports,
types and docstrings are ordinary Python; there is no template execution engine.

Tool and agent examples use Pydantic AI ToolRegistry and TestModel. Other examples
execute pure or explicitly synthetic local work. Tests in tests/generation copy
the app to an independent temporary project and execute each generated test.
Keep these resources included in built wheels and source-template copies.

[Parent guide](../README.md).
