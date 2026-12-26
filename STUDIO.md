# Полная сборка Design Studio

[Назад к README](README.md) · [English instructions](#english)

Для первой пробы достаточно одного `design-ui` из [основной инструкции](README.md). Эта сборка нужна, когда вы хотите подключить все семь скиллов к Codex одним плагином. Для чистого сравнения используйте отдельный проект без другой копии `design-ui`.

## Сборка и установка

Распакуйте [исходники](https://github.com/Meta1rus/design-studio/archive/refs/heads/main.zip) и откройте терминал в корне репозитория. Понадобятся Python 3.9+, доступ к GitHub и Codex CLI с командами `plugin`. Сборщик загружает снимки шести репозиториев по очереди. Они могут быть большими.

```sh
python3 tools/build_studio.py
codex plugin marketplace add ./dist/design-studio
codex plugin add design-studio@meta1rus-design
codex plugin list --marketplace meta1rus-design --json
```

В Windows вместо `python3` можно использовать `py -3`. Не удаляйте каталог `dist/design-studio`, пока он служит локальным источником плагина. Проверьте, что `installed` и `enabled` равны `true`. В новом чате выберите `$design-studio:design-ui` и дайте [пробное задание](examples/try-it.md).

| Скилл | Роль в комплекте | Источник |
| --- | --- | --- |
| design-ui | Выбор этапов, русский интерфейс, проверки | [Design Studio](plugins/design-studio/skills/design-ui) |
| impeccable | Сценарий, аудит и доработка | [Paul Bakaus](https://github.com/pbakaus/impeccable) |
| design-taste-frontend | Композиция и работа с референсами | [Taste Skill](https://github.com/Leonxlnx/taste-skill) |
| ui-ux-pro-max | Локальный поиск палитр и шрифтовых пар | [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) |
| gemini-frontend-design | Первый экран и тексты | [Google Gemini DemoLab](https://github.com/google-gemini/demolab) |
| frontend-design | Независимая оценка концепции | [Anthropic](https://github.com/anthropics/skills/tree/main/skills/frontend-design) |
| frontend-app-builder | Макет, вёрстка и проверка реализации | [OpenAI](https://github.com/openai/plugins/tree/main/plugins/build-web-apps/skills/frontend-app-builder) |

## Что произойдёт

- [Сборщик](tools/build_studio.py) использует только стандартную библиотеку Python. Файл [sources.json](tools/sources.json) задаёт версии, пути и ожидаемые идентификаторы содержимого. При несовпадении сборка останавливается. Указанный каталог результата должен быть новым.
- Сборщик читает выбранные файлы и адаптирует описания ролей. Он собирает шаблон UI UX Pro Max, исключает устаревший набор Taste и его хук. Сторонний код при сборке не запускается. Привязка каталога к профилю происходит только командами Codex.
- При дальнейшем использовании инструментам Taste нужен Node.js 22+, поиску UI UX Pro Max нужен Python, а Impeccable при первом запуске своего скрипта может загрузить отдельный движок с GitHub. Браузер и генерация изображений зависят от возможностей агента.
- Для локальных ZIP со снимками нужных версий используйте `python3 tools/build_studio.py --archives ./archives --output ./dist/alternative`. Имена файлов соответствуют ключам в `sources.json`, например `impeccable.zip`. У каждого архива должна быть одна корневая папка, как в ZIP от GitHub. Этот режим обходится без сети.
- Это независимая интеграция. Сторонние материалы принадлежат их авторам. Ссылки на версии и включённые уведомления сохраняются в сборке. Перед распространением собственной сборки проверьте условия исходных проектов.

## English

The default install in [the English README](README.en.md) is self-contained. To add the six companion skills, download the source, open the repository root and run the four commands above with Python 3.9+ and a Codex CLI that supports plugins. Keep the generated marketplace folder in place. Check that the plugin is installed and enabled. Start a new chat with `$design-studio:design-ui`.

The builder fetches six pinned GitHub snapshots, verifies the listed Git blob IDs and prepares a local marketplace. It adapts the role descriptions, expands the UI UX Pro Max template and omits the legacy Taste kit and its hook. No upstream scripts run during the build. For offline use pass `--archives DIR` with one GitHub snapshot ZIP per source named after the skill, such as `impeccable.zip`. Pass `--output DIR` to choose a new output directory.

At runtime, Taste tools use Node.js 22+, UI UX Pro Max uses Python, and the Impeccable launcher may download an engine on first use. Check each upstream project's terms before redistributing a custom build.
