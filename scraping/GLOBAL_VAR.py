from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from bs4 import BeautifulSoup
from bs4.element import Tag
from playwright.sync_api import sync_playwright, APIRequestContext
from urllib.parse import unquote, urlparse
import re
import scraping.playable_character as playable_character
import json
import asyncio
from rich.progress import TaskID
from urllib.parse import urlparse, urljoin
from pprint import pprint

CONSOLE = Console()
PROGRESS = Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    console=CONSOLE,
    transient=True
)
ASSET_FOLDER: Path
HTML_DIR: Path
SFA_CHARACTERS_HTML_FILE: Path
SFA_SOUP: BeautifulSoup
SFA_PAGE_H2S: list[BeautifulSoup]
__INDENT__: str = ""
MAX_CONCURENT_DOWNLOADS = 3
RETRIES = 5
VERIFY_DOWNLOADS: dict[str: list] = {}
BASE_URL = "https://shadowfight.fandom.com"


async def DOWNLOAD(request: APIRequestContext, sem: asyncio.Semaphore,
                   name: str,
                   progress: Progress,
                   task_id: TaskID,
                   global_action: str,
                   task_name: str,
                   url: str, section: str,
                   destination_file: Path,
                   result: list, idx: int = 0):
    if url is None:
        progress.update(task_id=task_id,
                        description=f"\t[green]{global_action.title()}'s {task_name.title()} done")
    else:
        progress.update(task_id=task_id,
                        description=f"\t[cyan]{global_action.title()}'s {idx+1}-th {task_name}")
        async with sem:
            for attempt in range(RETRIES):
                try:
                    response = await request.get(url, timeout=300_000)
                    if not response.ok:
                        raise RuntimeError(f"HTTP {response.status}")
                    destination_file.parent.mkdir(parents=True, exist_ok=True)
                    destination_file.write_bytes(await response.body())
                    progress.console.log(f"[green]✔ [cyan]{destination_file}")
                    break
                except Exception as e:
                    if url == "":
                        progress.console.log(f"[bold yellow]~ [yellow]{url}: {e}")
                        continue
                    if attempt == RETRIES-1:
                        progress.console.log(f"[red]✘[/] [cyan]{url}: [red]{e}")
                    await asyncio.sleep(attempt)
                finally:
                    if isinstance(result, list):
                        result[idx] = str(destination_file)
                    progress.advance(task_id=task_id)
                    if url != "":
                        POPULATE_VERIFICATIONS_DICT()
                        if not str(destination_file) in VERIFY_DOWNLOADS[name][section]:
                            VERIFY_DOWNLOADS[name][section].append(str(destination_file))
                        SAVE_VERIFICATION_DICT(VERIFY_DOWNLOADS)

def POPULATE_VERIFICATIONS_DICT():
    global VERIFY_DOWNLOADS
    file = Path(__file__).parent / "file_verification.json"
    if file.is_file():
        VERIFY_DOWNLOADS = json.loads(
            file.read_text(encoding="utf-8")
        )
    else:
        for H2 in SFA_PAGE_H2S:
            if H2.get_text("", strip=True) == "Playable Characters[]":
                FACTIONS_CHARACTERS = get_links()
                break

        for faction in FACTIONS_CHARACTERS:
            for category in FACTIONS_CHARACTERS[faction]:
                for character in FACTIONS_CHARACTERS[faction][category]:
                    VERIFY_DOWNLOADS[character['url name']] = {"uniqueAbilities": [],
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
                                                       "voiceLines": []}

def SAVE_VERIFICATION_DICT(content):
    file = Path(__file__).parent / "file_verification.json"
    file.write_text(
        json.dumps(content, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

def __get_image_url(img: Tag | None) -> str | None:
    """Return the real image URL, handling Fandom's lazy loading."""
    if img is None:
        return None
    # lazy-loaded images keep the real URL in data-src,
    # while src is a base64 placeholder
    url = img.get("data-src") or img.get("src")
    if not url or url.startswith("data:"):
        return None
    # strip the resize suffix to get the full resolution image
    return url.split("/revision/")[0]

def get_links() -> dict[str, dict[str, list[dict[str, str | None]]]]:
    """
    output: {h3 text: {h4 text: [{"name": ..., "url": ..., "image": ...}, ...]}}
    """
    for H2 in SFA_PAGE_H2S:
        if H2.get_text("", strip=True) == "Playable Characters[]":
            h2 = H2
            break

    links: dict[str, dict[str, list[dict[str, str | None]]]] = {}
    current_h3: str | None = None
    current_h4: str | None = None

    for sibling in h2.find_next_siblings():
        match sibling.name:
            case "h2":
                break
            case "h3":
                current_h3 = sibling.get_text(" ", strip=True).replace("[", "").replace("]", "").strip()
                current_h4 = None
                links[current_h3] = {}
            case "h4" if current_h3 is not None:
                current_h4 = sibling.get_text(" ", strip=True).replace("[", "").replace("]", "").strip()
                links[current_h3][current_h4] = []
            case "div" if current_h3 is not None and current_h4 is not None:
                a_tags = sibling.find_all("a")
                # even index -> image link, odd index -> name link
                for img_a, name_a in zip(a_tags[0::2], a_tags[1::2]):
                    href = name_a.get("href")
                    if not href:
                        continue
                    links[current_h3][current_h4].append({
                        "name": name_a.get_text(" ", strip=True),
                        "url": urljoin(BASE_URL, href),
                        "url name": href.split("/")[-1],
                        "image": __get_image_url(img_a.find("img")),
                    })

    return links

def SAVE_DETAILS_JSON_FILE(name: str, progress: Progress, destination: str, h2_identifier: str, func: function):
    # folder = ASSET_FOLDER / f"links/{destination}"
    # folder = ASSET_FOLDER / f"links/{destination}/{name}"
    folder = ASSET_FOLDER / f"links/{name}/{destination}"
    folder.mkdir(parents=True, exist_ok=True)
    file_path = folder / f"{name}_{destination}.json"
    H2S = playable_character.character_detail(character_name=name, progress=progress)
    for headers2 in H2S:
        if headers2.get_text(" ", strip=True).replace("[", "").replace("]", "").strip() == h2_identifier:
            h2 = headers2
            break

    headers, data = func(h2)
    task = progress.add_task(f"[cyan]Saving {name}'s {destination} details...", total=None)
    file_path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    progress.remove_task(task)
    progress.console.log(f"[green]✔ {name} {destination.replace("_", " ")} details saved to [cyan]{file_path}")

def GET_TRUE_URL(url: str):
    return re.sub(r"(?i)(\.(?:gif|png|ogg|jpe?g|webp)).*", r"\1", url) if url else ""

def FILE_EXTENSION_FROM_URL(url: str):
    path = unquote(urlparse(url).path)
    match = re.search(r"/([^/]+\.(?:gif|png|jpe?g|webp))(?:/|$)", path, re.I)
    return match.group(1).split(".")[-1] if match else path.rstrip("/").split("/")[-1]

def FILENAME_FROM_URL(url: str):
    path = unquote(urlparse(url).path)
    match = re.search(r"/([^/]+\.(?:gif|png|jpe?g|webp))(?:/|$)", path, re.I)
    return match.group(1) if match else path.rstrip("/").split("/")[-1]

with PROGRESS:  
    main_task = PROGRESS.add_task("[bold cyan]Initializing GLOBAL VARIABLES...", total=None)
    ASSET_FOLDER = Path(__file__).resolve().parent.parent / "app/assets"
    HTML_DIR = Path(__file__).resolve().parent / "html_files"
    SFA_CHARACTERS_HTML_FILE = HTML_DIR / "Characters_(SF4).html"
    HTML_DIR.mkdir(exist_ok=True)

    if not SFA_CHARACTERS_HTML_FILE.is_file():
        with sync_playwright() as p:
            task = PROGRESS.add_task("[bold cyan]Launching browser...", total=None)
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            PROGRESS.remove_task(task)

            task = PROGRESS.add_task(f"[bold cyan]Fetching[/] sfa html page...", total=None)
            page.goto("https://shadowfight.fandom.com/wiki/Characters_(SF4)",
                      wait_until="domcontentloaded")
            PROGRESS.remove_task(task)

            task = PROGRESS.add_task(f"[bold cyan]Saving HTML file...", total=None)
            SFA_CHARACTERS_HTML_FILE.write_text(page.content(), encoding="utf-8")
            PROGRESS.remove_task(task)

            browser.close()
        CONSOLE.print(f"[bold green]✔ SF4 character html file saved to[/] {SFA_CHARACTERS_HTML_FILE}")
        
        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")
    else:
        CONSOLE.print(f"[bold green]✔ SF4 character html file already exist at[/] {SFA_CHARACTERS_HTML_FILE}")

        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")
    PROGRESS.remove_task(main_task)

POPULATE_VERIFICATIONS_DICT()

CONSOLE.print(f"[bold green]✔ GLOBAL VARIALBES initialized.")

if __name__ == "__main__":
    pprint(VERIFY_DOWNLOADS)