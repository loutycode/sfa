from pprint import pprint

# import GLOBAL_VAR
from bs4 import BeautifulSoup


class PlayableCharacter:
    def __init__(self, character_h2s: list[BeautifulSoup], **kwargs):
        super().__init__(**kwargs)
        self.H2S = character_h2s
        self.uniqueAbility_h2 = next(
            filter(
                lambda h2: h2.get_text("", strip=True) == "Unique Abilities[]",
                self.H2S,
            ),
            None,
        )

    # PART 1: UNIQUE ABILITIES
    def unique_abilities(self):
        if self.uniqueAbility_h2.find_next_sibling().name == "div":
            divs = self.uniqueAbility_h2.find_next_sibling("div").find_all(
                "div", recursive=False
            )
            categories = [li.get_text("", strip=True) for li in divs[0].find_all("li")]

            data = {}
            for i, div in enumerate(divs[1:]):
                table = div.find("table")
                trs = table.find_all("tr")
                data[categories[i]] = []
                for tr in trs[1:]:
                    tds = tr.find_all("td")

                    data[categories[i]].append(
                        {
                            "previews": [a.get("href") for a in tds[0].find_all("a")],
                            "name": tds[1].get_text(" ", strip=True),
                            "icons": [a.get("href") for a in tds[2].find_all("a")],
                            "description": {
                                "general": tds[3].find("i").get_text(" ", strip=True),
                                "detailed": "\n".join(
                                    li.get_text(" ", strip=True)
                                    for li in tds[3].find_all("li")
                                ),
                            },
                        }
                    )
        elif self.uniqueAbility_h2.find_next_sibling().name == "table":
            table = self.uniqueAbility_h2.find_next_sibling("table")
            trs = table.find_all("tr")

            data = []
            for tr in trs[1:]:
                tds = tr.find_all("td")

                data.append(
                    {
                        "previews": [a.get("href") for a in tds[0].find_all("a")],
                        "name": tds[1].get_text(" ", strip=True),
                        "icons": [a.get("href") for a in tds[2].find_all("a")],
                        "description": {
                            "general": tds[3].find("i").get_text(" ", strip=True),
                            "detailed": "\n".join(
                                li.get_text(" ", strip=True)
                                for li in tds[3].find_all("li")
                            ),
                        },
                    }
                )
        return data


if __name__ == "__main__":
    import GLOBAL_VAR

    with GLOBAL_VAR.PROGRESS as progress:
        Ironclad = PlayableCharacter(GLOBAL_VAR.IRONCLAD.details(progress=progress))
        Kate = PlayableCharacter(GLOBAL_VAR.KATE.details(progress=progress))
        ironclad_data = Ironclad.unique_abilities()
        kate_data = Kate.unique_abilities()
        pprint(kate_data)
