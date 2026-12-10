# Фрагменты для проверки черновой разметки

Это выбранные ИИ фразы из обычных абзацев статей, а не из таблиц. Полный текст каждого блока доступен по `bid` в `data/papers/`. Вердикты и ссылки записаны в `data/submission/manual.jsonl`. При сверке используйте PDF издателя, поскольку переносы строк и колонок в машинном тексте могут отличаться.

| Утверждение | Блок, страница PDF | Ключевой фрагмент из блока |
|---|---|---|
| SCORE2025_01 | `b0113`, с. 5 | “accuracy varies by 1.5-10.6% on AGIEval and 1.3- 15.2% on MMLU-Pro, even when excluding the outlier prompt.” |
| SCORE2025_02 | `b0115`, с. 5 | “On the MMLU-Pro dataset, accuracy fluctuates between 4% and 13.5%” |
| SCORE2025_03 | `b0116`, с. 5 | “both achieve a consistency rate of 76%, the mean accuracy of Llama-3.1 70B is 9.6% higher.” |
| SCORE2025_04 | `b0118`, с. 5 | “Llama-3.1 405B achieves the highest consistency of 83.3%, but only 73.4% of predictions are the same across all seeds.” |
| SCORE2025_05 | `b0118`, с. 5 | “Qwen-2 7B, the smallest model of all, has the highest consistency rate on AGIEval (95.8%) and MMLU-Pro (92.5%).” |
| SCORE2025_06 | `b0130`, с. 6 | “Llama-3.1 405B is the only model with an accuracy variance below 5% across all datasets.” |
| PROMPT2025_01 | `b0005`, с. 1 | “we systematically evaluate 7 LLMs (e.g., GPT and Gemini family) across 6 benchmarks, including both multiple-choice and open-ended tasks on 12 diverse prompt templates.” |
| PROMPT2025_02 | `b0159`, с. 4 | “among open-source models increases from 0.30 (heuristics) to 0.92 (LLM-as-a-Judge)” |
| PROMPT2025_03 | `b0076` и `b0158`, с. 3–4 | “On ARC-Challenge” … “Gemma-2.0 yields a deviation of 0.28, versus just 0.005 with LLM-asa-Judge.” |
| PROMPT2025_04 | `b0160` и `b0161`, с. 4 | “the heuristic approach incorporates symbolic simplification, expression normalization, and equivalence checking” … “comparable to those obtained via LLM-as-a-Judge evaluation” |
| PROMPT2025_05 | `b0162`, с. 4 | “a high Spearman rank correlation of 0.8121 across 12 prompt templates.” |
| PROMPT2025_06 | `b0171`, с. 5 | “we randomly sample 50 questions and collect answers from one model under all 12 prompt templates, yielding 600 answers per dataset-model pair.” |
