import asyncio

# from pprint import pprint
import characters
import GLOBAL_VAR

isUniqueAbilities = False
isAttacks = False
isShadow = False
isHeroLevels = False
isTalents = False
# isCustomization = True
isSkin = False
isWeapon = False
isStance = False
isVictoryPose = False
isTaunt = False
isEmote = False
isVoiceLine = True
with GLOBAL_VAR.PROGRESS as progress:
    HERO: characters.Character
    for faction, HEROES in {
        # "dynasty": [characters.JUNE, characters.WIDOW],
        # "heralds": [characters.ITU, characters.SHOGUN],
        # "legions": [characters.KOTL, characters.NONNA],
        # "legions": [characters.NONNA],
        "heralds": [characters.SHOGUN]
    }.items():
        # for faction, HEROES in characters.CHARACTERS.items():
        print(f"{'=== === ' * 5}{faction} {'=== === ' * 5}")
        for HERO in HEROES:
            print(f"{'*** ' * 5}{HERO.name.title()} {'*** ' * 5}")
            if isUniqueAbilities:
                print("===> Unique Abilities")
                if isinstance(HERO.UAbilities, dict):
                    asyncio.run(HERO.UA_main_2(progress=progress))
                elif isinstance(HERO.UAbilities, list):
                    asyncio.run(HERO.UA_main_1(progress=progress))
            if isAttacks:
                print("===> Attacks")
                asyncio.run(HERO.ATK_main(progress=progress))
                # move_lists: dict = HERO.move_lists()
                # pprint(move_lists["attack"])
                # print(len(move_lists["attack"]["Original"]))
            if isShadow:
                print("===> Shadow Abilities")
                if HERO.isShadow:
                    asyncio.run(HERO.SH_main(progress=progress))
                else:
                    progress.console.log(
                        f"[bold yellow]~ {HERO.name.upper()}[/] [yellow]does not have some special shadow move or alternatives."
                    )
            if isHeroLevels:
                print("===> Hero Levels")
                asyncio.run(HERO.HL_main(progress=progress))
                # pprint(HERO.hero_levels())
            if isTalents:
                print("===> Talents")
                asyncio.run(HERO.TA_main(progress=progress))
                # pprint(HERO.talents())
            if isSkin:
                print("===> Skins")
                asyncio.run(HERO.SK_main(progress=progress))
                # for d in HERO.customizations():
                #     for data in HERO.customizations()[d]:
                #         pprint(data)
            if isWeapon:
                print("===> Weapon")
                asyncio.run(HERO.WP_main(progress=progress))
                # pprint(HERO.customizations()["Weapons"])
            if isStance:
                print("===> Stances")
                asyncio.run(HERO.ST_main(progress=progress))
                # pprint(HERO.customizations()["Stances"])
            if isVictoryPose:
                print("===> Victory Pose")
                asyncio.run(HERO.VP_main(progress=progress))
                # pprint(HERO.customizations()["Victory Poses"])
            if isTaunt:
                print("===> Taunts")
                asyncio.run(HERO.TT_main(progress=progress))
                # pprint(HERO.customizations()["Taunts"])
            if isEmote:
                print("===> Emotes")
                if HERO.isEmote:
                    asyncio.run(HERO.EM_main(progress=progress))
                    # pprint(HERO.emotes())
                else:
                    progress.console.log(
                        f"[bold yellow]~ {HERO.name.upper()}[/] [yellow]does not have emotes."
                    )
            if isVoiceLine:
                print("===> Voice Lines")
                # pprint(HERO.voice_lines())
