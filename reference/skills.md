# Навыки. Что ставить, как, и какой навык на какой остановке

Решение человека 15.12.2026: проверенный набор навыков ставится в каждый новый проект сам, первым шагом, без вопроса. Набор собран и проверен на сайте MyBrand (декабрь 2026): каждый репозиторий прочитан целиком на закреплённом коммите, хуки и исполняемый код вырезаны. Список с коммитами в `tools/skills.json`, установка `tools/install_skills.py`.

## 1. Поставить. Первым шагом любого проекта

```
python tools/install_skills.py <папка проекта>
```

- Свои `web-*` копируются из этого клона по списку имён (не маской: маска задевает чужой `web-design-guidelines`).
- Чужие репозитории клонируются в кэш вне проекта (`../skills-src` рядом с китом), переключаются на закреплённый коммит, из клона ничего не запускается и Claude Code в нём не открывается.
- В `<проект>/.claude/skills` копируются только папки навыков, без исключённых путей (скрипты, демо, архивы).
- Блок `hooks:` из шапки каждого SKILL.md вырезается, сверху дописывается пометка о копии.
- Проверка итога: ни одного `hooks:`, исполняемого файла (`.js .mjs .cjs .sh .ps1 .bat .exe`) или файла настроек Claude Code settings.json. Нашёл, навык не ставится, код выхода 1.
- Таблица установленного: `<проект>/.claude/skills/INSTALLED.md`.
- Уже стоят и надо проверить: `--check`. Только свои `web-*`, без сети и git: `--kit-only`. Обновить свои `web-*` после правок кита: тоже `--kit-only`. Сам скрипт проверяется `--selftest`.

Claude Code подхватывает `.claude/skills` проекта сам, и когда проект открыт отдельной папкой, и когда он лежит внутри (`projects/<имя>/`): навыки вложенной папки работают, пока идёт работа над её файлами.

Сеть нужна только для первого клона. Репозиторий недоступен: скрипт пропускает его, ставит остальное и записывает пропуск в `INSTALLED.md`; скажи об этом человеку в первом отчёте.

## 2. Что в наборе и зачем

| Навык | Откуда | Зачем |
|---|---|---|
| `web-*` (11 навыков) | этот кит | главные правила: тип, бриф, направление, ассеты, движение, проверки, сайт, история по прокрутке, 3D, карта, игра |
| `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-react`, `gsap-performance`, `gsap-plugins`, `gsap-utils`, `gsap-frameworks` | greensock/gsap-skills (MIT, авторы GSAP) | GSAP: таймлайны, прокрутка, React, скорость |
| `frontend-design` | anthropics/skills (Apache-2.0) | вкус, отказ от умолчаний сгенерированного дизайна |
| `webapp-testing` | anthropics/skills | проверки через Playwright |
| `web-design-guidelines` | vercel-labs/agent-skills (MIT) | аудит интерфейса и доступности |
| `react-best-practices` | vercel-labs/agent-skills | скорость React и Next.js |
| `taste-skill` (вызывать по имени папки `taste-skill`, внутри шапки имя `design-taste-frontend`) | Leonxlnx/taste-skill (MIT) | сайт уровня сильной компании, тексты, чеклист готовности |
| `no-ai-design-slop`, `audit-ai-design-slop` | MengTo/Skills (MIT) | не делать и находить шаблонный «сгенерированный» дизайн |
| `build-awwwards-quality-sites` | MengTo/Skills | герой, хореография, уровень Awwwards |
| `build-threejs-scroll-worlds` | MengTo/Skills | 3D-мир по прокрутке: библия мира, главы, камера |
| `optimize-web-animations` | MengTo/Skills | профилирование анимаций, утечки, долгие сессии |
| `iterate-until-verified` | MengTo/Skills | цикл «сделал, проверил, поправил» до подтверждения |
| `emil-design-eng`, `animate`, `choreograph`, `review-animations`, `break-ui` | emilkowalski/skills (MIT) | движение интерфейса, хореография группы, разбор анимаций, худшие данные |
| `r3f-best-practices`, `three-best-practices` | emalorenzo/three-agent-skills (MIT) | правила React Three Fiber и three.js по важности |
| `threejs-react-three-fiber`, `threejs-performance`, `threejs-shaders`, `threejs-interaction` | cloudai-x/threejs-skills (MIT) | R3F, скорость сцены, шейдеры, взаимодействие |

Известные расхождения с китом записаны в `tools/skills.json` (поле `note`) и попадают в `INSTALLED.md`. Где навык расходится с китом, главнее кит.

Не ставить: Ga14ctic/awwwards-skill (тянет набор чужих пакетов), EnzeD/r3f-skills (лицензия не указана).

## 3. Какой навык на какой остановке

Навык в `.claude/skills` сам по себе не работает, если его не вызвать. На MyBrand все 41 навык стояли в проекте, но вызывались по сути только `web-*` и справочники кита, собранные из чужих навыков. Поэтому на каждой остановке вызывай навыки из таблицы инструментом Skill (или читай их SKILL.md, если инструмента нет) и называй в отчёте, какие навыки использовал.

| Остановка | Навыки | Справочники и скрипты кита |
|---|---|---|
| старт | сначала `tools/install_skills.py`, потом `web-router` | `tools/lessons_for.py --type <тип> --titles` |
| бриф | `web-brief`, навык типа (`web-site`, `web-scroll-story`, `web-3d-scene`, `web-map`, `web-game`) весь проект | `reference/interview.md` |
| фото, экраны работ, кадры, модели | `web-assets` | `tools/frames.py` |
| направление и первый экран | `web-art-direction`, `frontend-design`, `taste-skill`, `build-awwwards-quality-sites`, `no-ai-design-slop` (всё время, как запрет) | `reference/trends.md`, `reference/slop-patterns.md`, `reference/selling.md` |
| тексты и продающая сторона | `taste-skill` (references/copy*.md) | `reference/selling.md` |
| кнопки, меню, формы, карточки | `emil-design-eng`, `web-design-guidelines`, `break-ui` | `reference/ui-hardening.md`, `reference/motion-ui.md` |
| движение | `web-motion`, `animate`, `choreograph`, `gsap-*` (если GSAP) | `reference/motion-ui.md` |
| 3D | `web-3d-scene`, `build-threejs-scroll-worlds` (если мир ведёт прокрутка), `three-best-practices`, `threejs-performance`, `threejs-shaders`, `threejs-interaction`; с R3F ещё `r3f-best-practices`, `threejs-react-three-fiber` | `reference/three-world.md`, `reference/perf-budget.md` |
| история по прокрутке | `web-scroll-story`, `gsap-scrolltrigger`, `build-threejs-scroll-worlds` | `reference/scroll-sequence.md`, `tools/frames.py`, `tools/wheel_check.py` |
| карта | `web-map` (официальный навык MapLibre ставь по `reference/stack.md`) | `reference/maps.md` |
| игра | `web-game`, `three-best-practices`, `threejs-performance`, `threejs-interaction`; с R3F ещё `r3f-best-practices` | `reference/perf-budget.md` |
| React и Next.js | `react-best-practices`, `gsap-react` | `reference/stack.md` |
| проверка перед показом | `web-qa`, `webapp-testing`, `audit-ai-design-slop` (свежий взгляд), `review-animations`, `optimize-web-animations`, `break-ui`; долгий цикл правок `iterate-until-verified` | `tools/browser_check.py --sweep --headed`, `tools/weight.py`, `tools/wheel_check.py` |

## 4. Обновление коммита и новый навык

- Новый коммит навыка из списка: склонируй в кэш, прочитай разницу (`git diff <старый>..<новый> -- <папка навыка>`) целиком, найди новые хуки, скрипты, сетевые вызовы. Чисто, поменяй `commit` в `tools/skills.json`, поставь в проект, прогони `--check`. Запиши строку в `reference/lessons.md`, если что-то нашлось.
- Новый навык, которого нет в списке: только с согласия человека (`CLAUDE.md`, «Код и пакеты»). После согласия прочитай целиком, добавь в `tools/skills.json` с коммитом, `exclude` и `note`, строку в таблицу раздела 2 и в карту раздела 3.
- Навык оказался вредным или устарел: убери из `tools/skills.json` и из таблиц, причину в «Не ставить».

## 5. Другой ИИ, не Claude Code

Навыки это обычные папки с SKILL.md. Другой ИИ (Codex, Cursor, Gemini и подобные) ставит их той же командой, но сам их не подхватывает: на каждой остановке он открывает SKILL.md навыков из карты раздела 3 и следует им. Точка входа для других ИИ: `AGENTS.md` в корне кита, там же замены для карточек выбора и свежего взгляда.
