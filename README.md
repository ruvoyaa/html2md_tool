# html2md_tool

Минимальный Python-инструмент для:

- получения списка URL;
- скачивания HTML-страниц;
- извлечения `title`;
- извлечения `h1-h3`;
- извлечения основного текста;
- сохранения каждой страницы в отдельный Markdown-файл.

## Структура

```text
html2md_tool/
├── app/
│   ├── __init__.py
│   ├── exporter.py
│   ├── main.py
│   ├── parser.py
│   └── requirements.txt
├── output/
├── main.py
└── README.md
```

## Установка зависимостей

Для текущего Debian-окружения использовалась такая команда:

```bash
python3 -m pip install --user --break-system-packages -r /home/ruvoyaa/projects/html2md_tool/app/requirements.txt
```

## Запуск программы

Перейти в каталог проекта:

```bash
cd /home/ruvoyaa/projects/html2md_tool
```

Запуск с одним URL:

```bash
python main.py https://example.com
```

Запуск с несколькими URL:

```bash
python main.py https://example.com https://iana.org
```

Запуск с вводом URL через `stdin`:

```bash
echo "https://example.com https://iana.org" | python main.py
```

Запуск с интерактивным вводом:

```bash
python main.py
```

После запуска программа создаст Markdown-файлы в каталоге `output/`.

## Формат результата

Для каждой страницы создается отдельный `.md` файл.

Имя файла формируется из URL.

Пример:

```text
output/example-com.md
```

## Что делает программа

1. Загружает HTML через `requests`.
2. Удаляет шумовые теги вроде `script` и `style`.
3. Ищет основной блок контента.
4. Извлекает `title` и заголовки `h1-h3`.
5. Конвертирует основной HTML в Markdown через `markdownify`.
6. Сохраняет результат в `output/`.

## Ограничения

- в текущем окружении протестировано на `Python 3.11.2`;
- исходное требование `Python 3.12+` на сервере пока не выполнено;
- качество извлечения основного текста зависит от структуры конкретной страницы.
