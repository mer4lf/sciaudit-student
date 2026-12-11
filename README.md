# SciAudit Student: проект по двум статьям

Основа проекта — официальный [шаблон](https://github.com/mcpushka/project-repo). Выбраны публикации из выданного списка: SCORE (позиция 49) и Flaw or Artifact? (позиция 50). Полные библиографические данные, DOI и ссылки на PDF находятся в `data/submission/paper_sources.jsonl`. Публикации ACL Anthology с 2016 года распространяются по CC BY 4.0; при использовании сохраняйте ссылки на авторов и издателя.

Формат работы индивидуальный, согласован с преподавателем. Единственный участник — Ожиганов Иван. Независимую проверку другим студентом нельзя заявлять как выполненную; исключение описано в отчёте.

## Что готово

- `data/papers/`: полный доступный текст двух статей с ID каждого извлечённого блока (257 и 352 блока).
- `data/submission/inputs.jsonl`: 12 содержательных утверждений, шесть на статью, без подсказок о вердиктах и evidence.
- `run.py` и `src/`: каждый claim отправляется отдельно; baseline делает один вызов модели, агент — два (вердикт и самопроверка). Используется локальная Qwen через LM Studio.
- `scripts/`: извлечение текста, подготовка входов, проверка схем и ссылок, подсчёт метрик и подготовка 16 вариантов для эксперимента на устойчивость.
- `reports/report.md`: методика, статус и ограничения.

В `data/submission/manual.jsonl` находится черновая разметка 12 утверждений, подготовленная ИИ по тексту статей по просьбе Ивана. Это **не независимая ручная разметка студента**: `annotator_id` равен `ai_assistant`, `human_minutes` равен 0, статус `draft`. Baseline и агент уже запущены на локальной Qwen; результаты находятся в `llm_raw.jsonl`, `agent_raw.jsonl` и соответствующих логах. Перед сдачей Иван должен сверить ответы и метки с PDF и указать фактическое время своей проверки. `reviews.jsonl` остаётся пустым в рамках согласованного индивидуального формата.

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

Установите и откройте LM Studio. Для текущей конфигурации проекта используется локальная Qwen3.5 4B MLX с идентификатором `qwen3.5-4b-mlx` и контекстом 4096 токенов. Запустите сервер на `127.0.0.1:1234`, затем скопируйте `.env.example` в `.env`. Чтобы модель не тратила лимит на длинные рассуждения, в локальном `chat_template.jinja` добавлена строка `{%- set enable_thinking = false %}`; исходный шаблон сохранён рядом в резервной копии. При повторной загрузке модели проверьте эту настройку и перезапустите модель.

```bash
cp .env.example .env
```

Скрипт использует `temperature=0` и сохраняет исходный текст ответа и расход токенов в `logs/`. Python преобразует короткий текстовый ответ модели в JSON-предсказание. Для baseline и агента используется одна локальная модель. Основные запуски требуют 12 вызовов baseline и 24 вызова агента; каждый claim отправляется отдельно. Эксперимент на устойчивость добавил бы 32 вызова. Облачный ключ и оплата API не нужны.

Если лимит или сеть прервали запуск, повторите ту же команду с `--resume`: уже сохранённые сырые ответы не будут перезаписаны.

```bash
.venv/bin/python run.py --method baseline --input data/submission/inputs.jsonl --output data/submission/llm_raw.jsonl
.venv/bin/python run.py --method agent --input data/submission/inputs.jsonl --output data/submission/agent_raw.jsonl
.venv/bin/python scripts/validate.py --kind prediction --path data/submission/agent_raw.jsonl --inputs data/submission/inputs.jsonl
```

Итоговые файлы предсказаний не редактируйте напрямую. После самостоятельной сверки по PDF заполните файлы `llm_corrected.jsonl`, `agent_corrected.jsonl` и `final_annotations.jsonl`. В `reviewer_id` указывайте `null`, если независимого проверяющего не было. Для эксперимента на устойчивость сначала проверьте эквивалентность перефразирований в `data/robustness/manifest.jsonl`, честно указав, что проверка выполнена автором.

```bash
.venv/bin/python scripts/check_submission.py --data-dir data/submission --solo
.venv/bin/python scripts/score.py --gold data/submission/final_annotations.jsonl --pred data/submission/agent_raw.jsonl
```

Проверка комплектности пока сообщает о незаполненных corrected-файлах и `final_annotations.jsonl`; они требуют сверки с PDF. Описание индивидуального вклада заполняется Иваном по фактической работе.
