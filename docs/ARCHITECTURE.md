# Architecture and walkthrough

Match textual identifiers against an explicit category policy, hold contradictory records and patch only approved category cells into a separate XLSX package.

Target + source + policy → match and classify → approved cell patch → preservation proof → review workbook

## Key choices

Patch worksheet XML within a deliberately narrow workbook contract. Reject unsupported structures instead of promising general Excel compatibility.

## Reproduce and inspect

Run the README commands. Inspect the generated review.html and underlying JSON/database/workbook. One approved change: cell B2. Existing values remain intact, one conflicting match stays blank and eight unrelated ZIP members remain byte-identical.

Repeat the same output path: the demo refuses it. Review the negative tests for malformed input and conflicting data.

## Limits

Plain XLSX only. Formulas, macros, defined names, merged cells and external relationships are rejected. Source files remain unchanged; this is not a general workbook repair tool.
