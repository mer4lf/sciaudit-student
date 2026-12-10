# SciAudit Student: проект по двум статьям

Основа проекта — официальный [шаблон](https://github.com/mcpushka/project-repo). Выбраны публикации из выданного списка: SCORE (позиция 49) и Flaw or Artifact? (позиция 50). Полные библиографические данные, DOI и ссылки на PDF находятся в `data/submission/paper_sources.jsonl`. Публикации ACL Anthology с 2016 года распространяются по CC BY 4.0; при использовании сохраняйте ссылки на авторов и издателя.

Формат работы индивидуальный, согласован с преподавателем. Единственный участник — Ожиганов Иван. Независимую проверку другим студентом нельзя заявлять как выполненную; исключение описано в отчёте.

## Что готово

- `data/papers/`: полный доступный текст двух статей с ID каждого извлечённого блока (257 и 352 блока).
- `data/submission/inputs.jsonl`: 12 содержательных утверждений, шесть на статью, без подсказок о вердиктах и evidence.
- `run.py` и `src/`: один вызов модели для baseline и отдельные этапы анализа, BM25-поиска, проверки и self-check у агента. Используется локальная Qwen через LM Studio.
- `scripts/`: извлечение текста, подготовка входов, проверка схем и ссылок, подсчёт метрик и подготовка 16 вариантов для эксперимента на устойчивость.
- `reports/report.md`: методика, статус и ограничения.

В `data/submission/manual.jsonl` находится черновая разметка 12 утверждений, подготовленная ИИ по тексту статей по просьбе Ивана. Это **не независимая ручная разметка студента**: `annotator_id` равен `ai_assistant`, `human_minutes` равен 0, статус `draft`. Перед использованием как проверенной разметки Иван должен сам сверить каждый вывод с PDF и записать фактическое время своей проверки. Ответы облачной модели и их человеческая проверка пока не получены. `reviews.jsonl` остаётся пустым в рамках согласованного индивидуального формата.

## Установка и подготовка

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/prepare_papers.py
.venv/bin/python scripts/prepare_inputs.py
.venv/bin/python scripts/prepare_robustness.py
.venv/bin/python scripts/validate.py --kind input --path data/submission/inputs.jsonl
.venv/bin/python scripts/validate.py --kind paper --path data/papers/SCORE2025.json
```

Скрипт подготовки загружает PDF из ACL Anthology в локальную папку `sources/`. PDF не добавляются в Git; при необходимости их можно скачать повторно. Проверьте таблицы и рисунки визуально в первоисточнике.

## Как сделать ручную разметку

Номера блоков (`b0005` и т. п.) уже созданы скриптом при извлечении текста из PDF. Самостоятельно придумывать их или размечать границы абзацев не требуется.

1. Возьмите одно утверждение из `data/submission/inputs.jsonl` и откройте соответствующий PDF в `sources/`.
2. Найдите в PDF фрагмент, который подтверждает или опровергает утверждение. Сравните смысл и все числа, а не только похожие слова.
3. Скопируйте несколько слов найденного фрагмента и получите номер блока:

   ```bash
   .venv/bin/python scripts/find_block.py --paper PROMPT2025 --query "systematically evaluate 7 LLMs"
   ```

   Для этого примера команда покажет `b0005`, страницу 1. Для второй статьи используйте `--paper SCORE2025`. Если точного совпадения нет, команда предложит похожие блоки; обязательно проверьте их по PDF.
4. Сверьте уже подготовленный черновик в `data/submission/manual.jsonl` с PDF. Если изменили вердикт, ID или объяснение, исправьте строку. После собственной проверки укажите своего `annotator_id` и фактическое время работы `human_minutes`; до неё сохраняйте отметку `ai_assistant` и 0 минут.

Команда только находит ID уже выбранной вами цитаты. Решение о том, подходит ли фрагмент и какой вердикт поставить, остаётся за вами.

## Запуск моделей

Установите и откройте LM Studio. Загрузите в нём Qwen3.5 9B (GGUF Q4_K_M), запустите локальный сервер на `127.0.0.1:1234` и загрузите модель с идентификатором `sciaudit-qwen` и контекстом 32768 токенов. Для установленной версии LM Studio это можно сделать из терминала:

```bash
LMS='/Applications/LM Studio.app/Contents/Resources/app/.webpack/lms'
"$LMS" get qwen3.5-9b --gguf -y
"$LMS" load qwen3.5-9b -c 32768 --identifier sciaudit-qwen -y
"$LMS" server start -p 1234 --bind 127.0.0.1
cp .env.example .env
```

Скрипт использует `temperature=0` и сохраняет модель и расход токенов в журнале. Для baseline и агента используется одна локальная модель. Основные запуски требуют 12 вызовов baseline и 24 вызова агента; эксперимент на устойчивость добавляет 32 вызова. Облачный ключ и оплата API не нужны.

Если лимит или сеть прервали запуск, повторите ту же команду с `--resume`: уже сохранённые сырые ответы не будут перезаписаны.

```bash
.venv/bin/python run.py --method baseline --input data/submission/inputs.jsonl --output data/submission/llm_raw.jsonl
.venv/bin/python run.py --method agent --input data/submission/inputs.jsonl --output data/submission/agent_raw.jsonl
.venv/bin/python scripts/validate.py --kind prediction --path data/submission/agent_raw.jsonl --inputs data/submission/inputs.jsonl
```

Сырые ответы не редактируйте. После самостоятельной ручной разметки и проверки ответов моделей заполните файлы corrected и final_annotations. В `reviewer_id` указывайте `null`, если независимого проверяющего не было. Для эксперимента на устойчивость самостоятельно проверьте эквивалентность перефразирований в `data/robustness/manifest.jsonl`, честно указав, что проверка выполнена автором, после чего можно запустить агента с `data/robustness/inputs.jsonl`.

```bash
.venv/bin/python scripts/check_submission.py --data-dir data/submission --solo
.venv/bin/python scripts/score.py --gold data/submission/final_annotations.jsonl --pred data/submission/agent_raw.jsonl
```

Проверка комплектности сейчас намеренно сообщает о незаполненных файлах. Описание индивидуального вклада заполняется Иваном по фактической работе.
