import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class Talent(Section):
    def __init__(self, Talents: list[dict[str, dict]], **kwargs):
        super().__init__(**kwargs)
        self.Talents = Talents
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def TA_process(
        self,
        talent: dict[str:dict],
        request: APIRequestContext,
        progress: Progress,
        talentNumber: int,
        talentOption1Image_task: TaskID,
        talentOption2Image_task: TaskID,
        talentShardIcon_task: TaskID,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/talents"
        folder.mkdir(parents=True, exist_ok=True)

        talentOption1_image = [talent["option 1"]["icon"]]
        talentOption2_image = [talent["option 2"]["icon"]]
        talentShard_icon = [talent["number of shard required"]["icon"]]

        talent["option 1"]["icon local"] = [None]
        talent["option 2"]["icon local"] = [None]
        talent["number of shard required"]["icon local"] = [None]

        for (
            talentOption1Image_url,
            talentOption2Image_url,
            TalentShardIcon_url,
        ) in zip_longest(talentOption1_image, talentOption2_image, talentShard_icon):
            talentOption1Image_destFile = (
                folder
                / f"talent {talentNumber}"
                / f"Option1___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(talentOption1Image_url))}"
            )
            talentOption2Image_destFile = (
                folder
                / f"talent {talentNumber}"
                / f"Option2___{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(talentOption2Image_url))}"
            )
            talentShardIcon_destFile = (
                folder
                / f"talent {talentNumber}"
                / f"Shard___{
                    GLOBAL_VAR.FILENAME_FROM_URL(
                        GLOBAL_VAR.GET_TRUE_URL(TalentShardIcon_url)
                    )
                }"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Talents: {talentNumber}",
                    task_name="Talent Option 1",
                    task_id=talentOption1Image_task,
                    destination_file=talentOption1Image_destFile,
                    url=talentOption1Image_url,
                    result=talent["option 1"]["icon local"],
                    section="talents",
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Talents: {talentNumber}",
                    task_name="Talent Option 2",
                    task_id=talentOption2Image_task,
                    destination_file=talentOption2Image_destFile,
                    url=talentOption2Image_url,
                    result=talent["option 2"]["icon local"],
                    section="talents",
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Talents: {talentNumber}",
                    task_name="Talent Shard Icon",
                    task_id=talentShardIcon_task,
                    destination_file=talentShardIcon_destFile,
                    url=TalentShardIcon_url,
                    result=talent["number of shard required"]["icon local"],
                    section="talents",
                    indent=2,
                ),
            )

    async def TA_main(self, progress: Progress):
        talents_task = progress.add_task("[bold cyan]Talents")
        talentOption1Image_task = progress.add_task("[bold cyan]Option 1 Image")
        talentOption2Image_task = progress.add_task("[bold cyan]Option 2 Image")
        talentShardIcon_task = progress.add_task("[bold cyan]Shard Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for i, talent in enumerate(self.Talents):
                progress.update(
                    talents_task,
                    description=f"[bold cyan]Talent: {i + 1}",
                )

                await self.TA_process(
                    talent=talent,
                    request=request,
                    progress=progress,
                    talentNumber=i + 1,
                    talentOption1Image_task=talentOption1Image_task,
                    talentOption2Image_task=talentOption2Image_task,
                    talentShardIcon_task=talentShardIcon_task,
                )

            await browser.close()

        progress.remove_task(talentOption1Image_task)
        progress.remove_task(talentOption2Image_task)
        progress.remove_task(talentShardIcon_task)

        task = progress.add_task("[bold cyan]Saving the local paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/talents"
            / f"{self.name}_talents_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Talents, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(talents_task)
