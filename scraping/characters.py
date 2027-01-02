import json

# from collections.abc import Callable
# from typing import Any
import GLOBAL_VAR
from bs4 import BeautifulSoup
from rich.progress import Progress
from save_data.customizations import Customization
from save_data.emotes import Emote
from save_data.hero_levels import HeroLevel
from save_data.move_lists import MoveList
from save_data.talents import Talent
from save_data.unique_abilities import UniqueAbilities
from save_data.voice_lines import VoiceLine
from scraping.playable_character import PlayableCharacter


class Character(
    PlayableCharacter,
    UniqueAbilities,
    MoveList,
    HeroLevel,
    Talent,
    Customization,
    Emote,
    VoiceLine,
):
    def __init__(
        self,
        name: str,
        faction: str,
        category: str,
        url: str,
        image_url: str,
        isShadow: bool = True,
        isEmote: bool = True,
    ):
        self.name = name
        self.faction = faction
        self.category = category
        self.url = url
        self.image_url = image_url
        self.name_from_url = url.split("/")[-1]
        self.isShadow = isShadow
        self.isEmote = isEmote
        self.__detailed_attributes()

    def __detailed_attributes(self):
        with GLOBAL_VAR.PROGRESS as progress:
            UA_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/uniqueAbilities/{self.name.lower()}__uniqueAbilities.json"
            )
            ML_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/moveLists/{self.name.lower()}__moveLists.json"
            )
            HL_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/heroLevels/{self.name.lower()}__heroLevels.json"
            )
            TA_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/talents/{self.name.lower()}__talents.json"
            )
            CT_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/customizations/{self.name.lower()}__customizations.json"
            )
            VL_filePath = (
                GLOBAL_VAR.ASSET_FOLDER
                / f"links/{self.name.lower()}/voiceLines/{self.name.lower()}__voiceLines.json"
            )

            if not UA_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="uniqueAbilities",
                    section="Unique Abilities",
                )
            if not ML_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="moveLists",
                    section="Move Lists",
                )
            if not HL_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="heroLevels",
                    section="Hero Levels",
                )
            if not TA_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="talents",
                    section="Talents",
                )
            if not CT_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="customizations",
                    section="Customizations",
                )
            if not VL_filePath.is_file():
                self.save_details_json_file(
                    name=self.name,
                    progress=progress,
                    destination="voiceLines",
                    section="Voice Lines",
                )

            UAbilities = json.loads(UA_filePath.read_text(encoding="utf-8"))
            MoveLists = json.loads(ML_filePath.read_text(encoding="utf-8"))
            Attacks = MoveLists["attack"]
            if self.isShadow:
                ShadowAttacks = MoveLists["shadow"]
            else:
                ShadowAttacks = {}
            HeroLevels = json.loads(HL_filePath.read_text(encoding="utf-8"))
            Talents = json.loads(TA_filePath.read_text(encoding="utf-8"))
            customizations = json.loads(CT_filePath.read_text(encoding="utf-8"))
            Skins = customizations["Skins"]
            Weapons = customizations["Weapons"]
            Stances = customizations["Stances"]
            VictoryPoses = customizations["Victory Poses"]
            Taunts = customizations["Taunts"]
            if self.isEmote:
                EM_filePath = (
                    GLOBAL_VAR.ASSET_FOLDER
                    / f"links/{self.name.lower()}/emotes/{self.name.lower()}__emotes.json"
                )
                if not EM_filePath.is_file():
                    self.save_details_json_file(
                        name=self.name,
                        progress=progress,
                        destination="emotes",
                        section="Emotes",
                    )
                Emotes = json.loads(EM_filePath.read_text(encoding="utf-8"))
            else:
                Emotes = []
            VoiceLines = json.loads(VL_filePath.read_text(encoding="utf-8"))

            super().__init__(
                character_h2s=self.details(progress=progress, init=True),
                name=self.name,
                name_from_url=self.name_from_url,
                UAbilities=UAbilities,
                Attacks=Attacks,
                ShadowAttacks=ShadowAttacks,
                HeroLevels=HeroLevels,
                Talents=Talents,
                Skins=Skins,
                Weapons=Weapons,
                Stances=Stances,
                VictoryPoses=VictoryPoses,
                Taunts=Taunts,
                Emotes=Emotes,
                VoiceLines=VoiceLines,
                category=self.category,
            )

    def json_file_path_extractor(self, section: str):
        return (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name_from_url}/{section}/{self.name_from_url}_{section}.json"
        )

    def save_details_json_file(
        self,
        name: str,
        progress: Progress,
        destination: str,
        section: str,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"links/{name.lower()}/{destination}"
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / f"{name.lower()}__{destination}.json"
        H2S = self.details(progress=progress)

        if section == "Unique Abilities":
            data = PlayableCharacter(H2S).unique_abilities()
        elif section == "Move Lists":
            data = PlayableCharacter(H2S).move_lists()
        elif section == "Hero Levels":
            data = PlayableCharacter(H2S).hero_levels()
        elif section == "Talents":
            data = PlayableCharacter(H2S).talents()
        elif section == "Customizations":
            data = PlayableCharacter(H2S).customizations()
        elif section == "Emotes":
            data = PlayableCharacter(H2S).emotes()
        elif section == "Voice Lines":
            data = PlayableCharacter(H2S).voice_lines()

        task = progress.add_task(f"[bold cyan]Saving {name}'s {destination} details...")
        file_path.write_text(
            json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8"
        )

        progress.remove_task(task)
        progress.console.log(
            f"[bold green]✔[bold green] {name} {destination.replace('_', ' ')} details saved to [bold cyan]{file_path}"
        )

    def details(self, progress: Progress, init: bool = False):
        task = progress.add_task(
            f"[bold cyan]Fetching {self.name.upper()} page's H2 tags..."
        )
        character_html_file = GLOBAL_VAR.HTML_DIR / f"{self.name.lower()}.html"

        if character_html_file.is_file():
            progress.update(
                task, description=f"[bold cyan]{self.name.upper()} html file exist."
            )
        else:
            progress.update(
                task,
                description=f"[bold cyan]{self.name.upper()} html file does not exist!",
            )
            GLOBAL_VAR.SAVE_HTML(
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

        if not init:
            progress.console.log(
                f"[bold green]✔[/][bold cyan] {self.name.upper()} h2 tags retrieved."
            )

        return h2s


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
    isEmote=False,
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
    isEmote=False,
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
    isEmote=False,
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
    isEmote=False,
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
    isEmote=False,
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
        HONG_JOO,
        JET,
        YUKKA,
        YUNLIN,
        BUTCHER,
        EMPEROR,
        XIANG_TZU,
        WIDOW,
        MONKEY_KING,
        JUNE,
    ],
    "heralds": [
        AZUMA,
        FIREGUARD,
        COBRA,
        LING,
        KIBO,
        LYNX,
        MIDNIGHT,
        RAIKICHI,
        ITU,
        SHOGUN,
    ],
    "legions": [
        KATE,
        IRONCLAD,
        JACK_BULWARK,
        HELGA,
        SARGE,
        MARCUS,
        LORD_GUIDEON,
        GRAND_INQUISITOR,
        KOTL,
        NONNA,
    ],
}
