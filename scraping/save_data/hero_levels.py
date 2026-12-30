import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class HeroLevel(Section):
    def __init__(self, HeroLevels: list[dict[str, dict]], **kwargs):
        super().__init__(**kwargs)
        self.HeroLevels = HeroLevels
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def HL_process(
        self,
        heroLevel: dict[str:dict],
        request: APIRequestContext,
        progress: Progress,
        heroLevelCard_task: TaskID,
        heroLevelCoin_task: TaskID,
        heroLevelXP_task: TaskID,
        heroLevelAttribute_task: TaskID,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/heroLevels"
        folder.mkdir(parents=True, exist_ok=True)

        heroLevel_cards = [heroLevel["number of cards required"]["card icon"]]
        heroLevel_coins = [heroLevel["cost to level up"]["coin icon"]]
        heroLevel_xps = [heroLevel["xp gained"]["xp icon"]]
        heroLevel_attributes = [
            attribute["icon"]
            for _, attribute in heroLevel["attributes increase"].items()
        ]

        heroLevel["number of cards required"]["card icon local"] = [None] * len(
            heroLevel_cards
        )
        heroLevel["cost to level up"]["coin icon local"] = [None] * len(heroLevel_coins)
        heroLevel["xp gained"]["xp icon local"] = [None] * len(heroLevel_xps)
        heroLevel["attributes increase local"] = [None] * len(heroLevel_attributes)

        for i, (
            heroLevelCard_url,
            heroLevelCoin_url,
            heroLevelXP_url,
            heroLevelAttribute_url,
        ) in enumerate(
            zip_longest(
                heroLevel_cards, heroLevel_coins, heroLevel_xps, heroLevel_attributes
            )
        ):
            heroLevelCard_destFile = (
                folder
                / f"Level {heroLevel['level']}"
                / GLOBAL_VAR.FILENAME_FROM_URL(
                    GLOBAL_VAR.GET_TRUE_URL(heroLevelCard_url)
                )
            )
            heroLevelCoin_destFile = (
                folder
                / f"Level {heroLevel['level']}"
                / GLOBAL_VAR.FILENAME_FROM_URL(
                    GLOBAL_VAR.GET_TRUE_URL(heroLevelCoin_url)
                )
            )
            heroLevelXP_destFile = (
                folder
                / f"Level {heroLevel['level']}"
                / GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(heroLevelXP_url))
            )
            heroLevelAttribute_destFile = (
                folder
                / f"Level {heroLevel['level']}"
                / GLOBAL_VAR.FILENAME_FROM_URL(
                    GLOBAL_VAR.GET_TRUE_URL(heroLevelAttribute_url)
                )
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Hero Level: {heroLevel['level']}",
                    task_name="Hero Level Card",
                    task_id=heroLevelCard_task,
                    destination_file=heroLevelCard_destFile,
                    url=heroLevelCard_url,
                    result=heroLevel["number of cards required"]["card icon local"],
                    section="heroLevels",
                    idx=i,
                    indent=2,
                    isHeroLevel=True,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Hero Level: {heroLevel['level']}",
                    task_name="Hero Level Coin",
                    task_id=heroLevelCoin_task,
                    destination_file=heroLevelCoin_destFile,
                    url=heroLevelCoin_url,
                    result=heroLevel["cost to level up"]["coin icon local"],
                    section="heroLevels",
                    idx=i,
                    indent=2,
                    isHeroLevel=True,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Hero Level: {heroLevel['level']}",
                    task_name="Hero Level XP",
                    task_id=heroLevelXP_task,
                    destination_file=heroLevelXP_destFile,
                    url=heroLevelXP_url,
                    result=heroLevel["xp gained"]["xp icon local"],
                    section="heroLevels",
                    idx=i,
                    indent=2,
                    isHeroLevel=True,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Hero Level: {heroLevel['level']}",
                    task_name="Hero Level Attribute",
                    task_id=heroLevelAttribute_task,
                    destination_file=heroLevelAttribute_destFile,
                    url=heroLevelAttribute_url,
                    result=heroLevel["attributes increase local"],
                    section="heroLevels",
                    idx=i,
                    indent=2,
                    isHeroLevel=True,
                ),
            )

    async def HL_main(self, progress: Progress):
        heroLevels_task = progress.add_task("[bold cyan]Hero Levels")
        heroLevelCard_task = progress.add_task("[bold cyan]Card")
        heroLevelCoin_task = progress.add_task("[bold cyan]Coin")
        heroLevelXP_task = progress.add_task("[bod cyan]XP")
        heroLevelAttribute_task = progress.add_task("[bold cyan]Attribute")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            HeroLevels = [
                heroLevel
                for heroLevel in self.HeroLevels
                if heroLevel["xp gained"] != 0
            ]
            for heroLevel in HeroLevels:
                progress.update(
                    heroLevels_task,
                    description=f"[bold cyan]Hero Level: {heroLevel['level']}",
                )

                await self.HL_process(
                    heroLevel=heroLevel,
                    request=request,
                    progress=progress,
                    heroLevelCard_task=heroLevelCard_task,
                    heroLevelCoin_task=heroLevelCoin_task,
                    heroLevelXP_task=heroLevelXP_task,
                    heroLevelAttribute_task=heroLevelAttribute_task,
                )

            await browser.close()

        progress.remove_task(heroLevelCard_task)
        progress.remove_task(heroLevelCoin_task)
        progress.remove_task(heroLevelXP_task)
        progress.remove_task(heroLevelAttribute_task)

        task = progress.add_task("[bold cyan]Saving the local paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/heroLevels"
            / f"{self.name}_heroLevels_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.HeroLevels, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(heroLevels_task)
