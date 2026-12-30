import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class Customization(Section):
    def __init__(self, Skins: dict[str, list], **kwargs):
        super().__init__(**kwargs)
        self.Skins = Skins
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def SK_process(
        self,
        skin: dict,
        request: APIRequestContext,
        progress: Progress,
        skinImage_task: TaskID,
        category: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/skins"
        folder.mkdir(parents=True, exist_ok=True)

        skin_names: list = list(skin.keys())
        skin_images: list = list(skin.values())

        skin["local"] = [None]

        for i, (skinImage_url, skinName) in enumerate(
            zip_longest(skin_images, skin_names)
        ):
            skinImage_destFile = (
                folder
                / category
                / f"{skinName.replace('.', '').replace('?', '')}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(skinImage_url))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Skin: {skinName}",
                    task_name="Skin Image",
                    task_id=skinImage_task,
                    destination_file=skinImage_destFile,
                    url=skinImage_url,
                    result=skin["local"],
                    section="skins",
                    idx=i,
                    indent=2,
                )
            )

    async def SK_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Categories")
        skins_task = progress.add_task("[bold cyan]Skins")
        skinImage_task = progress.add_task("[bold cyan]Skin Image")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.Skins:
                progress.update(
                    category_task, description=f"[bold cyan]Category: {category}"
                )
                for skin in self.Skins[category]:
                    progress.update(
                        skins_task,
                        description=f"\t[bold cyan]Skin: {next(iter(skin.keys()))}",
                    )

                    await self.SK_process(
                        skin=skin,
                        request=request,
                        progress=progress,
                        skinImage_task=skinImage_task,
                        category=category,
                    )
            await browser.close()

        progress.remove_task(skinImage_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/customizations/{self.name}_customizations_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Skins, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(skins_task)
        progress.remove_task(category_task)
