import asyncio
import json
import re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

from bs4 import BeautifulSoup
from bs4.element import Tag

# from characters import Character
from playwright.async_api import (
    APIRequestContext,
    APIResponse,
    Error,
    TimeoutError,
)
from playwright.sync_api import sync_playwright
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TaskID,
    TextColumn,
)
from rich.table import Column

# from scraping.playable_character import PlayableCharacter

CONSOLE = Console()
PROGRESS = Progress(
    SpinnerColumn(),
    TextColumn(
        "[progress.description]{task.description}", table_column=Column(no_wrap=False)
    ),
    console=CONSOLE,
    transient=True,
    expand=True,
)
ASSET_FOLDER: Path
HTML_DIR: Path
SFA_CHARACTERS_HTML_FILE: Path
SFA_SOUP: BeautifulSoup
SFA_PAGE_H2S: list[BeautifulSoup]
MAX_CONCURENT_DOWNLOADS = 3
RETRIES = 5
VERIFY_DOWNLOADS: dict[str:list] = {}
BASE_PAGE_URL = "https://shadowfight.fandom.com"


def SAVE_HTML(name: str, name_from_url: str, progress: Progress):
    HTML_DIR.mkdir(exist_ok=True)
    file_path = HTML_DIR / f"{name.lower()}.html"

    with sync_playwright() as p:
        task = progress.add_task("[bold cyan]Launching browser...")
        browser = p.firefox.launch(headless=True)
        page = browser.new_page()
        progress.remove_task(task)

        task = progress.add_task(f"[bold cyan]Fetching[/] {name.upper()}'s html page")
        page.goto(
            f"https://shadowfight.fandom.com/wiki/{name_from_url}",
            wait_until="domcontentloaded",
            timeout=90_000,
        )
        progress.remove_task(task)

        task = progress.add_task(f"[bolde cyan]Saving {name}'s html page file...")
        file_path.write_text(page.content(), encoding="utf-8")
        progress.remove_task(task)

        browser.close()
    progress.console.log(
        f"[bold green]✔[bold cyan] {name.upper()}'s html file saved to[/] [bold #0087ff]{file_path}"
    )


async def DOWNLOAD(
    request: APIRequestContext,
    sem: asyncio.Semaphore,
    name: str,
    progress: Progress,
    task_id: TaskID,
    global_action: str,
    task_name: str,
    url: str,
    section: str,
    destination_file: Path,
    result: list,
    idx: int = 0,
    indent: int = 1,
    isHeroLevel: bool = False,
    isWeapon: bool = False,
    weaponName: str = "",
    legendaryWeaponName: str = "no legendary weapon",
):
    if url is None:
        progress.update(
            task_id=task_id,
            description=f"{'\t' * indent}[green]{global_action.title()}'s {task_name.title()} done",
        )
    elif destination_file.is_file():
        if isWeapon and destination_file.stem.startswith(legendaryWeaponName):
            progress.console.log(
                f"[bold green]~[/] [bold #0087ff]{legendaryWeaponName}[/] [#0087ff]Image previously downloaded"
            )
        else:
            progress.console.log(
                f"[bold green]✔ [bold cyan]{global_action}'s {idx + 1}-th {task_name} already exist!!!"
            )
    else:
        progress.update(
            task_id=task_id,
            description=f"{'\t' * indent}[cyan]{global_action.title()}'s {idx + 1}-th {task_name}",
        )
        async with sem:
            for attempt in range(RETRIES):
                try:
                    response: APIResponse = await request.get(url, timeout=300_000)
                    if not response.ok:
                        raise RuntimeError(f"HTTP {response.status}")
                    destination_file.parent.mkdir(parents=True, exist_ok=True)
                    destination_file.write_bytes(await response.body())
                    progress.console.log(f"[bold green]✔ [cyan]{destination_file}")
                    break
                except (RuntimeError, TimeoutError, Error) as e:
                    if attempt == RETRIES - 1:
                        if isHeroLevel:
                            if url in ["attack", "defense"]:
                                progress.console.log(
                                    f"[bold yellow]~[/] [yellow]no[/] [bold yellow]{url}[/] [yellow]increased for this level"
                                )
                            else:
                                progress.console.log(
                                    f"[bold yellow]~[/] [yellow]Character does not have[/] [bold yellow]{url}[/] [yellow]Abilities"
                                )
                        elif isWeapon:
                            if url == "no ability":
                                progress.console.log(
                                    f"[bold yellow]~[/] [bold yellow]{weaponName}[/] [yellow]does not have any special ability"
                                )
                            else:
                                progress.console.log(
                                    f"[bold red]✘[red] [cyan]{url}: [red]{e}"
                                )
                        else:
                            progress.console.log(
                                f"[bold red]✘[red] [cyan]{url}: [red]{e}"
                            )
                finally:
                    if isinstance(result, list):
                        result[idx] = str(destination_file)
                    progress.advance(task_id=task_id)

                    _POPULATE_VERIFICATION_DICT()
                    if not str(destination_file) in VERIFY_DOWNLOADS[name][section]:
                        VERIFY_DOWNLOADS[name][section].append(str(destination_file))
                    _SAVE_VERIFICATION_DICT(VERIFY_DOWNLOADS)


def _POPULATE_VERIFICATION_DICT():
    global VERIFY_DOWNLOADS
    file = Path(__file__).parent / "file_verification.json"
    if file.is_file():
        VERIFY_DOWNLOADS = json.loads(file.read_text(encoding="utf-8"))
    else:
        for H2 in SFA_PAGE_H2S:
            if H2.get_text("", strip=True) == "Playable Characters[]":
                FACTIONS_CHARACTERS = get_links()
                break

        for faction in FACTIONS_CHARACTERS:
            for category in FACTIONS_CHARACTERS[faction]:
                for character in FACTIONS_CHARACTERS[faction][category]:
                    VERIFY_DOWNLOADS[character["url name"]] = {
                        "uniqueAbilities": [],
                        "attacks": [],
                        "shadowAbilities": [],
                        "heroLevels": [],
                        "talents": [],
                        "skins": [],
                        "weapons": [],
                        "stances": [],
                        "victoryPoses": [],
                        "taunts": [],
                        "emotes": [],
                        "voiceLines": [],
                    }


def _SAVE_VERIFICATION_DICT(verify_downloads: dict):
    # global VERIFY_DOWNLOADS
    file = Path(__file__).parent / "file_verification.json"
    file.write_text(
        json.dumps(verify_downloads, indent=4, ensure_ascii=False), encoding="utf-8"
    )


def __get_image_url(img: Tag | None):
    if img is None:
        return None

    url = img.get("data-src") or img.get("src")
    if not url or url.startswith("data:"):
        return None

    return url.split("/revision/")[0]


def get_links():
    for H2 in SFA_PAGE_H2S:
        if H2.get_text("", strip=True) == "Playable Characters[]":
            h2 = H2
            break

    links: dict[str, dict[str : list[dict[str : str | None]]]] = {}
    current_h3: str | None = None
    current_h4: str | None = None

    for sibling in h2.find_next_siblings():
        match sibling.name:
            case "h2":
                break
            case "h3":
                current_h3 = sibling.get_text("", strip=True).replace("[]", "").strip()
                current_h4 = None
                links[current_h3] = {}
            case "h4" if current_h3 is not None:
                current_h4 = sibling.get_text("", strip=True).replace("[]", "").strip()
                links[current_h3][current_h4] = []
            case "div" if current_h3 is not None and current_h4 is not None:
                a_tags = sibling.find_all("a")

                for img_a, name_a in zip(a_tags[0::2], a_tags[1::2]):
                    href = name_a.get("href")
                    if not href:
                        continue
                    links[current_h3][current_h4].append(
                        {
                            "name": name_a.get_text(" ", strip=True),
                            "url": urljoin(BASE_PAGE_URL, "href"),
                            "url name": href.split("/")[-1],
                            "image": __get_image_url(img_a.find("img")),
                        }
                    )

    return links


def GET_TRUE_URL(url: str):
    return re.sub(r"(?i)(\.(?:git|png|ogg|jpe?g|webp)).*", r"\1", url) if url else ""


def FILE_EXTENSION_FROM_URL(url: str):
    path = unquote(urlparse(url).path)
    match = re.search(r"/([^/]+\.(?:gif|png|jpe?g|webp))(?:/|$)", path, re.IGNORECASE)
    return match.group(1).split(".")[-1] if match else path.rstrip("/").split("/")[-1]


def FILENAME_FROM_URL(url: str):
    path = unquote(urlparse(url).path)
    match = re.search(r"/([^/]+\.(?:gif|png|jpe?g|webp))(?:/|$)", path, re.IGNORECASE)
    return match.group(1) if match else path.rstrip("/").split("/")[-1]


with PROGRESS as progress:
    main_task = progress.add_task(
        "[bold cyan]Initializing GLOBAL VARIABLES...", total=None
    )

    ASSET_FOLDER = Path(__file__).resolve().parent.parent / "app/assets"
    HTML_DIR = Path(__file__).resolve().parent / "html_files"
    SFA_CHARACTERS_HTML_FILE = HTML_DIR / "Characters_(SF4).html"
    HTML_DIR.mkdir(exist_ok=True)

    if not SFA_CHARACTERS_HTML_FILE.is_file():
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()

            task = progress.add_task("[bold cyan]Fetching[/] sfa html page...")
            page.goto(
                "https://shadowfight.fandom.com/wiki/Characters_(SF4)",
                wait_until="domcontentloaded",
                timeout=90_000,
            )
            progress.remove_task(task)

            task = progress.add_task("[bold cyan]Saving HTML file...")
            SFA_CHARACTERS_HTML_FILE.write_text(page.content(), encoding="utf-8")
            progress.remove_task(task)

            browser.close()

        progress.console.log(
            f"[bold green]✔[bold green] SF4 character htm file saved to[/] [bold cyan]{SFA_CHARACTERS_HTML_FILE}"
        )

        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")
    else:
        progress.console.log(
            f"[bold green]✔[bold green] SF4 character html file already exist at[/] [bold cyan]{SFA_CHARACTERS_HTML_FILE}"
        )

        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")

    _POPULATE_VERIFICATION_DICT()
    _SAVE_VERIFICATION_DICT(VERIFY_DOWNLOADS)

    progress.remove_task(main_task)

    progress.console.log("[bold green]✔[bold green] GLOBAL VARIABLES INITIALIZED.")
