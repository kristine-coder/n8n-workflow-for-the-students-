# Where should I study? An n8n + AI city classifier

An n8n workflow that reads PDFs about cities and uses a language model to decide how student-friendly each city is for **international students**.

Hands on AI, Empirical Lab, DHBW Karlsruhe, graded assignment (presentation on 7 December 2026).

![Pipeline](presentation/preview/slide6.png)

## Result

The model gave the same class as our own expectation (written down before the run) for **13 of 14 PDFs (93%)**.

| Rank | City | Score (0-3) |
|---|---|---|
| 1 | Krakow, Leipzig, Vienna | 3.0 |
| 4 | Munich | 2.5 |
| 5 | Budapest, Dublin, Lisbon | 2.0 |
| 8 | Athens, Milan, Zurich | 1.0 |
| 11 | Portvale (invented) | 0.0 |

Full statistics: [`results/summary.md`](results/summary.md)

## How it works

```text
Manual Trigger -> Read PDFs -> Extract text -> Basic LLM Chain (+ OpenRouter model) -> Merge -> Edit Fields -> Switch -> save PDF into its class folder
                                                                                                          \-> results table (CSV)
```

Each PDF is rated on six criteria (housing, visa, language, transport, safety, jobs and support) with 2 / 1 / 0 / N points. The total decides one of five classes:
`very_student_friendly`, `partly_student_friendly`, `hardly_student_friendly`, `not_student_friendly`, `insufficient_information`.
Unexpected answers go to a `needs_review` folder, so no file is lost.

## Repository contents

| Folder | Content |
|---|---|
| [`docs/`](docs) | Step-by-step guide (n8n explained, every node), classes and criteria, the prompt, presentation outline |
| [`n8n/`](n8n) | The workflow, ready to import into n8n |
| [`pdfs/`](pdfs) | The 14 city PDFs (fictional profiles, no personal data) |
| [`city-profiles/`](city-profiles) | The same texts as plain text files |
| [`results/`](results) | Expected classes, model results, statistics summary |
| [`presentation/`](presentation) | Slides (PowerPoint), speaker notes (Word), slide previews |
| [`scripts/`](scripts) | Python helpers: create PDFs, build the workflow, analyse results, build the slides |

## Run it yourself

1. Install n8n (`npm install -g n8n`) and Python with `fpdf2`, `python-pptx`, `python-docx`.
2. `python scripts/make_pdfs.py` creates the PDFs and folders in `~/.n8n-files/cities/`.
3. Start n8n with `n8n start`, open http://localhost:5678 and import `n8n/city-classifier-workflow.json`.
4. Connect an OpenRouter API key in the node **OpenRouter Chat Model** (set a spending limit).
5. Click **Execute workflow**, then run `python scripts/analyze_results.py`.

Note: the file paths in the workflow contain the Windows user name `USER`. Change them in the file nodes, or change `CITIES_DIR` in `scripts/build_workflow.py` and rebuild.

Details: [`docs/00-step-by-step-guide.md`](docs/00-step-by-step-guide.md)
