import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID


class UniqueAbilities:
    def __init__(
        self,
        name: str,
        name_from_url: str,
        UAbilities: list | dict,
        category: str = "",
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.name = name
        self.name_from_url = name_from_url
        self.UAbilities = UAbilities
        self.category = category
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def process(
        self,
        uniqueAbility: dict,
        request: APIRequestContext,
        progress: Progress,
        uniqueAbilityPreview_task: TaskID,
        uniqueAbilityIcon_task: TaskID,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/uniqueAbilities"
        folder.mkdir(parents=True, exist_ok=True)

        uniqueAbility_previews: list = uniqueAbility["previews"]
        uniqueAbility_icons: list = uniqueAbility["icons"]

        uniqueAbility["previews local"] = [None] * len(uniqueAbility_previews)
        uniqueAbility["icons local"] = [None] * len(uniqueAbility_icons)

        for i, (uniqueAbilityPreview_url, uniqueAbilityIcon_url) in enumerate(
            zip_longest(uniqueAbility_previews, uniqueAbility_icons)
        ):
            if self.category:
                uniqueAbilityPreview_destFile = (
                    folder
                    / self.category
                    / uniqueAbility["name"]
                    / f"{uniqueAbility['name']}___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(uniqueAbilityPreview_url))}"
                )
                uniqueAbilityIcon_destFile = (
                    folder
                    / self.category
                    / uniqueAbility["name"]
                    / f"{uniqueAbility['name']}___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(uniqueAbilityIcon_url))}"
                )
            else:
                uniqueAbilityPreview_destFile = (
                    folder
                    / uniqueAbility["name"]
                    / f"{uniqueAbility['name']}_{i + 1}___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(uniqueAbilityPreview_url))}"
                )
                uniqueAbilityIcon_destFile = (
                    folder
                    / uniqueAbility["name"]
                    / f"{uniqueAbility['name']}_{i + 1}___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(uniqueAbilityIcon_url))}"
                )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Unique Ability: {uniqueAbility['name']}",
                    task_name="Ability preview",
                    task_id=uniqueAbilityPreview_task,
                    destination_file=uniqueAbilityPreview_destFile,
                    url=uniqueAbilityPreview_url,
                    result=uniqueAbility["previews local"],
                    section="uniqueAbilities",
                    idx=i,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Unique Ability: {uniqueAbility['name']}",
                    task_name="Abilityb icon",
                    task_id=uniqueAbilityIcon_task,
                    destination_file=uniqueAbilityIcon_destFile,
                    url=uniqueAbilityIcon_url,
                    result=uniqueAbility["icons local"],
                    section="uniqueAbilities",
                    idx=i,
                ),
            )

    async def main_1(self, progress: Progress):
        uniqueAbilities_task = progress.add_task("[bold cyan]Unique Abilities")
        uniqueAbilityPreview_task = progress.add_task("[bold cyan]Preview")
        uniqueAbilityIcon_task = progress.add_task("[bolde cyan]Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for uniqueAbility in self.UAbilities:
                progress.update(
                    uniqueAbilities_task,
                    description=f"[bold cyan]Unique Ability: {uniqueAbility['name']}",
                )
                await self.process(
                    uniqueAbility=uniqueAbility,
                    request=request,
                    progress=progress,
                    uniqueAbilityPreview_task=uniqueAbilityPreview_task,
                    uniqueAbilityIcon_task=uniqueAbilityIcon_task,
                )
            await browser.close()

        progress.remove_task(uniqueAbilityPreview_task)
        progress.remove_task(uniqueAbilityIcon_task)

        task = progress.add_task("[bold cyan]Saving the local paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/uniqueAbilities/{self.name}_uniqueAbilities_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.UAbilities, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(uniqueAbilities_task)

    async def main_2(self, progress: Progress):
        uniqueAbilities_task = progress.add_task("[bold #0087ff]Unique Abilities")
        uniqueAbilitiesPreview_task = progress.add_task("[bold #0087ff]Preview")
        uniqueAbilitiesIcon_task = progress.add_task("[bold #0087ff]Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category, uniqueAbilities in self.UAbilities.items():
                progress.update(
                    uniqueAbilities_task, description=f"[bold cyab]{category} category"
                )

                for uniqueAbility in uniqueAbilities:
                    await self.process(
                        uniqueAbility=uniqueAbility,
                        request=request,
                        progress=progress,
                        uniqueAbilityPreview_task=uniqueAbilitiesPreview_task,
                        uniqueAbilityIcon_task=uniqueAbilitiesIcon_task,
                        uniqueAbilities_task=uniqueAbilities_task,
                    )
            await browser.close()

        progress.remove_task(uniqueAbilitiesPreview_task)
        progress.remove_task(uniqueAbilitiesIcon_task)

        task = progress.add_task("[bold cyan]Saving the local paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/uniqueAbilities/{self.name}_uniqueAbilities_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.UAbilities, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(uniqueAbilities_task)


if __name__ == "__main__":
    import characters

    file_path = (
        GLOBAL_VAR.ASSET_FOLDER
        / f"links/{characters.IRONCLAD.name_from_url}/uniqueAbilities/{characters.IRONCLAD.name_from_url}__uniqueAbilities.json"
    )
    IC_ua = UniqueAbilities()
