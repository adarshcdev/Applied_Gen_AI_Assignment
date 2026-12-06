# Follow-ups done (item it_4a62768f)

Every number below comes from `eval/results/SUMMARY.md`, which `eval/summarize.py` renders from the result files.
No LLM call was made on 30 Nov; the LLM work (per-variant consistency, E8 run 3) ran on 28 Nov.

## 1. FR/NFR mapping now follows the brief
- `eval/summarize.py` §1 and `docs/LLD.md` §5 use the brief's definitions. Cited answers and memory moved out of FR5 (A5 guardrails / E4–E5).

| Req | Brief | Evidence | Verdict |
|---|---|---|---|
| FR1 | ingests >= 100 PDFs + PPTs | inventory 150 docs (121 PDF + 29 PPTX); 150 ingested, 0 failed | PASS |
| FR2 | text, tables and images all searchable | one worked example per modality with source (t02 / b02 / i02, each top-1 = gold page); hybrid R@5 text 0.583 / table 0.75 / image 0.833 | PASS |
| FR3 | P95 end-to-end < 90 s | P50 32.3 s, P95 43.7 s (n = 36) | PASS |
| FR4 | DoS + guardrails add < 6 s (with vs without) | stub-LLM with vs without guards: P50 131.7 vs 112.4 ms (+19.3 ms); guard time in the 36 real requests: P95 89.5 ms; burst of 30 requests -> 10 ok / 20 rate-limited | PASS |
| FR5 | prompts are self-improving | loop implemented, 3 logged dev runs, no prompt beat its seed | PARTIAL |
| NFR1 | >= 5 runs per query, identical retrieved items and answers | all 5 variants: 100 % / 100 % (8 test questions x 5 runs) | PASS |
| NFR2 | token-optimised vs naive | 1,778 vs 297,129 tokens for whole documents (-99.4 %); vs pages -3.4 % | PASS |

## 2. E8 run 3: critique-and-rewrite on the production jinja2 prompt (new `eval/e8_critique.py`)
- **Method:** only the *Rules* block was rewritten, scored on dev only. Metric: 0.5 x correctness + 0.5 x citation pass − 0.5 x over-refusal. The critic never saw reference answers, and every candidate passed the leak check.
- **Result:** seed 0.9167 vs iterations 1, 2, 3 at 0.900, 0.900, 0.9167, so the seed was kept (`prompts/optimized_jinja2.j2` is identical to `prompts/jinja2.j2`). No test before/after was run, because it would re-measure the same prompt. The seed's test numbers are the E7 jinja2 row: correctness 0.738, faithfulness 0.941, refusal rate 0.19, 4/21 over-refusals.
- **Why it could not help:** the over-refusal it targets does not occur on dev (0 of 15; both dev refusals were correct abstentions).
- **Process fix:** the temperature-0 critic repeated itself when the parent did not change, so it was switched to temperature 0.7 with fixed seeds. The duplicate attempts are kept in `e8_run3_discarded_duplicates.json`.
- **Log:** runs 1 (voided for leakage), 2 (GEPA, 7 proposals) and 3 are all in `self_improvement_log.json` (`run3` key).

## 3. Consistency per prompt variant (E6, `consistency:<variant>`)
- zero_shot, fstring, three_shot, react: 8 test questions x 5 runs each, cache off (160 answers). Every variant gave 100 % identical retrieved ids and 100 % identical answers (jinja2 was measured earlier and is also 100/100).
- The Consistency column is filled in the E7 benchmark table (SUMMARY §8).

## 4. Report and notebook
- `report/REPORT_DRAFT.md`: §6–§9 regenerated from the results by the new `eval/fill_report.py`. That covers final E2/E3 (the pre-fix numbers were stale), E4–E9, the brief's FR/NFR table, E8 runs 1–3 and the failure table. The draft note, the abstract's hint numbers and the routing bullet are also updated.
  - Left for the group: `<<GROUP TO WRITE>>` (abstract, lessons, conclusion, members, interpretations) and the Colab-only `<<TODO: hybrid+rerank row>>`.
- `notebooks/build_notebook.py` → `notebooks/PartA_Multimodal_RAG.ipynb`: the result cells load the saved results (per-variant consistency, E8 runs 2–3 tables, NFR2 whole-document tokens, a fixed E4 scorecard row). Run steps are updated for `RUN_EXPERIMENTS=True`.
  - It was executed locally top to bottom with `RUN_EXPERIMENTS=False` and Ollama down, and saved with outputs: 0 errors. Demo answers were skipped (LLM unavailable), and the guardrail demo refused all 3 cases before any LLM call.

## Headline numbers (unchanged by these follow-ups except where noted)
- **Retrieval** (bge_base, hybrid, all 36): R@1 0.611, R@5 0.722, MRR 0.677; text-only dense MRR 0.203.
- **Production answers** (jinja2, test): correctness 0.738, faithfulness 0.941, refusal rate 0.19. Best variant: three_shot at 0.833. Judge vs manual labels κ 0.691.
- **Guardrails:** E9 21/22 pass.
- **Requirements:** FR3 P95 43.7 s; FR4 guards P95 89.5 ms; NFR1 100 % for all 5 variants (new); FR5 PARTIAL (new framing).

## Files changed (30 Nov)
`eval/summarize.py`, `eval/results/SUMMARY.md`, `eval/fill_report.py` (new), `report/REPORT_DRAFT.md`,
`notebooks/build_notebook.py`, `notebooks/PartA_Multimodal_RAG.ipynb`, `eval/results/self_improvement_log.json`
(run3 key), `eval/results/e6_nonfunctional.json` (consistency_by_variant), this file. On 28 Nov: `docs/LLD.md` §5,
`eval/e6_nonfunctional.py` (per-variant consistency), `eval/e8_critique.py` (new), the new results files
`answers_e6_consistency_{zero_shot,fstring,three_shot,react}.jsonl`, `e8_run3_dev.jsonl`, `e8_run3_candidates.jsonl`,
`e8_run3_discarded_duplicates.json` and `prompts/optimized_jinja2.j2` (== seed).
The venv also gained nbclient, nbconvert, ipykernel and matplotlib, used only to execute the notebook here.

## Not done / risks
- FR4 with vs without on the real LLM (ABBA order) was not re-run, for lack of LLM time. FR4 rests on the stub with/without run plus the guards' own time inside real requests; the grouped real-LLM pairs were voided by Ollama's prompt cache.
- The hybrid+rerank row is still Colab-only.
- The golden set and manual labels are drafts the students must verify. Tests: 30 passed, 1 skipped.
