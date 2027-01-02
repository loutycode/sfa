import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class Customization(Section):
    def __init__(
        self,
        Skins: dict[str, list],
        Weapons: dict[str, list],
        Stances: dict[str, list],
        VictoryPoses: dict[str, list],
        Taunts: dict[str, list],
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.Skins = Skins
        self.Weapons = Weapons
        self.Stances = Stances
        self.VictoryPoses = VictoryPoses
        self.Taunts = Taunts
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

    async def LWP_progress(
        self,
        legendaryForm: dict,
        formName: str,
        legendaryWeaponImage_url: str,
        legendaryWeaponImage_result: dict,
        legendaryWeaponName: str,
        request: APIRequestContext,
        progress: Progress,
        legendaryWeaponImage_task: TaskID,
        formImage_task: TaskID,
        formStatIcon_task: TaskID,
        formIcon_task: TaskID,
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/weapons"
        folder.mkdir(parents=True, exist_ok=True)

        form_images = [legendaryForm["preview"]]
        form_statsIcons = [stat["icon"] for stat in legendaryForm["stats"]["icons"]]
        form_icons = [legendaryForm["icon"]]

        legendaryForm["preview local"] = [None] * len(form_images)
        legendaryForm["icon local"] = [None] * len(form_icons)
        legendaryForm["stats"]["icons local"] = [None] * len(form_statsIcons)

        for i, (formImage_url, formStatIcon_url, formIcon_url) in enumerate(
            zip_longest(form_images, form_statsIcons, form_icons)
        ):
            legendaryWeaponImage_destFile = (
                folder
                / "Legendary"
                / legendaryWeaponName
                / f"{legendaryWeaponName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(legendaryWeaponImage_url))}"
            )
            formImage_destFile = (
                folder
                / "Legendary"
                / legendaryWeaponName
                / f"{formName}"
                / f"{formName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(formImage_url))}"
            )
            formStatIcon_destFile = (
                folder
                / "Legendary"
                / legendaryWeaponName
                / f"{formName}"
                / f"{formName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(formStatIcon_url))}"
            )
            formIcon_destFile = (
                folder
                / "Legendary"
                / legendaryWeaponName
                / f"{formName}"
                / f"{formName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(formIcon_url))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Legendary Weapon {legendaryWeaponName}",
                    task_name="Legendary Weapon Image",
                    task_id=legendaryWeaponImage_task,
                    destination_file=legendaryWeaponImage_destFile,
                    url=legendaryWeaponImage_url,
                    result=legendaryWeaponImage_result,
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=legendaryWeaponName,
                    legendaryWeaponName=legendaryWeaponName,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Legendary Weapon {legendaryWeaponName}",
                    task_name=f"Legendary Weapon form '{formName}' image",
                    task_id=formImage_task,
                    destination_file=formImage_destFile,
                    url=formImage_url,
                    result=legendaryForm["preview local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=formName,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Legendary Weapon {legendaryWeaponName}",
                    task_name=f"Legendary Weapon form '{formName}' Stat Icon",
                    task_id=formStatIcon_task,
                    destination_file=formStatIcon_destFile,
                    url=formStatIcon_url,
                    result=legendaryForm["stats"]["icons local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=formName,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Legendary Weapon {legendaryWeaponName}",
                    task_name=f"Legendary Weapon form '{formName}' icon",
                    task_id=formIcon_task,
                    destination_file=formIcon_destFile,
                    url=formIcon_url,
                    result=legendaryForm["icon local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=formName,
                ),
            )

    async def WP_process(
        self,
        weapon: dict,
        request: APIRequestContext,
        progress: Progress,
        weaponImage_task: TaskID,
        weaponStatIcon_task: TaskID,
        weaponIcon_task: TaskID,
        category: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/weapons"
        folder.mkdir(parents=True, exist_ok=True)

        weaponName = weapon["name"].replace(".", "").replace("?", "")
        weapon_images = [weapon["preview"]]
        weapon_statsIcons = [stat["icon"] for stat in weapon["stats"]["icons"]]
        weapon_icons = [weapon["icon"]]

        weapon["preview local"] = [None] * len(weapon_images)
        weapon["icon local"] = [None] * len(weapon_icons)
        weapon["stats"]["icons local"] = [None] * len(weapon_statsIcons)

        for i, (
            weaponImage_url,
            weaponStatIcon_url,
            weaponIcon_url,
        ) in enumerate(zip_longest(weapon_images, weapon_statsIcons, weapon_icons)):
            weaponImage_destFile = (
                folder
                / category
                / f"{weaponName}"
                / f"{weaponName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(weaponImage_url))}"
            )
            weaponStatIcon_destFile = (
                folder
                / category
                / f"{weaponName}"
                / f"{weaponName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(weaponStatIcon_url))}"
            )
            weaponIcon_destFile = (
                folder
                / category
                / f"{weaponName}"
                / f"{weaponName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(weaponIcon_url))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Weapon: {weaponName}",
                    task_name="Weapon Image",
                    task_id=weaponImage_task,
                    destination_file=weaponImage_destFile,
                    url=weaponImage_url,
                    result=weapon["preview local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=weaponName,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Weapon: {weaponName}",
                    task_name="Weapon Stat Icon",
                    task_id=weaponStatIcon_task,
                    destination_file=weaponStatIcon_destFile,
                    url=weaponStatIcon_url,
                    result=weapon["stats"]["icons local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=weaponName,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Weapon: {weaponName}",
                    task_name="Weapon Icon",
                    task_id=weaponIcon_task,
                    destination_file=weaponIcon_destFile,
                    url=weaponIcon_url,
                    result=weapon["icon local"],
                    section="weapons",
                    idx=i,
                    indent=2,
                    isWeapon=True,
                    weaponName=weaponName,
                ),
            )

    async def ST_process(
        self,
        stance: dict,
        request: APIRequestContext,
        progress: Progress,
        stanceImage_task: TaskID,
        stancePreview_task: TaskID,
        category: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/stances"
        folder.mkdir(parents=True, exist_ok=True)

        stanceName = stance["name"].replace(".", "").replace("?", "")
        stance_images = [stance["image"]]
        stance_previews = stance["previews"]

        stance["image local"] = [None]
        stance["previews local"] = [None] * len(stance_previews)

        for i, (stanceImage_url, stancePreview) in enumerate(
            zip_longest(stance_images, stance_previews)
        ):
            stanceImage_destFile = (
                folder
                / category
                / stanceName
                / f"{stanceName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(stanceImage_url))}"
            )
            stancePreview_destFile = (
                folder
                / category
                / stanceName
                / f"{next(iter(stancePreview.keys())).replace('"', '')}"
                / f"{next(iter(stancePreview.keys())).replace('"', '')}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(next(iter(stancePreview.values()))))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Stance: {stanceName}",
                    task_name="Stance Image",
                    task_id=stanceImage_task,
                    destination_file=stanceImage_destFile,
                    url=stanceImage_url,
                    result=stance["image local"],
                    section="stances",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Stance: {stanceName}",
                    task_name=f"Stance Preview: {next(iter(stancePreview.keys()))}",
                    task_id=stancePreview_task,
                    destination_file=stancePreview_destFile,
                    url=next(iter(stancePreview.values())),
                    result=stance["previews local"],
                    section="stances",
                    idx=i,
                    indent=2,
                ),
            )

    async def VP_process(
        self,
        victoryPose: dict,
        request: APIRequestContext,
        progress: Progress,
        victoryPoseImage_task: TaskID,
        victoryPosePreview_task: TaskID,
        category: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/victoryPoses"
        folder.mkdir(parents=True, exist_ok=True)

        victoryPoseName = victoryPose["name"].replace(".", "").replace("?", "")
        victoryPose_images = [victoryPose["image"]]
        victoryPose_previews = victoryPose["previews"]

        victoryPose["image local"] = [None]
        victoryPose["previews local"] = [None] * len(victoryPose_previews)

        for i, (victoryPoseImage_url, victoryPosePreview) in enumerate(
            zip_longest(victoryPose_images, victoryPose_previews)
        ):
            victoryPoseImage_destFile = (
                folder
                / category
                / victoryPoseName
                / f"{victoryPoseName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(victoryPoseImage_url))}"
            )
            victoryPosePreview_destFile = (
                folder
                / category
                / victoryPoseName
                / f"{next(iter(victoryPosePreview.keys())).replace('"', '')}"
                / f"{next(iter(victoryPosePreview.keys())).replace('"', '')}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(next(iter(victoryPosePreview.values()))))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Victory Pose: {victoryPoseName}",
                    task_name="Stance Image",
                    task_id=victoryPoseImage_task,
                    destination_file=victoryPoseImage_destFile,
                    url=victoryPoseImage_url,
                    result=victoryPose["image local"],
                    section="stances",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Victory Pose: {victoryPoseName}",
                    task_name=f"victoryPose Preview: {next(iter(victoryPosePreview.keys()))}",
                    task_id=victoryPosePreview_task,
                    destination_file=victoryPosePreview_destFile,
                    url=next(iter(victoryPosePreview.values())),
                    result=victoryPose["previews local"],
                    section="victoryPoses",
                    idx=i,
                    indent=2,
                ),
            )

    async def TT_process(
        self,
        taunt: dict,
        request: APIRequestContext,
        progress: Progress,
        tauntImage_task: TaskID,
        tauntPreview_task: TaskID,
        category: str = "",
    ):
        folder = GLOBAL_VAR.ASSET_FOLDER / f"data/{self.name}/taunts"
        folder.mkdir(parents=True, exist_ok=True)

        tauntName = taunt["name"].replace(".", "").replace("?", "")
        taunt_images = [taunt["image"]]
        taunt_previews = taunt["previews"]

        taunt["image local"] = [None]
        taunt["previews local"] = [None] * len(taunt_previews)

        for i, (tauntImage_url, tauntPreview) in enumerate(
            zip_longest(taunt_images, taunt_previews)
        ):
            tauntImage_destFile = (
                folder
                / category
                / tauntName
                / f"{tauntName}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(tauntImage_url))}"
            )
            tauntPreview_destFile = (
                folder
                / category
                / tauntName
                / f"{next(iter(tauntPreview.keys())).replace('"', '')}"
                / f"{next(iter(tauntPreview.keys())).replace('"', '')}__{GLOBAL_VAR.FILENAME_FROM_URL(GLOBAL_VAR.GET_TRUE_URL(next(iter(tauntPreview.values()))))}"
            )

            await asyncio.gather(
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Taunt: {tauntName}",
                    task_name="Taunt Image",
                    task_id=tauntImage_task,
                    destination_file=tauntImage_destFile,
                    url=tauntImage_url,
                    result=taunt["image local"],
                    section="taunts",
                    idx=i,
                    indent=2,
                ),
                GLOBAL_VAR.DOWNLOAD(
                    name=self.name_from_url,
                    request=request,
                    sem=self.sem,
                    progress=progress,
                    global_action=f"Taunt: {tauntName}",
                    task_name=f"Taunt Preview: {next(iter(tauntPreview.keys()))}",
                    task_id=tauntPreview_task,
                    destination_file=tauntPreview_destFile,
                    url=next(iter(tauntPreview.values())),
                    result=taunt["previews local"],
                    section="taunts",
                    idx=i,
                    indent=2,
                ),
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
            / f"links/{self.name}/customizations/{self.name}_skins_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Skins, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(skins_task)
        progress.remove_task(category_task)

    async def WP_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Categories")
        weapons_task = progress.add_task("[bold cyan]Weapons")
        weaponImage_task = progress.add_task("[bold cyan]Weapon Image")
        weaponStatIcon_task = progress.add_task("[bold cyan]Weapon Stat Icon")
        weaponIcon_task = progress.add_task("[bold cyan]Weapon Icon")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.Weapons:
                progress.update(
                    category_task, description=f"[bold cyan]Category: {category}"
                )
                if category != "Legendary":
                    for weapon in self.Weapons[category]:
                        progress.update(
                            weapons_task,
                            description=f"\t[bold cyan]Weapon: {weapon['name']}",
                        )

                        await self.WP_process(
                            weapon=weapon,
                            request=request,
                            progress=progress,
                            weaponImage_task=weaponImage_task,
                            weaponStatIcon_task=weaponStatIcon_task,
                            weaponIcon_task=weaponIcon_task,
                            category=category,
                        )
                else:
                    legendaryWeaponImage_task = progress.add_task(
                        "[bold cyan]Legendary Weapon image"
                    )
                    for legendary_weapon in self.Weapons[category]:
                        legendary_weapon["image local"] = [None]
                        for formName, form in legendary_weapon["forms"].items():
                            await self.LWP_progress(
                                legendaryForm=form,
                                formName=formName,
                                legendaryWeaponImage_url=legendary_weapon["image"],
                                legendaryWeaponImage_result=legendary_weapon[
                                    "image local"
                                ],
                                legendaryWeaponName=legendary_weapon["name"],
                                request=request,
                                progress=progress,
                                legendaryWeaponImage_task=legendaryWeaponImage_task,
                                formImage_task=weaponImage_task,
                                formStatIcon_task=weaponStatIcon_task,
                                formIcon_task=weaponIcon_task,
                            )
            await browser.close()

        progress.remove_task(weaponImage_task)
        progress.remove_task(weaponStatIcon_task)
        progress.remove_task(weaponIcon_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/customizations/{self.name}_weapons_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Weapons, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(weapons_task)
        progress.remove_task(category_task)

    async def ST_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Categories")
        stances_task = progress.add_task("[bold cyan]Stances")
        stanceImage_task = progress.add_task("[bold cyan]Stance Image")
        stancePreview_task = progress.add_task("[bold cyan]Stance Preview")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.Stances:
                progress.update(
                    category_task, description=f"[bold cyan]Category: {category}"
                )
                for stance in self.Stances[category]:
                    progress.update(
                        stances_task,
                        description=f"\t[bold cyan]Stance: {stance['name']}",
                    )

                    await self.ST_process(
                        stance=stance,
                        request=request,
                        progress=progress,
                        stanceImage_task=stanceImage_task,
                        stancePreview_task=stancePreview_task,
                        category=category,
                    )
            await browser.close()

        progress.remove_task(stanceImage_task)
        progress.remove_task(stancePreview_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/customizations/{self.name}_stances_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Stances, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(stances_task)
        progress.remove_task(category_task)

    async def VP_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Categories")
        victoryPoses_task = progress.add_task("[bold cyan]Victory Poses")
        victoryPoseImage_task = progress.add_task("[bold cyan]Victory Pose Image")
        victoryPosePreview_task = progress.add_task("[bold cyan]Victory Pose Preview")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.VictoryPoses:
                progress.update(
                    category_task, description=f"[bold cyan]Category: {category}"
                )
                for victoryPose in self.VictoryPoses[category]:
                    progress.update(
                        victoryPoses_task,
                        description=f"\t[bold cyan]Victory Pose: {victoryPose['name']}",
                    )

                    await self.VP_process(
                        victoryPose=victoryPose,
                        request=request,
                        progress=progress,
                        victoryPoseImage_task=victoryPoseImage_task,
                        victoryPosePreview_task=victoryPosePreview_task,
                        category=category,
                    )
            await browser.close()

        progress.remove_task(victoryPoseImage_task)
        progress.remove_task(victoryPosePreview_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/customizations/{self.name}_victoryPoses_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Stances, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(victoryPoses_task)
        progress.remove_task(category_task)

    async def TT_main(self, progress: Progress):
        category_task = progress.add_task("[bold cyan]Categories")
        taunts_task = progress.add_task("[bold cyan]Taunts")
        tauntImage_task = progress.add_task("[bold cyan]Taunt Image")
        tauntPreview_task = progress.add_task("[bold cyan]Taunt Preview")

        async with async_playwright() as p:
            browser = await p.firefox.launch(headless=True)
            context = await browser.new_context()
            request: APIRequestContext = context.request

            for category in self.Taunts:
                progress.update(
                    category_task, description=f"[bold cyan]Category: {category}"
                )
                for taunt in self.Taunts[category]:
                    progress.update(
                        taunts_task,
                        description=f"\t[bold cyan]Victory Pose: {taunt['name']}",
                    )

                    await self.TT_process(
                        taunt=taunt,
                        request=request,
                        progress=progress,
                        tauntImage_task=tauntImage_task,
                        tauntPreview_task=tauntPreview_task,
                        category=category,
                    )
            await browser.close()

        progress.remove_task(tauntImage_task)
        progress.remove_task(tauntPreview_task)

        task = progress.add_task("[bold cyan]Saving the total paths json file...")
        file = (
            GLOBAL_VAR.ASSET_FOLDER
            / f"links/{self.name}/customizations/{self.name}_customizations_with_local_paths.json"
        )
        file.write_text(
            json.dumps(self.Stances, indent=4, ensure_ascii=False), encoding="utf-8"
        )
        progress.remove_task(task)

        progress.remove_task(taunts_task)
        progress.remove_task(category_task)
