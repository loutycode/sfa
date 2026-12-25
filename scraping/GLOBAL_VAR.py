import asyncio
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlparse

from bs4 import BeautifulSoup
from bs4.element import Tag
from playwright.async_api import (
    APIRequestContext,
    APIResponse,
    Error,
    TimeoutError,
)
from playwright.sync_api import sync_playwright
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TaskID, TextColumn
from scraping.playable_character import PlayableCharacter

CONSOLE = Console()
PROGRESS = Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    console=CONSOLE,
    transient=True,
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


class Character(PlayableCharacter):
    def __init__(
        self,
        name: str,
        faction: str,
        category: str,
        url: str,
        image_url: str,
        isShadow: bool = True,
    ):
        self.name = name
        self.faction = faction
        self.category = category
        self.url = url
        self.image_url = image_url
        self.name_from_url = url.split("/")[-1]
        self.isShadow = isShadow

    def json_file_path_extractor(self, section: str):
        return (
            ASSET_FOLDER
            / f"links/{self.name_from_url}/{section}/{self.name_from_url}_{section}.json"
        )

    def details(self, progress: Progress):
        task = progress.add_task(
            f"[bold cyan]Fetching {self.name.upper()} page's H2 tags..."
        )
        character_html_file = HTML_DIR / f"{self.name.lower()}.html"

        if character_html_file.is_file():
            progress.update(
                task, description=f"[bold cyan]{self.name.upper()} html file exist."
            )
        else:
            progress.update(
                task,
                description=f"[bold cyan]{self.name.upper()} html file does not exist!",
            )
            SAVE_HTML(
                name_from_url=self.name_from_url, name=self.name, progress=progress
            )

        progress.update(
            task,
            description=f"[bold cyan]Retrieving {self.name}'s html file h2 tags...",
        )
        html = character_html_file.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "lxml")
        h2s = soup.find_all("h2")
        progress.remove_task(task)

        progress.console.log(
            f"[bold cyan]\x1b[1m✔\x1b[22m {self.name.upper()} h2 tags retrieved."
        )

        return h2s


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
        )
        progress.remove_task(task)

        task = progress.add_task(f"[bolde cyan]Saving {name}'s html page file...")
        page.goto(
            f"https://shadowfight.fandom.com/wiki/{name_from_url}",
            wait_until="domcontentloaded",
        )
        file_path.write_text(page.content(), encoding="utf-8")
        progress.remove_task(task)

        browser.close()
    progress.console.log(
        f"[bold cyan]\x1b[1m✔\x1b[22m {name.upper()}'s html file saved to[/] [bold #0087ff]{file_path}"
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
):
    if url is None:
        progress.update(
            task_id=task_id,
            description=f"\t[green]{global_action.title()}'s {task_name.title()} done",
        )
    else:
        progress.update(
            task_id=task_id,
            description=f"\t[cyan]{global_action.title()}'s {idx + 1}-th {task_name}",
        )
        async with sem:
            for attempt in range(RETRIES):
                try:
                    response: APIResponse = await request.get(url, timeout=300_000)
                    if not response.ok:
                        raise RuntimeError(f"HTTP {response.status}")
                    destination_file.parent.mkdir(parents=True, exist_ok=True)
                    destination_file.write_bytes(await response.body())
                    progress.console.log(
                        f"[green]\x1b[1m✔\x1b[22m [cyan]{destination_file}"
                    )
                    break
                except (RuntimeError, TimeoutError, Error) as e:
                    if attempt == RETRIES - 1:
                        progress.console.log(
                            f"[red]\x1b[1m✘\x1b[22m [cyan]{url}: [red]{e}"
                        )
                finally:
                    if isinstance(result, list):
                        result[idx] = str(destination_file)
                    progress.advance(task_id=task_id)

                    _POPULATE_VERIFICATION_DICT()
                    if not str(destination_file) in VERIFY_DOWNLOADS[name][section]:
                        VERIFY_DOWNLOADS[name][section].append(str(destination_file))
                    _SAVE_VERIFICATION_DICT()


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


def SAVE_DETAILS_JSON_FILE(
    character: Character,
    name: str,
    progress: Progress,
    destination: str,
    h2_identifire: str,
    func: Callable[[BeautifulSoup], Any],
):
    folder = ASSET_FOLDER / f"links/{name}/{destination}"
    folder.mkdir(parents=True, exist_ok=True)

    file_path = folder / f"{name}__{destination}.json"
    H2S = character.details(progress=progress)
    for headers in H2S:
        if headers.get_text("", strip=True).replace("[]", "").strip() == h2_identifire:
            h2 = headers
            break

    data = func(h2)
    task = progress.add_task(f"[bold cyan]Saving {name}'s {destination} details...")
    file_path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8"
    )

    progress.remove_task(task)
    progress.console.log(
        f"[bold green]\x1b[1m✔\x1b[22m {name} {destination.replace('_', ' ')} details saved to [bold cyan]{file_path}"
    )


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
            )
            progress.remove_task(task)

            task = progress.add_task("[bold cyan]Saving HTML file...")
            SFA_CHARACTERS_HTML_FILE.write_text(page.content(), encoding="utf-8")
            progress.remove_task(task)

            browser.close()

        progress.console.log(
            f"[bold green]]\x1b[1m✔\x1b[22m SF4 character htm file saved to[/] [bold #0087ff]{SFA_CHARACTERS_HTML_FILE}"
        )

        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")
    else:
        progress.console.log(
            f"[bold green]]\x1b[1m✔\x1b[22m SF4 character html file already exist at[/] [bold #0087ff]{SFA_CHARACTERS_HTML_FILE}"
        )

        html = SFA_CHARACTERS_HTML_FILE.read_text(encoding="utf-8")
        SFA_SOUP = BeautifulSoup(html, "lxml")
        SFA_PAGE_H2S = SFA_SOUP.find_all("h2")

    _POPULATE_VERIFICATION_DICT()
    _SAVE_VERIFICATION_DICT(VERIFY_DOWNLOADS)

    # dybasty characters

    SHANG = Character(
        name="Shang",
        faction="Dynasty",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Shang",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/4/4d/Preview_art_Monk_base.png",
    )

    BUTCHER = Character(
        name="Butcher",
        faction="Dynasty",
        isShadow=False,
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Butcher_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/0/0b/Preview_art_Butcher_base.png",
    )

    EMPEROR = Character(
        name="Emperor",
        faction="Dysnasty",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Emperor_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/4/43/Preview_art_Emperor_base.png",
    )

    XIANG_TZU = Character(
        name="Xiang Tzu",
        faction="Dynasty",
        isShadow=False,
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Xiang_Tzu_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/1/12/Preview_art_Xiang_Tzu_base.png",
    )

    WIDOW = Character(
        name="Widow",
        faction="Dynasty",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Widow_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/e/e0/Preview_art_Widow_base.png",
    )

    MONKEY_KING = Character(
        name="Monkey King",
        faction="Dynasty",
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/Monkey_King",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/8/88/Preview_art_Monkey_King_base.png",
    )

    JUNE = Character(
        name="June",
        faction="Dynasty",
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/June_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/8/86/Preview_art_June_default.png",
    )

    HONG_JOO = Character(
        name="Hong-Joo",
        faction="Dynasty",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Hong-Joo",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/c/c9/Preview_art_HongJoo_base.png",
    )

    JET = Character(
        name="Jet",
        faction="Dynasty",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Jet_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/6/61/Preview_art_Jet_base.png",
    )

    YUKKA = Character(
        name="Yukka",
        faction="Dynasty",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Yukka_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/6/6d/Preview_art_Yukka_base.png",
    )

    YUNLIN = Character(
        name="Yunlin",
        faction="Dynasty",
        isShadow=False,
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Yunlin_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/2/27/Preview_art_Yunlin_C_default.png",
    )

    # Herald characters

    AZUMA = Character(
        name="Azuma",
        faction="Heralds",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Azuma",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/d/de/Preview_art_Feldsher_base.png",
    )

    FIREGUARD = Character(
        name="Fireguard",
        faction="Heralds",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Fireguard",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/8/8e/Preview_art_Fireguard_base.png",
    )

    KIBO = Character(
        name="Kibo",
        faction="Heralds",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Kibo_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/3/38/Preview_art_Kibo_base.png",
    )

    LYNX = Character(
        name="Lynx",
        faction="Heralds",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Lynx_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/4/46/Preview_art_Lynx_base.png",
    )

    MIDNIGHT = Character(
        name="Midnight",
        faction="Heralds",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Midnight_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/d/de/Preview_art_Midnight_base.png",
    )

    RAIKICHI = Character(
        name="Raikichi",
        faction="Heralds",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Raikichi",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/9/9a/Preview_art_Raikichi_base.png",
    )

    ITU = Character(
        name="Itu",
        faction="Heralds",
        isShadow=False,
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/Itu_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/f/fc/Preview_art_Itu_base.png",
    )

    SHOGUN = Character(
        name="Shogun",
        faction="Heralds",
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/Shogun_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/2/22/Preview_art_Shogun_base.png",
    )

    COBRA = Character(
        name="Cobra",
        faction="Heralds",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Cobra",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/f/fc/Preview_art_Viper_base.png",
    )

    LING = Character(
        name="Ling",
        faction="Heralds",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Ling_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/d/df/Preview_art_Ling_base.png",
    )

    # Legion characters

    KATE = Character(
        name="Kate",
        faction="Legion",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Kate",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/e/ea/Preview_art_Liquidator_base.png",
    )

    IRONCLAD = Character(
        name="Ironclad",
        faction="Legion",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Ironclad_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/c/ce/Preview_art_Ironclad_base.png",
    )

    JACK_BULWARK = Character(
        name="Jack Bulwark",
        faction="Legion",
        category="Common",
        url="https://shadowfight.fandom.com/wiki/Jack_Bulwark",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/e/ea/Preview_art_Bulwark_base.png",
    )

    MARCUS = Character(
        name="Marcus",
        faction="Legion",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Marcus_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/8/89/Preview_art_Marcus_base.png",
    )

    LORD_GUIDEON = Character(
        name="Lord Guideon",
        faction="Legion",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Lord_Gideon_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/6/6d/Preview_art_Lord_Gideon_base.png",
    )

    GRAND_INQUISITOR = Character(
        name="Grand Inquisitor",
        faction="Legion",
        category="Epic",
        url="https://shadowfight.fandom.com/wiki/Grand_Inquisitor",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/2/2f/Preview_art_inquisitor_base.png",
    )

    KOTL = Character(
        name="King Of The Legion",
        faction="Legion",
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/King_of_the_Legion_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/8/80/Preview_art_King_base.png",
    )

    NONNA = Character(
        name="Nonna",
        faction="Legion",
        isShadow=False,
        category="Legendary",
        url="https://shadowfight.fandom.com/wiki/Nonna_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/3/34/Preview_art_Nonna_base.png",
    )

    HELGA = Character(
        name="Helga",
        faction="Legion",
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Helga_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/f/f1/Preview_art_Helga_base.png",
    )

    SARGE = Character(
        name="Sarge",
        faction="Legion",
        isShadow=False,
        category="Rare",
        url="https://shadowfight.fandom.com/wiki/Sarge_(SF4)",
        image_url="https://static.wikia.nocookie.net/shadowfight/images/b/b6/Preview_art_Sarge_base.png",
    )

    CHARACTERS: dict[list[Character]] = {
        "dynasty": [
            SHANG,
            BUTCHER,
            EMPEROR,
            XIANG_TZU,
            WIDOW,
            MONKEY_KING,
            JUNE,
            HONG_JOO,
            JET,
            YUKKA,
            YUNLIN,
        ],
        "heralds": [
            AZUMA,
            FIREGUARD,
            KIBO,
            LYNX,
            MIDNIGHT,
            RAIKICHI,
            ITU,
            SHOGUN,
            COBRA,
            LING,
        ],
        "legions": [
            KATE,
            IRONCLAD,
            JACK_BULWARK,
            MARCUS,
            LORD_GUIDEON,
            GRAND_INQUISITOR,
            KOTL,
            NONNA,
            HELGA,
            SARGE,
        ],
    }

    progress.remove_task(main_task)

    progress.console.log("[bold green]\x1b[1m✔\x1b[22m GLOBAL VARIABLES INITIALIZED.")
