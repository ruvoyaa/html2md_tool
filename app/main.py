import logging
import sys
from pathlib import Path

LOGGER = logging.getLogger(__name__)


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )


def collect_urls(argv: list[str]) -> list[str]:
    if argv:
        return argv

    if not sys.stdin.isatty():
        stdin_data = sys.stdin.read().strip()
        if stdin_data:
            return normalize_urls(stdin_data)
        return []

    user_input = input("Введите URL через пробел или запятую: ").strip()
    return normalize_urls(user_input)


def normalize_urls(raw_value: str) -> list[str]:
    parts = raw_value.replace(",", " ").split()
    return [part.strip() for part in parts if part.strip()]


def main() -> int:
    configure_logging()

    try:
        from app.exporter import export_markdown
        from app.parser import parse_url
    except ModuleNotFoundError as exc:
        LOGGER.error(
            "Не найдена зависимость `%s`. Установите пакеты из app/requirements.txt.",
            exc.name,
        )
        return 1

    urls = collect_urls(sys.argv[1:])
    if not urls:
        LOGGER.error("Список URL пуст.")
        return 1

    output_dir = Path(__file__).resolve().parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    success_count = 0

    for url in urls:
        try:
            page_data = parse_url(url)
            file_path = export_markdown(page_data, output_dir)
            LOGGER.info("Сохранено: %s", file_path)
            success_count += 1
        except Exception as exc:  # noqa: BLE001
            LOGGER.exception("Ошибка при обработке %s: %s", url, exc)

    if success_count == 0:
        LOGGER.error("Не удалось обработать ни одного URL.")
        return 1

    LOGGER.info("Успешно обработано страниц: %s/%s", success_count, len(urls))
    return 0
