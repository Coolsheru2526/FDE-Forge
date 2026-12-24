# Prompt template library (Challenge 1)

Each template is one .md file. Use {curly} placeholders for the parts that change.
Every template must have the six parts as headings:
## Role, ## Context, ## Task, ## Constraints, ## Examples, ## Output contract

| File | Use it to | Placeholders it must have | Status |
|---|---|---|---|
| refactor_one_function.md | Refactor one named function without changing behaviour | {file} {function} {lines} {test_file} {goal} | Done (example, used in Lab B) |
| explain_code.md | Ask Chat to explain a function line by line | {file} {function} {lines} | To do |
| debug_failing_test.md | Ask Chat why one named test fails, before any fix | {test_name} {error} {file} | To do |
| generate_validator.md | Generate a row validator from a schema and rules | {schema} {rules} {file} {function} | To do |

Check: python -m pytest -q -k k1   (expected at the end: 4 passed)
The answer prompts (answer_v1.md, answer_v2.md, grounded_answer.md) live one folder up, in prompts/.
