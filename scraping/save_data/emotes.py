import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class Emote(Section):
    def __init__(
        self,
        Emotes: list[dict],
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.Emotes = Emotes
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def EM_process(
        self,
        emote: dict,
        request: APIRequestContext,
        progress: Progress,
        emoteImage_task: TaskID,
        emotePreview_task: TaskID,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/emotes"
        folder.mkdir(parents=True, exist_ok=True)

        emoteName: str = emote["name"]
        emote_images = [emote["image"]]
        emote_previews = [emote["preview"]]

        emote["image local"] = [None]
        emote["preview local"] = [None]

        for i, (emoteImage_url, emotePreview_url) in enumerate(
            zip_longest(emote_images, emote_previews)
        ):
            emoteImage_destFile = (
                folder
                / emoteName
                / f"{emoteName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(emoteImage_url))}"
            )
            emotePreview_destFile = (
                folder
                / emoteName
                / f"{emoteName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(emotePreview_url))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"{emoteName.title()}",
                    task_name="Emote Image",
                    task_id=emoteImage_task,
                    destination_file=emoteImage_destFile,
                    url=emoteImage_url,
                    result=emote["image local"],
                    section="emotes",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"{emoteName.title()}",
                    task_name="Emote Preview",
                    task_id=emotePreview_task,
                    destination_file=emotePreview_destFile,
                    url=emotePreview_url,
                    result=emote["preview local"],
                    section="emotes",
                    idx=i,
                    indent=2,
                ),
            )

    async def EM_main(self, progress: Progress):
        emotes_task = progress.add_task("[bold cyan]Emotes")
        emoteImage_task = progress.add_task("[bold cyan]Emote Image")
        emotePreview_task = progress.add_task("[bold cyan]Emote Preview")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for emote in self.Emotes:
                progress.update(emotes_task, description=f"[bold cyan]{emote['name']}")

                await self.EM_process(
                    emote=emote,
                    request=request,
                    progress=progress,
                    emoteImage_task=emoteImage_task,
                    emotePreview_task=emotePreview_task,
                )

            await browser.close()

        progress.remove_task(emoteImage_task)
        progress.remove_task(emotePreview_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/emotes/{self.name}_emotes_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Emotes, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(emotes_task)
