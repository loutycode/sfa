import asyncio

import characters
import GLOBAL_VAR

isUniqueAbilities = False
isAttacks = False
isShadow = False
isHeroLevels = False
isTalents = False
# isCustomization = True
isSkin = False
isWeapon = True
with GLOBAL_VAR.PROGRESS as progress:
    HERO: characters.Character
    for faction, HEROES in {
        # "dynasty": [characters.JUNE],
        # "legions": [characters.MARCUS],
        "dynasty": [characters.BUTCHER],
        "heralds": [characters.LING],
        # "legion": [characters.MARCUS],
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
                asyncio.run(HERO.SH_main(progress=progress))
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
