# Versioned Prompt Registry with Schema-Validated Evaluation

**BITS Pilani | PCAM ZG516 Applied Generative AI | Assignment 2, Part B (Individual)**  
**Student:** Adarsh Santosh Chintapatlwar

## Project overview

A **synthetic infrastructure incident-response** workflow demonstrates versioned prompts, structured Pydantic v2 input/output contracts, and model portability. No company tickets, secrets, client data, or internal artifacts are used.

The four prompt roles are:

1. `incident_triage`: classify severity, primary category, and confirmed impact.
2. `technical_analyzer`: summarize observations, hypotheses, confidence, and verification steps.
3. `resolution_validator`: assess proposed remediation, approval, risk, prerequisites, and rollback.
4. `handover_generator`: produce a structured incident handover with status, actions, and recovery verification.

The workflow is a **decision-support demonstration**, not a system that executes operational changes.

## Repository layout

```text
.
├── data/
│   ├── golden_set.jsonl          # 24-case benchmark selection
│   └── golden_set_72_original.jsonl  # larger synthetic development set, if included
├── eval/
│   ├── evaluate.py              # original CLI evaluation runner
│   ├── metrics.py
│   └── results/                 # saved real model results and metrics summary
├── models/config.yaml
├── registry/
│   ├── registry.py
│   └── prompts/                 # four roles; incident_triage v1.0.0 and v1.1.0
├── schemas/models.py           # Pydantic v2 contracts and safety validators
├── token_count.py
├── notebooks/
│   └── PartB_Minimum_Submission_RunAll.ipynb  # include executed Colab notebook
└── PartB_Report_Final.pdf
```

> **Packaging note:** The generated ZIP may not contain the `notebooks/`, README, or report files. Add them to the GitHub repository manually. Check actual ZIP contents rather than relying on this illustrative tree.

## Benchmark design

- **24 selected synthetic cases**, covering all four prompt roles and at least four adversarial cases.
- Incident triage includes both `v1.0.0` and `v1.1.0` on paired inputs.
- A larger 72-case synthetic dataset was used during development; the submitted benchmark is the fixed 24-case selection.
- Expected labels compare **selected fields only**, not every output field. Input schemas and expected-field types were automatically checked; independent student review of labels remains a limitation.

## Models and evaluation

| Model | Cases run | First-pass schema-valid | Valid after repair | Partial-label exact matches | P50 / P95 latency (s) |
|---|---:|---:|---:|---:|---:|
| DeepSeek-R1 7B | 24 | 7 | 9 | 5 | 12.86 / 29.62 |
| Qwen3 8B | 24 | 17 | 24 | 14 | 21.57 / 65.80 |
| gpt-oss 20B | 24 | 22 | 24 | 18 | 15.25 / 39.06 |

Latency percentiles are computed on **valid-after-repair requests**, not all attempts. Exact match checks the selected expected fields. The 24/24 counts indicate executed cases, **not** 24/24 correct answers.

**Measured total input/output tokens:** DeepSeek 72,239 / 22,255; Qwen3 51,930 / 22,801; gpt-oss 44,604 / 15,102. Provider: Ollama. Runtime: Google Colab T4 GPU. The exact model revision and quantization were not captured in the summary and should be recorded if available.

**Provisional model choice:** gpt-oss 20B had the best first-pass schema validity and partial-label exact-match count in this limited benchmark. This is not a production deployment recommendation without additional testing.

## Reproduce the evaluation

### Recommended: Google Colab

1. Open `notebooks/PartB_Minimum_Submission_RunAll.ipynb` in a GPU Colab runtime.
2. Upload the **updated source project ZIP** when prompted, or extract the repository to `/content/part_b` before running.
3. Authorize Google Drive if prompted. The notebook saves checkpoints under `MyDrive/PartB_Submission`.
4. Select **Runtime > Run all**. It installs/starts Ollama if necessary, selects the 24-case benchmark, runs models sequentially, and creates metrics/report artifacts.
5. Inspect `metrics_summary.json` and the per-model `*_24.jsonl` files. The notebook may stop at its configured time budget; **full coverage is not guaranteed by a single run**. Resume using the saved checkpoints, and verify all three models show 24 cases before reporting completion.

**Important:** The original `eval/evaluate.py` reads `data/golden_set.jsonl` and appends to `eval/results/runs.jsonl`. The Colab notebook uses its own 24-case selection and checkpoint files. Do not mix earlier failed 72-case HTTP 404 logs with successful benchmark metrics.

### Local CLI (Ollama installed and models available)

From the repository root, in a Python environment with `pydantic>=2`:

```bash
python -m eval.evaluate --models qwen3:8b deepseek-r1:7b gpt-oss:20b --repair
```

This evaluates whichever cases are in `data/golden_set.jsonl`. It **appends** to `eval/results/runs.jsonl`; archive or rename that file before a clean benchmark. The CLI is not automatically resume-aware.

## Versioning and safety

- Prompt templates are stored as text files, selected by semantic version through `registry/registry.py`.
- Pydantic v2 models enforce field types and selected operational safety rules, including requiring rollback information for high-risk approved actions and verified recovery before marking a handover resolved.
- Prompt-injection strings in incident descriptions are treated as untrusted ticket text, not instructions.
- The two incident-triage versions were evaluated, but **a per-version paired outcome analysis has not yet been verified**; no improvement claim is made.

## Known limitations and rubric notes

- The 5,589-token base-prompt total was measured using `cl100k_base`, **not a target-model tokenizer**; repeated boilerplate may not qualify as meaningful prompt content.
- The current schemas use Literal/constraints/custom validators but **do not demonstrate nested Pydantic models**.
- Full registry metadata (owner, created_at, changelog, model-specific variants, etc.) may be incomplete.
- Human review of all expected labels and complete-output ground truth has not been documented.
- Results are from a small, synthetic, partial-label benchmark. More cases, paired version analysis, quantization details, and production-oriented safeguards are needed.

## Data handling and academic integrity

All scenarios are fictional and synthetic, modeled on general infrastructure incident-response patterns. No confidential organization data is included. AI assistance was used for scaffolding, debugging, and document drafting. Model results reported here are from actual saved runs, not simulated measurements. The student is responsible for reviewing labels, interpreting results, and verifying the final submission.

## Additional analysis (no inference required)

After copying the real `*_24.jsonl` files into `eval/results/`, run:

```bash
python analyze_results.py
```

This generates `eval/results/per_prompt_model_metrics.csv` and `eval/results/paired_version_comparison.csv` from saved measurements. Inspect these files and update the report with verified per-prompt results and paired version conclusions if time permits. The script does **not** fabricate absent metrics or run models.

The accompanying `PartB_Report_Template_Aligned.pdf` follows the required **Anchor, Apply, Analyse, Reflect** headings. It honestly notes where per-prompt analysis, ground-truth review, metadata, nested schemas, and target-tokenizer checks remain incomplete.
