"""Install the Surco search page for the current Debian NetSurf GTK user."""
from pathlib import Path
import os
import shutil

PAGE = Path(__file__).resolve().parents[1] / "config/netsurf/inicio.html"
LITE = ("DuckDuckGo Lite|lite.duckduckgo.com|https://lite.duckduckgo.com/lite/"
        "?q=%s|https://duckduckgo.com/favicon.ico|")


def install(folder, defaults):
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / "inicio.html"
    engines = folder / "SearchEngines"
    choices = folder / "Choices"
    rows = (engines if engines.exists() else defaults).read_text().splitlines()
    index = next((i for i, row in enumerate(rows)
                  if row.partition("|")[0] in ("DuckDuckGo Lite", "DuckDuckGo")), len(rows))
    rows[index:index + 1] = [LITE]
    settings = {"homepage_url": page.as_uri(), "search_provider": str(index),
                "search_url_bar": "1"}
    before = choices.read_text().splitlines() if choices.exists() else []
    lines = [line for line in before if line.partition(":")[0] not in settings]
    lines.extend(f"{key}:{value}" for key, value in settings.items())
    for path in (choices, engines, page):
        backup = path.with_name(path.name + ".before-lite")
        if path.exists() and not backup.exists():
            shutil.copy2(path, backup)
    shutil.copyfile(PAGE, page)
    engines.write_text("\n".join(rows) + "\n")
    choices.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    install(base.resolve() / "netsurf", Path("/usr/share/netsurf/SearchEngines"))
