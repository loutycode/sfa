import asyncio

import characters
import GLOBAL_VAR

with GLOBAL_VAR.PROGRESS as progress:
    HERO: characters.Character
    for faction, HEROES in characters.CHARACTERS.items():
        print(f"{'=== === ' * 5} {faction} {'=== === ' * 5}")
        for HERO in HEROES:
            print(f"{'***' * 5} {HERO.name.title()} {'***' * 5}")
            if isinstance(HERO.UAbilities, dict):
                asyncio.run(HERO.main_2(progress=progress))
            elif isinstance(HERO.UAbilities, list):
                asyncio.run(HERO.main_1(progress=progress))
