# Explain this demonstration

## Problem → mechanism → evidence

Roster maintainers need to fill approved category cells while preserving existing entries and the workbook package outside those cells.

demo.py generates plain synthetic XLSX inputs and a manifest. workflow.py normalizes IDs, checks allowed categories, holds source conflicts and preserves existing categories unless update_existing is explicitly enabled. xlsx_io.py validates the package and patches only approved worksheet cell XML into a new ZIP package, then verifies untouched members and cells.

## Walk through the example

Use the README commands with invented inputs. Inspect both the main output and the audit/trace before describing the result.

SYN-001 receives DEMO-A in B2; SYN-002 retains Existing; conflicting SYN-003 stays blank. The audit reports eight unchanged ZIP members and only B2 as approved for modification. All input hashes remain unchanged.

## Why the checks matter

Conflicting/missing IDs, existing-value policy, unsupported or malformed ZIP/XML, formulas, sparse cell coordinates, literal-string handling and output/audit collisions. A rejection is an expected outcome when information is ambiguous or the adapter cannot preserve its contract. The demonstration does not silently grant business authority to a generated result.

## Interview framing

Describe this as a newly AI-assisted local reconstruction and verification of a source-backed concept. Explain the observed behavior above, then state the concrete limits below. Keep any separately evidenced historical contribution distinct from this assisted work; do not claim sole authorship of unverified academic/template material.

Supports a deliberately small plain-XLSX subset. Formulas, macros, external relationships, merged cells, defined names and rich workbook features are rejected. This is not a general Excel editor. It needs an explicit category policy, secure review and approved business data before operational use.
