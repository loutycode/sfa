import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class MoveList(Section):
    def __init__(
        self,
        # ML_name: str,
        # ML_name_from_url: str,
        Attacks: dict[str : dict[str:list]],
        ShadowAttacks: dict[str : dict[str:list]],
        # ML_category: str = "",
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.Attacks = Attacks
        self.ShadowAttacks = ShadowAttacks
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )

    async def ATK_process(
        self,
        attack: dict,
        request: APIRequestContext,
        progress: Progress,
        attackPreview_task: TaskID,
        attackControlIcon_task: TaskID,
        category: str = "",
        caption: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/attacks"
        folder.mkdir(parents=True, exist_ok=True)

        attack_previews: list = attack["previews"]
        attack_controlIcons: list = attack["controls"]["icons"]

        attack["previews local"] = [None] * len(attack_previews)
        attack["controls"]["icons local"] = [None] * len(attack_controlIcons)

        for i, (attackPreview_url, attackControlIcon_url) in enumerate(
            zip_longest(attack_previews, attack_controlIcons)
        ):
            attackPreview_destFile = (
                folder
                / category
                / caption
                / attack["name"]
                / f"{attack['name']}_{i + 1}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(attackPreview_url))}"
            )
            attackControlIcon_destFile = (
                folder
                / category
                / caption
                / attack["name"]
                / f"{attack['name']}'s__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(attackControlIcon_url))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Attack: {attack['name']}",
                    task_name="Attack Preview",
                    task_id=attackPreview_task,
                    destination_file=attackPreview_destFile,
                    url=attackPreview_url,
                    result=attack["previews local"],
                    section="attacks",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Attack: {attack['name']}",
                    task_name="Attack Control Icon",
                    task_id=attackControlIcon_task,
                    destination_file=attackControlIcon_destFile,
                    url=attackControlIcon_url,
                    result=attack["controls"]["icons local"],
                    section="attacks",
                    idx=i,
                    indent=2,
                ),
            )

    async def SH_process(
        self,
        shadowAttack: dict,
        request: APIRequestContext,
        progress: Progress,
        shadowAttackPreview_task: TaskID,
        shadowAttackControlIcon_task: TaskID,
        shadowAttackIcon_task: TaskID,
        category: str = "",
        caption: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/shadowAttacks"
        folder.mkdir(parents=True, exist_ok=True)

        shadowAttack_previews: list = shadowAttack["previews"]
        shadowAttack_controlIcons: list = shadowAttack["controls"]["icons"]
        shadowAttack_Icons: list = shadowAttack["icons"]

        shadowAttack["previews local"] = [None] * len(shadowAttack_previews)
        shadowAttack["controls"]["icons local"] = [None] * len(
            shadowAttack_controlIcons
        )
        shadowAttack["icons local"] = [None] * len(shadowAttack_Icons)

        for i, (
            shadowAttackPreview_url,
            shadowAttackControlIcon_url,
            shadowAttackIcon_url,
        ) in enumerate(
            zip_longest(
                shadowAttack_previews, shadowAttack_controlIcons, shadowAttack_Icons
            )
        ):
            shadowAttackPreview_destFile = (
                folder
                / category
                / caption
                / shadowAttack["name"].replace("/", "___")
                / f"{shadowAttack['name'].replace('/', '___')}_{i + 1}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(shadowAttackPreview_url))}".replace(
                    "/", "___"
                )
            )
            shadowAttackControlIcon_destFile = (
                folder
                / category
                / caption
                / shadowAttack["name"].replace("/", "___")
                / f"{shadowAttack['name'].replace('/', '___')}'s__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(shadowAttackControlIcon_url))}".replace(
                    "/", "___"
                )
            )
            shadowAttackIcon_destFile = (
                folder
                / category
                / caption
                / shadowAttack["name"].replace("/", "___")
                / f"{shadowAttack['name'].replace('/', '___')}'s__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(shadowAttackIcon_url))}".replace(
                    "/", "___"
                )
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Shadow Attack: {shadowAttack['name']}",
                    task_name="Shadow Attack Preview",
                    task_id=shadowAttackPreview_task,
                    destination_file=shadowAttackPreview_destFile,
                    url=shadowAttackPreview_url,
                    result=shadowAttack["previews local"],
                    section="shadowAbilities",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Shadow Attack: {shadowAttack['name']}",
                    task_name="Shadow Attack Control Icon",
                    task_id=shadowAttackControlIcon_task,
                    destination_file=shadowAttackControlIcon_destFile,
                    url=shadowAttackControlIcon_url,
                    result=shadowAttack["controls"]["icons local"],
                    section="shadowAbilities",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Shadow Attack: {shadowAttack['name']}",
                    task_name="Shadow Attack Icon",
                    task_id=shadowAttackIcon_task,
                    destination_file=shadowAttackIcon_destFile,
                    url=shadowAttackIcon_url,
                    result=shadowAttack["icons local"],
                    section="shadowAbilities",
                    idx=i,
                    indent=2,
                ),
            )

    async def ATK_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Category")
        attacks_task = progress.add_task("[bold cyan]Attacks")
        attackPreview_task = progress.add_task("[bold cyan]Attack Preview")
        attackControlIcon_task = progress.add_task("[bold cyan]Attack Control Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.Attacks:
                progress.update(
                    category_task, description=f"[bold cyan]{category} category"
                )
                for caption, attacks in self.Attacks[category].items():
                    for attack in attacks:
                        progress.update(
                            attacks_task,
                            description=f"{'\t' * 1}[bold cyan]{self.name if len(self.Attacks[category]) == 1 else caption} Attacks: {attack['name']}",
                        )

                        await self.ATK_process(
                            attack=attack,
                            request=request,
                            progress=progress,
                            attackPreview_task=attackPreview_task,
                            attackControlIcon_task=attackControlIcon_task,
                            category=category,
                            caption=f"{self.name} Attacks"
                            if len(self.Attacks["Original"]) == 1
                            else caption,
                        )
            await browser.close()

        progress.remove_task(attackPreview_task)
        progress.remove_task(attackControlIcon_task)

        task = progress.add_task("[bold cyan]Saving the local paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/moveLists/{self.name}_moveLists_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Attacks, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(attacks_task)
        progress.remove_task(category_task)

    async def SH_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Category")
        shadowAttacks_task = progress.add_task("[bold cyan]Shadow Attacks")
        shadowAttackPreview_task = progress.add_task("[bold cyan]Shadow Attack Preview")
        shadowAttackControlIcon_task = progress.add_task(
            "[bold cyan]Shadow Attack Control Icon"
        )
        shadowAttackIcon_task = progress.add_task("[bold cyan]Shaodw Attack Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.ShadowAttacks:
                progress.update(
                    category_task, description=f"[bold cyan]{category} category"
                )
                for caption, shadow_attacks in self.ShadowAttacks[category].items():
                    for shadow_attack in shadow_attacks:
                        progress.update(
                            shadowAttacks_task,
                            description=f"{'\t' * 1}[bold cyan]{self.name if len(self.ShadowAttacks[category]) == 1 else caption} Shadow Attacks: {shadow_attack['name']}",
                        )

                        await self.SH_process(
                            shadowAttack=shadow_attack,
                            request=request,
                            progress=progress,
                            shadowAttackPreview_task=shadowAttackPreview_task,
                            shadowAttackControlIcon_task=shadowAttackControlIcon_task,
                            shadowAttackIcon_task=shadowAttackIcon_task,
                            category=category,
                            caption=f"{self.name} Attacks"
                            if len(self.ShadowAttacks[category]) == 1
                            else caption,
                        )

            await browser.close()

        progress.remove_task(shadowAttackPreview_task)
        progress.remove_task(shadowAttackControlIcon_task)
        progress.remove_task(shadowAttackIcon_task)

        task = progress.add_task("[bold cyan]Saving the local path json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/moveLists/{self.name}_moveLists_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.ShadowAttacks, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )
        progress.remove_task(task)

        progress.remove_task(shadowAttacks_task)
        progress.remove_task(category_task)
