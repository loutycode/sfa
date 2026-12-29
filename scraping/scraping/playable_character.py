import re

# import GLOBAL_VAR
from bs4 import BeautifulSoup


class PlayableCharacter:
    def __init__(self, character_h2s: list[BeautifulSoup], **kwargs):
        super().__init__(**kwargs)
        self.H2S = character_h2s
        self.uniqueAbilities_h2 = next(
            filter(
                lambda h2: h2.get_text("", strip=True) == "Unique Abilities[]",
                self.H2S,
            ),
            None,
        )
        self.moveLists_h2 = next(
            filter(
                lambda h2: h2.get_text("", strip=True) == "Move List[]",
                self.H2S,
            ),
            None,
        )
        self.heroLevels_h2 = next(
            filter(lambda h2: h2.get_text("", strip=True) == "Hero Levels[]", self.H2S),
            None,
        )

    # PART 1: UNIQUE ABILITIES
    def unique_abilities(self):
        if self.uniqueAbilities_h2.find_next_sibling().name == "div":
            divs = self.uniqueAbilities_h2.find_next_sibling("div").find_all(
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
        elif self.uniqueAbilities_h2.find_next_sibling().name == "table":
            table = self.uniqueAbilities_h2.find_next_sibling("table")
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

    def move_lists(self):
        tables: list[BeautifulSoup] = []
        data: dict = {}

        for sibling in self.moveLists_h2.find_next_siblings():
            if sibling.name == "h2":
                break
            elif sibling.name == "table":
                tables.append(sibling)

        data["attack"] = {}
        data["attack"]["Original"] = {}
        for table in tables:
            if "Attacks" in table.find("caption").get_text("", strip=True):
                data["attack"]["Original"][
                    table.find("caption").get_text("", strip=True)
                ] = []
                trs = table.find_all("tr")

                for i, tr in enumerate(trs[1:]):
                    attack_name: str
                    tds = tr.find_all("td")
                    control: dict = {}

                    if len(tds) == 3:
                        general_description = "".join(
                            tds[2].get_text(" ", strip=True)
                        ).strip()
                        pattern = re.compile(
                            r"^\s*(?:\[[^\]]+\]\(\S*\)|[^.\n]+?(?:['’]s|\s s)|\S+)\s+([^.\n]+?\b(?:attacks?|kicks?|slashes?|slash|strikes?))\b",
                            re.IGNORECASE | re.MULTILINE,
                        )
                        match = re.search(pattern, general_description)
                        attack_name = match.group(1).strip() if match else "no name"

                        if len(tds[1].find_all("span")) > 1:
                            control = {
                                "icons": [a.get("href") for a in tds[1].find_all("a")],
                                "relation": tds[1].find("b").get_text("", strip=True)
                                if tds[1].find("b")
                                else "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$", tds[1].get_text(" ", strip=True)
                                    )
                                )
                                else 0,
                            }
                        elif len(tds[1].find_all("span")) == 1:
                            control = {
                                "icons": [a.get("href") for a in tds[1].find_all("a")],
                                "relation": "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$", tds[1].get_text(" ", strip=True)
                                    )
                                )
                                else 0,
                            }

                    else:
                        general_description = "".join(
                            tds[1].get_text(" ", strip=True)
                        ).strip()
                        pattern = re.compile(
                            r"^\s*(?:\[[^\]]+\]\(\S*\)|[^.\n]+?(?:['’]s|\s s)|\S+)\s+([^.\n]+?\b(?:attacks?|kicks?|slashes?|slash|strikes?))\b",
                            re.IGNORECASE | re.MULTILINE,
                        )
                        match = re.search(pattern, general_description)
                        attack_name = match.group(1).strip() if match else "no name"

                        temp_icon_td = trs[1:][i - 1].find_all("td")[1]
                        if len(temp_icon_td.find_all("span")) > 1:
                            control = {
                                "icons": [
                                    a.get("href") for a in temp_icon_td.find_all("a")
                                ],
                                "relation": temp_icon_td.find("b").text.strip()
                                if temp_icon_td.find("b")
                                else "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        temp_icon_td.get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }
                        elif len(temp_icon_td.find_all("span")) == 1:
                            control = {
                                "icons": [
                                    a.get("href") for a in temp_icon_td.find_all("a")
                                ],
                                "relation": "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        temp_icon_td.get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }

                    data["attack"]["Original"][
                        table.find("caption").get_text("", strip=True)
                    ].append(
                        {
                            "name": attack_name,
                            "previews": [a.get("href") for a in tds[0].find_all("a")],
                            "controls": control,
                            "description": {
                                "general": general_description,
                                "detailed": " ".join(
                                    li.get_text(" ", strip=True)
                                    for li in tds[-1].find_all("li")
                                ),
                            },
                        }
                    )

            caption = table.find("caption").get_text("", strip=True).lower()
            if (
                tables[-1].find_next_sibling().name == "div"
                and tables[-1].find_next_sibling().find("fandom-ad") == None
            ):
                # print(tables[-1].find_next_sibling().find("fandom-ad"))
                divs = tables[-1].find_next_sibling().find_all("div", recursive=False)
                categories = [
                    li.get_text("", strip=True) for li in divs[0].find_all("li")
                ]
                data["shadow"] = {}

                for category in categories:
                    data["shadow"][category] = {}
                    for div in divs[1:]:
                        table = div.find("table")
                        data["shadow"][category][
                            table.find("caption").get_text("", strip=True)
                        ] = []

                        for tr in table.find_all("tr")[1:]:
                            tds = tr.find_all("td")

                            if len(tds[2].find_all("span")) > 1:
                                controls = {
                                    "icons": [
                                        a.get("href") for a in tds[2].find_all("a")
                                    ],
                                    "relation": tds[2]
                                    .find("b")
                                    .get_text("", strip=True)
                                    if tds[2].find("b")
                                    else "",
                                    "count": int(match.group(1))
                                    if (
                                        match := re.search(
                                            r".+(\d+)$",
                                            tds[2].get_text(" ", strip=True),
                                        )
                                    )
                                    else 0,
                                }
                            elif len(tds[2].find_all("span")) == 1:
                                controls = {
                                    "icons": [
                                        a.get("href") for a in tds[2].find_all("a")
                                    ],
                                    "relation": "",
                                    "count": int(match.group(1))
                                    if (
                                        match := re.search(
                                            r".+(\d+)$",
                                            tds[2].get_text(" ", strip=True),
                                        )
                                    )
                                    else 0,
                                }

                            data["shadow"][category][
                                table.find("caption").get_text("", strip=True)
                            ].append(
                                {
                                    "previews": [
                                        a.get("href") for a in tds[0].find_all("a")
                                    ],
                                    "name": tds[1].get_text(" ", strip=True),
                                    "controls": controls,
                                    "icons": [
                                        a.get("href") for a in tds[3].find_all("a")
                                    ],
                                    "description": {
                                        "general": " ".join(
                                            tds[-1].find_all(
                                                string=True, recursive=False
                                            )
                                        ).strip(),
                                        "detailed": [
                                            li.get_text(" ", strip=True)
                                            for li in tds[-1].find_all("li")
                                        ],
                                    },
                                }
                            )
            elif (
                (
                    ("shadow" in caption or "astral" in caption)
                    and "abilities" in caption
                )
                or caption == "triumph"
                or "stunts" in caption
                or caption == "luminophany"
                or caption == "shining dash"
            ):
                data["shadow"] = {}
                data["shadow"]["Original"] = {}
                data["shadow"]["Original"][
                    table.find("caption").get_text("", strip=True)
                ] = []

                for i, tr in enumerate(table.find_all("tr")[1:]):
                    tds = tr.find_all("td")

                    # if len(tds) == 5:

                    if len(tds) == 5:
                        if len(tds[2].find_all("span")) > 1:
                            controls = {
                                "icons": [a.get("href") for a in tds[2].find_all("a")],
                                "relation": tds[2].find("b").get_text("", strip=True)
                                if tds[2].find("b")
                                else "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        tds[2].get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }
                        elif len(tds[2].find_all("span")) == 1:
                            controls = {
                                "icons": [a.get("href") for a in tds[2].find_all("a")],
                                "relation": "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        tds[2].get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }

                        data["shadow"]["Original"][
                            table.find("caption").get_text("", strip=True)
                        ].append(
                            {
                                "previews": [
                                    a.get("href") for a in tds[0].find_all("a")
                                ],
                                "name": tds[1].get_text(" ", strip=True),
                                "controls": controls,
                                "icons": [a.get("href") for a in tds[3].find_all("a")],
                                "description": {
                                    "general": " ".join(
                                        tds[4].find_all(string=True, recursive=False)
                                    ).strip(),
                                    "detailed": [
                                        li.get_text(" ", strip=True)
                                        for li in tds[4].find_all("li")
                                    ],
                                },
                            }
                        )
                    elif len(tds) == 4:
                        tds2 = table.find_all("tr")[1:][i - 1].find_all("td")[2]
                        if len(tds2.find_all("span")) > 1:
                            controls = {
                                "icons": [a.get("href") for a in tds2.find_all("a")],
                                "relation": tds2.find("b").get_text("", strip=True)
                                if tds2.find("b")
                                else "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        tds[2].get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }
                        elif len(tds2.find_all("span")) == 1:
                            controls = {
                                "icons": [a.get("href") for a in tds2.find_all("a")],
                                "relation": "",
                                "count": int(match.group(1))
                                if (
                                    match := re.search(
                                        r".+(\d+)$",
                                        tds[2].get_text(" ", strip=True),
                                    )
                                )
                                else 0,
                            }

                        data["shadow"]["Original"][
                            table.find("caption").get_text("", strip=True)
                        ].append(
                            {
                                "previews": [
                                    a.get("href") for a in tds[0].find_all("a")
                                ],
                                "name": tds[1].get_text(" ", strip=True),
                                "controls": controls,
                                "icons": [a.get("href") for a in tds[2].find_all("a")],
                                "description": {
                                    "general": " ".join(
                                        tds[3].find_all(string=True, recursive=False)
                                    ).strip(),
                                    "detailed": [
                                        li.get_text(" ", strip=True)
                                        for li in tds[3].find_all("li")
                                    ],
                                },
                            }
                        )

        return data


# if __name__ == "__main__":
#     import GLOBAL_VAR
