# Workbook category reconciliation

A category update should not silently change existing decisions or damage unrelated workbook content.

Match textual identifiers against an explicit category policy, hold contradictory records and patch only approved category cells into a separate XLSX package.

**Observed synthetic example:** One approved change: cell B2. Existing values remain intact, one conflicting match stays blank and eight unrelated ZIP members remain byte-identical.

![Generated review output](docs/review.png)

## Try the example

Python 3.12 is the tested interpreter. Install openpyxl==3.1.5 in an isolated environment before running; offline setup can use a local wheel cache.

From this folder, install the pinned dependency with `python -m pip install -r requirements.txt` (or `python -m pip install --no-index --find-links /path/to/wheels -r requirements.txt` for offline setup).

```sh
python -B -m unittest discover -s tests -v
python demo_review.py --output demo-output/new-review
```

Open `demo-output/new-review/review.html` locally. Choose a fresh directory for each run. A checked-in [example report](examples/review.html) can also be downloaded and opened in a browser. All data is invented.

## Design

```text
Target + source + policy → match and classify → approved cell patch → preservation proof → review workbook
```

Patch worksheet XML within a deliberately narrow workbook contract. Reject unsupported structures instead of promising general Excel compatibility.

## Verification

14 tests passed on the reviewed version. The suite includes negative inputs, preservation/rollback behavior where applicable, literal HTML handling and refusal to overwrite a demo output. The end-to-end example above was executed and inspected. [Architecture and walkthrough](docs/ARCHITECTURE.md).

## Scope and provenance

Plain XLSX only. Formulas, macros, defined names, merged cells and external relationships are rejected. Source files remain unchanged; this is not a general workbook repair tool.

This is a new AI-assisted portfolio implementation derived from a source-backed workflow concept. Historical contribution and new portfolio work are distinct. No real employer records, original source files, credentials or operational systems are included. No license is assigned; publication and reuse rights require the owner's confirmation. Development assistance is not a claim of sole personal implementation.

## Documentation

- [Explanation and live-demo guide](docs/EXPLAIN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Production limitations](docs/PRODUCTION-LIMITATIONS.md)
- [Provenance and distribution](docs/PROVENANCE.md)
