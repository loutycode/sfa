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
        self.talents_h2 = next(
            filter(
                lambda h2: h2.get_text("", strip=True) == "Talents[]",
                self.H2S,
            ),
            None,
        )
        self.customizations_h2 = next(
            filter(
                lambda h2: h2.get_text("", strip=True) == "Customization[]", self.H2S
            ),
            None,
        )
        self.emotes_h2 = next(
            filter(lambda h2: h2.get_text("", strip=True) == "Emotes[]", self.H2S), None
        )
        self.voiceLines_h2 = next(
            filter(lambda h2: h2.get_text("", strip=True) == "Voice Lines[]", self.H2S),
            None,
        )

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

    def hero_levels(self):
        table = self.heroLevels_h2.find_next_sibling("table")
        trs = table.find_all("tr")

        data = []

        for i in range(int(trs[1].find_all("td")[0].text.strip())):
            data.append(
                {
                    "level": i + 1,
                    "number of cards required": 0,
                    "cost to level up": 0,
                    "xp gained": 0,
                    "attributes increase": 0,
                }
            )

        for tr in trs[2:]:
            tds = tr.find_all("td")
            attributes_spans = tds[4].find_all("span")

            data.append(
                {
                    "level": int(tds[0].text.strip()),
                    "number of cards required": {
                        "card icon": tds[1].find("a").get("href"),
                        "number": int(
                            "".join(tds[1].find_all(string=True, recursive=False))
                            .strip()
                            .replace(",", "")
                        ),
                    },
                    "cost to level up": {
                        "coin icon": tds[2].find("a").get("href"),
                        "cost": int(
                            "".join(tds[2].find_all(string=True, recursive=False))
                            .strip()
                            .replace(",", "")
                        ),
                    },
                    "xp gained": {
                        "xp icon": tds[3].find("a").get("href"),
                        "xp": int(
                            "".join(tds[3].find_all(string=True, recursive=False))
                            .strip()
                            .replace(",", "")
                        ),
                    },
                    "attributes increase": {
                        "attack": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/3/34/Icon_attribute_attack.png"
                            if any(
                                "Icon_attribute_attack" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "attack",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .strip("+%")
                            )
                            if (
                                span := next(
                                    (
                                        s
                                        for s in attributes_spans
                                        if "Icon_attribute_attack" in s.a["href"]
                                    ),
                                    # "+0%",
                                    None,
                                )
                            )
                            else 0,
                        },
                        "defense": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/7/7c/Icon_attribute_defense.png"
                            if any(
                                "Icon_attribute_defense" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "defense",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .strip("+%")
                            )
                            if (
                                span := next(
                                    (
                                        s
                                        for s in attributes_spans
                                        if "Icon_attribute_defense" in s.a["href"]
                                    ),
                                    # "+0%",
                                    None,
                                )
                            )
                            else 0,
                        },
                        "shadow": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/1/1e/Icon_attribute_shadow.png"
                            if any(
                                "Icon_attribute_shadow" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "shadow",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_attribute_shadow"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "jingu": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/e/e6/Icon_attribute_monkey.png"
                            if any(
                                "Icon_attribute_monkey" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "jingu",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_attribute_monkey"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "astral": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/8/8f/Chaos.png"
                            if any(
                                "Chaos" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "astral",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Chaos" in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "light": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/e/e3/Icon_attribute_light.png"
                            if any(
                                "Icon_attribute_light" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "light",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_attribute_light"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "rage": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/3/34/Icon_blazing_rage.png"
                            if any(
                                "Icon_blazing_rage" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "rage",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_blazing_rage"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "thunder": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/6/6e/Icon_attribute_thunder.png"
                            if any(
                                "Icon_attribute_thunder" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "thunder",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_attribute_thunder"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                        "thiumph": {
                            "icon": "https://static.wikia.nocookie.net/shadowfight/images/3/38/Icon_attribute_triumph.png"
                            if any(
                                "Icon_attribute_triumph" in span.find("a").get("href")
                                for span in attributes_spans
                            )
                            else "triumph",
                            "percentage": int(
                                span.find_next_sibling("b")
                                .get_text("", strip=True)
                                .replace("+", "")
                                .replace("%", "")
                            )
                            if (
                                span := next(
                                    filter(
                                        lambda att_span: (
                                            "Icon_attribute_triumph"
                                            in att_span.find("a").get("href")
                                        ),
                                        attributes_spans,
                                    ),
                                    None,
                                )
                            )
                            else 0,
                        },
                    },
                }
            )

        return data

    def talents(self):
        table = None
        for sibling in self.talents_h2.find_next_siblings():
            if sibling.name == "table":
                table = sibling
                break
            elif sibling.name == "div":
                table = sibling.find("div").find("table")
                break

        trs = table.find_all("tr")
        data = []

        for tr in trs[1:]:
            tds = tr.find_all("td")
            names = [td.find("b").text.strip() for td in tds[:2]]

            data.append(
                {
                    "option 1": {
                        "name": names[0],
                        "icon": tds[0].find("a").get("href"),
                        "description": "\n".join(
                            p.get_text(" ", strip=True)
                            for p in tds[0].find_all("p")[2:]
                        ),
                    },
                    "option 2": {
                        "name": names[1],
                        "icon": tds[1].find("a").get("href"),
                        "description": "\n".join(
                            p.get_text(" ", strip=True)
                            for p in tds[1].find_all("p")[2:]
                        ),
                    },
                    "number of shard required": {
                        "icon": tds[2].find("a").get("href"),
                        "number": int(tds[2].text.strip()),
                    },
                }
            )

        return data

    def customizations(self):
        sections: list[BeautifulSoup] = []
        data = {}
        for sibling in self.customizations_h2.find_next_siblings():
            if sibling.name == "h2":
                break
            elif sibling.name == "h3":
                sections.append(sibling)
                data[sibling.get_text("", strip=True).replace("[]", "")] = {}

        # SKINS: section[0]
        skin_h3 = sections[0]

        next_sibling = skin_h3.find_next_sibling()
        if next_sibling.name == "table":
            skin_table = next_sibling
        elif next_sibling.name == "div":
            skin_table = next_sibling.find("div").find("table")

        skin_trs = skin_table.find_all("tr")

        headers = [th.get_text(" ", strip=True) for th in skin_trs[0].find_all("th")]
        headers_count = {}
        for th in skin_trs[0].find_all("th"):
            headers_count[th.get_text(separator=" ", strip=True)] = (
                int(th.get("colspan").strip()) if th.get("colspan") else 1
            )

        beguin, end = 0, 0
        tds = skin_trs[-1].find_all("td")
        for header in headers:
            beguin = end
            end = end + headers_count[header]
            data[skin_h3.text.strip().replace("[]", "")][header] = []
            for td in tds[beguin:end]:
                icon = td.find("a").get("href")
                name = td.get_text(separator=" ", strip=True)
                data[skin_h3.text.strip().replace("[]", "")][header].append(
                    {name: icon}
                )

        # WEAPONS: section[1]
        weapon_h3 = sections[1]

        divs = weapon_h3.find_next_sibling("div").find_all("div", recursive=False)
        categories = [li.text.strip() for li in divs[0].find_all("li")]
        legendary_weapon_name = ""

        for i, div in enumerate(divs[1:]):
            table = div.find("table")
            weapon_trs = table.find_all("tr")

            data[weapon_h3.text.strip().replace("[]", "")][categories[i]] = []

            if categories[i] == "Legendary":
                for tr in weapon_trs[2:]:
                    tds = tr.find_all("td")

                    icons = []
                    lis = (
                        tds[1].find_all("li")
                        if tds[0].has_attr("rowspan")
                        else tds[0].find_all("li")
                    )

                    for k in range(len([li for li in lis if li.find("a")])):
                        icons.append(
                            {
                                "icon": lis[k].find("a").get("href"),
                                "percentage": int(
                                    lis[k]
                                    .text.strip()
                                    .replace("+", "")
                                    .replace("%", "")
                                ),
                            }
                        )

                    if tds[0].has_attr("rowspan"):
                        legendary_weapon_name = tds[0].get_text("", strip=True)
                        legendary_weapon_image = tds[3].find("a").get("href")
                        weapon_ability_icon = tds[1].find("div").find("a").get("href")
                        weapon_form = lis[-1].text.replace("Weapon Form:", "").strip()
                        legendary_attack = (
                            next(tds[1].find("div").find_all("div")[1].stripped_strings)
                            .replace("Legendary attack:", "")
                            .strip(" .")
                        )
                        description = " ".join(
                            list(
                                tds[1].find("div").find_all("div")[1].stripped_strings
                            )[1:]
                        )
                        image = tds[2].find("a").get("href")
                    else:
                        weapon_ability_icon = (
                            tds[0].find_all("div")[0].find("a").get("href")
                        )
                        weapon_form = lis[-1].text.replace("Weapon Form:", "").strip()
                        legendary_attack = (
                            next(tds[0].find("div").find_all("div")[1].stripped_strings)
                            .replace("Legendary attack:", "")
                            .strip(" .")
                        )
                        description = " ".join(
                            list(
                                tds[0].find("div").find_all("div")[1].stripped_strings
                            )[1:]
                        )
                        image = tds[1].find("a").get("href")

                    stats = {
                        "icons": icons,
                        "description": description,
                    }

                    if (
                        len(data[weapon_h3.text.strip().replace("[]", "")]["Legendary"])
                        == 0
                    ):
                        data[weapon_h3.text.strip().replace("[]", "")][
                            "Legendary"
                        ].append(
                            {
                                "category": "Legendary",
                                "name": legendary_weapon_name,
                                "image": legendary_weapon_image,
                                "forms": {
                                    weapon_form: {
                                        "stats": stats,
                                        "icon": weapon_ability_icon,
                                        "preview": image,
                                        "attack": legendary_attack,
                                    }
                                },
                            }
                        )

                    for weapon in data[weapon_h3.text.strip().replace("[]", "")][
                        "Legendary"
                    ]:
                        if weapon["name"] == legendary_weapon_name:
                            weapon["forms"][weapon_form] = {
                                "stats": stats,
                                "icon": weapon_ability_icon,
                                "preview": image,
                                "attack": legendary_attack,
                            }
                        else:
                            data[weapon_h3.text.strip().replace("[]", "")][
                                "Legendary"
                            ].append(
                                {
                                    "category": "Legendary",
                                    "name": legendary_weapon_name,
                                    "image": legendary_weapon_image,
                                    "forms": {
                                        weapon_form: {
                                            "stats": stats,
                                            "icon": weapon_ability_icon,
                                            "preview": image,
                                            "attack": legendary_attack,
                                        }
                                    },
                                }
                            )

            else:
                for tr in weapon_trs[1:]:
                    tds = tr.find_all("td")

                    if tds[1].find("div"):
                        lis = tds[1].find_all("li")
                        icons = []

                        for j in range(len([li for li in lis if li.find("a")])):
                            icons.append(
                                {
                                    "icon": lis[j].find("a").get("href"),
                                    "percentage": int(
                                        lis[j]
                                        .text.strip()
                                        .replace("+", "")
                                        .replace("%", "")
                                    ),
                                }
                            )

                        weapon_ability_icon = tds[1].find("div").find("a").get("href")
                        stats = {
                            "icons": icons,
                            "description": tds[1].find("div").get_text(" ", strip=True),
                        }
                    else:
                        lis = tds[1].find_all("li")
                        icons = []
                        for j in range(len([li for li in lis if li.find("a")])):
                            icons.append(
                                {
                                    "icon": lis[j].find("a").get("href"),
                                    "percentage": int(
                                        lis[j]
                                        .text.strip()
                                        .replace("+", "")
                                        .replace("%", "")
                                    ),
                                }
                            )

                        weapon_ability_icon = "no ability"
                        stats = {
                            "icons": icons,
                            "descriptions": lis[-1].get_text(" ", strip=True),
                        }

                    image = tds[2].find("a").get("href")

                    data[weapon_h3.text.strip().replace("[]", "")][
                        categories[i]
                    ].append(
                        {
                            "name": tds[0].get_text(" ", strip=True),
                            "stats": stats,
                            "icon": weapon_ability_icon,
                            "preview": image,
                            "category": categories[i],
                        }
                    )

        # STANCES: section[2]
        stance_h3 = sections[2]
        stance_divs = stance_h3.find_next_sibling("div").find_all(
            "div", recursive=False
        )
        stance_categories = [
            li.get_text("", strip=True) for li in stance_divs[0].find_all("li")
        ]

        for i, div in enumerate(stance_divs[1:]):
            table = div.find("table")
            trs = table.find_all("tr")

            data[stance_h3.text.strip().replace("[]", "")][stance_categories[i]] = []
            for tr in trs[1:]:
                for td in tr.find_all("td"):
                    if not td.find("a"):
                        continue

                    # a_s = td.find_all("a")
                    spans = td.find_all("span", recursive=False)

                    stance = {
                        "image": spans[0].find("a").get("href"),
                        "name": spans[1].get_text(" ", strip=True),
                        "previews": [
                            {
                                "original": td.find("div")
                                .find_all("span")[0]
                                .find("a")
                                .get("href")
                            }
                        ],
                    }

                    if td.find("div").find_all("div")[1].get_text("", strip=True) != "":
                        stance["previews"].append(
                            {
                                td.find("div")
                                .find_all("div")[1]
                                .get_text("", strip=True): td.find("div")
                                .find_all("div")[0]
                                .find("span")
                                .find("a")
                                .get("href")
                            }
                        )

                    data[stance_h3.text.strip().replace("[]", "")][
                        stance_categories[i]
                    ].append(stance)

        # VICTORY POSES: section[3]
        victoryPose_h3 = sections[3]

        victoryPose_divs = victoryPose_h3.find_next_sibling("div").find_all(
            "div", recursive=False
        )
        victoryPose_categories = [
            li.get_text("", strip=True) for li in victoryPose_divs[0].find_all("li")
        ]

        for i, div in enumerate(victoryPose_divs[1:]):
            table = div.find("table")
            trs = table.find_all("tr")

            data[victoryPose_h3.text.strip().replace("[]", "")][
                victoryPose_categories[i]
            ] = []
            for tr in trs[1:]:
                for td in tr.find_all("td"):
                    if not td.find("a"):
                        continue

                    # a_s = td.find_all("a")
                    spans = td.find_all("span", recursive=False)

                    victoryPose = {
                        "image": spans[0].find("a").get("href"),
                        "name": spans[1].get_text(" ", strip=True),
                        "previews": [
                            {
                                "original": td.find("div")
                                .find_all("span")[0]
                                .find("a")
                                .get("href")
                            }
                        ],
                    }

                    if td.find("div").find_all("div")[1].get_text("", strip=True) != "":
                        victoryPose["previews"].append(
                            {
                                td.find("div")
                                .find_all("div")[1]
                                .get_text("", strip=True): td.find("div")
                                .find_all("div")[0]
                                .find("span")
                                .find("a")
                                .get("href")
                            }
                        )

                    data[victoryPose_h3.text.strip().replace("[]", "")][
                        victoryPose_categories[i]
                    ].append(victoryPose)
        # TAUNTS: section[4]
        taunt_h3 = sections[4]

        taunt_divs = taunt_h3.find_next_sibling("div").find_all("div", recursive=False)
        taunt_categories = [
            li.get_text("", strip=True) for li in taunt_divs[0].find_all("li")
        ]

        for i, div in enumerate(taunt_divs[1:]):
            table = div.find("table")
            trs = table.find_all("tr")

            data[taunt_h3.text.strip().replace("[]", "")][taunt_categories[i]] = []
            for tr in trs[1:]:
                for td in tr.find_all("td"):
                    if not td.find("a"):
                        continue

                    spans = td.find_all("span", recursive=False)

                    taunt = {
                        "image": spans[0].find("a").get("href"),
                        "name": spans[1].get_text(" ", strip=True),
                        "previews": [
                            {
                                "original": td.find("div")
                                .find_all("span")[0]
                                .find("a")
                                .get("href")
                            }
                        ],
                    }

                    if td.find("div").find_all("div")[1].get_text("", strip=True) != "":
                        taunt["previews"].append(
                            {
                                td.find("div")
                                .find_all("div")[1]
                                .get_text("", strip=True): td.find("div")
                                .find_all("div")[0]
                                .find("span")
                                .find("a")
                                .get("href")
                            }
                        )

                    data[taunt_h3.text.strip().replace("[]", "")][
                        taunt_categories[i]
                    ].append(taunt)

        return data
        return [th.get_text("", strip=True) for th in skin_trs[0].find_all("th")]

    def emotes(self):
        table = (
            self.emotes_h2.find_next_sibling("table")
            if self.emotes_h2.find_next_sibling("table")
            else self.emotes_h2.find_next_sibling("div").find("table")
        )
        trs = table.find_all("tr")

        data = []
        for tr in trs[1:]:
            for i, td in enumerate(tr.find_all("td")):
                if not td.find("a"):
                    continue

                data.append(
                    {
                        "image": td.find("span", recursive=False).find("a").get("href"),
                        "name": f"emote {i + 1}",
                        "preview": td.find("div").find("span").find("a").get("href"),
                    }
                )

        return data

    def voice_lines(self):
        divs = self.voiceLines_h2.find_next_sibling("div").find_all(
            "div", recursive=False
        )
        situations = [li.get_text(" ", strip=True) for li in divs[0].find_all("li")]
        data: dict[list] = {}

        for i, div in enumerate(divs[1:]):
            data[situations[i]] = {}

            if div.find("div", recursive=False):
                div__inner_div = div.find("div", recursive=False)

                div__inner_div__inner_divs = div__inner_div.find_all(
                    "div", recursive=False
                )
                situation_situations = [
                    li.get_text("", strip=True)
                    for li in div__inner_div__inner_divs[0].find_all("li")
                ]
                for j, div__inner_div__inner_div in enumerate(
                    div__inner_div__inner_divs[1:]
                ):
                    if div__inner_div__inner_div.find("div", recursive=False):
                        data[situations[i]][situation_situations[j]] = {}
                        div__inner_div__inner_div__inner_div = (
                            div__inner_div__inner_div.find("div", recursive=False)
                        )

                        div__inner_div__inner_div__inner_div_inner_divs = (
                            div__inner_div__inner_div__inner_div.find_all(
                                "div", recursive=False
                            )
                        )
                        situation_situation_situations = [
                            li.get_text("", strip=True)
                            for li in div__inner_div__inner_div__inner_div_inner_divs[
                                0
                            ].find_all("li")
                        ]
                        for (
                            k,
                            div__inner_div__inner_div__inner_div_inner_div,
                        ) in enumerate(
                            div__inner_div__inner_div__inner_div_inner_divs[1:]
                        ):
                            data[situations[i]][situation_situations[j]][
                                situation_situation_situations[k]
                            ] = []
                            ul = div__inner_div__inner_div__inner_div_inner_div.find(
                                "ul"
                            )
                            for audio_i, audio_li in enumerate(ul.find_all("li")):
                                spans = []
                                for span in audio_li.find_all("span", recursive=False):
                                    if span.get_text(strip=True) == "▶":
                                        spans.append(span)
                                if len(spans) > 1:
                                    voiceLine = {
                                        "number of tone": len(spans),
                                        "name": f"voice line {audio_i + 1}",
                                        "text": re.search(
                                            r"(.+) \(Tone 1\).+",
                                            " ".join(
                                                audio_li.get_text(
                                                    "/", strip=True
                                                ).split("/")[1:]
                                            ),
                                        )
                                        .group(1)
                                        .strip(),
                                        "audio": {
                                            f"tone {tone_no + 1}": span.find("a").get(
                                                "href"
                                            )
                                            for (tone_no, span) in enumerate(spans)
                                        },
                                    }
                                    voiceLine["isVariance"] = bool(audio_li.find("ul"))
                                elif len(spans) == 1:
                                    voiceLine = {
                                        "number of tone": 1,
                                        "name": f"voice line {audio_i + 1}",
                                        "text": " ".join(
                                            audio_li.get_text("/", strip=True).split(
                                                "/"
                                            )[1:]
                                        )
                                        .strip()
                                        .split("▶")[0],
                                        "audio": audio_li.find("span")
                                        .find("a")
                                        .get("href"),
                                    }

                                    if audio_li.find("ul"):
                                        voiceLine["isVariance"] = True
                                        voiceLine["variances"] = {}
                                        for variance_i, variance_li in enumerate(
                                            audio_li.find("ul").find_all("li")
                                        ):
                                            voiceLine["variances"][
                                                f"variance {variance_i + 1}"
                                            ] = {
                                                "name": f"voice line variance {variance_i + 1}",
                                                "text": " ".join(
                                                    variance_li.get_text(
                                                        "/", strip=True
                                                    ).split("/")[1:]
                                                ),
                                                "audio": variance_li.find("span")
                                                .find("a")
                                                .get("href"),
                                            }
                                    else:
                                        voiceLine["isVariance"] = False

                                if div__inner_div__inner_div__inner_div_inner_div.find(
                                    "p", recursive=False
                                ):
                                    voiceLine["note"] = (
                                        div__inner_div__inner_div__inner_div_inner_div.find(
                                            "p"
                                        )
                                        .get_text("", strip=True)
                                        .replace("[Note", "")
                                        .replace("]", "")
                                        .strip()
                                    )
                                data[situations[i]][situation_situations[j]][
                                    situation_situation_situations[k]
                                ].append(voiceLine)
                    elif div__inner_div__inner_div.find("ul", recursive=False):
                        data[situations[i]][situation_situations[j]] = []
                        ul = div__inner_div__inner_div.find("ul", recursive=False)
                        for audio_i, audio_li in enumerate(ul.find_all("li")):
                            spans = []
                            for span in audio_li.find_all("span", recursive=False):
                                if span.get_text(strip=True) == "▶":
                                    spans.append(span)
                            if len(spans) > 1:
                                voiceLine = {
                                    "number of tone": len(spans),
                                    "name": f"voice line {audio_i + 1}",
                                    "text": re.search(
                                        r"(.+) \(Tone 1\).+",
                                        " ".join(
                                            audio_li.get_text("/", strip=True).split(
                                                "/"
                                            )[1:]
                                        ),
                                    )
                                    .group(1)
                                    .strip(),
                                    "audio": {
                                        f"tone {tone_no + 1}": span.find("a").get(
                                            "href"
                                        )
                                        for (tone_no, span) in enumerate(spans)
                                    },
                                }
                                voiceLine["isVariance"] = bool(audio_li.find("ul"))
                            elif len(spans) == 1:
                                voiceLine = {
                                    "number of tone": 1,
                                    "name": f"voice line {audio_i + 1}",
                                    "text": " ".join(
                                        audio_li.get_text("/", strip=True).split("/")[
                                            1:
                                        ]
                                    ),
                                    "audio": audio_li.find("span")
                                    .find("a")
                                    .get("href"),
                                }

                                if audio_li.find("ul"):
                                    voiceLine["isVariance"] = True
                                    voiceLine["variances"] = {}
                                    for variance_i, variance_li in enumerate(
                                        audio_li.find("ul").find_all("li")
                                    ):
                                        voiceLine["variances"][
                                            f"variance {variance_i + 1}"
                                        ] = {
                                            "name": f"voice line variance {variance_i + 1}",
                                            "text": " ".join(
                                                variance_li.get_text(
                                                    "/", strip=True
                                                ).split("/")[1:]
                                            ),
                                            "audio": variance_li.find("span")
                                            .find("a")
                                            .get("href"),
                                        }
                                else:
                                    voiceLine["isVariance"] = False

                            if div__inner_div__inner_div.find("p", recursive=False):
                                voiceLine["note"] = (
                                    div__inner_div__inner_div.find("p")
                                    .get_text("", strip=True)
                                    .replace("[Note", "")
                                    .replace("]", "")
                                    .strip()
                                )
                            data[situations[i]][situation_situations[j]].append(
                                voiceLine
                            )
            elif div.find("ul", recursive=False):
                data[situations[i]] = []
                ul = div.find("ul", recursive=False)

                for audio_i, audio_li in enumerate(ul.find_all("li")):
                    spans = []
                    for span in audio_li.find_all("span", recursive=False):
                        if span.get_text(strip=True) == "▶":
                            spans.append(span)

                    if len(spans) > 1:
                        voiceLine = {
                            "number of tone": len(spans),
                            "name": f"voice line {audio_i + 1}",
                            "text": re.search(
                                r"(.+) ?\(Tone 1\).+",
                                " ".join(
                                    audio_li.get_text("/", strip=True).split("/")[1:]
                                ),
                            )
                            .group(1)
                            .strip(),
                            "audio": {
                                f"tone {tone_no + 1}": span.find("a").get("href")
                                for (tone_no, span) in enumerate(spans)
                            },
                        }
                        voiceLine["isVariance"] = bool(audio_li.find("ul"))
                    elif len(spans) == 1:
                        voiceLine = {
                            "number of tone": 1,
                            "name": f"voice line {audio_i + 1}",
                            "text": " ".join(
                                audio_li.get_text("/", strip=True).split("/")[1:]
                            ),
                            "audio": audio_li.find("span").find("a").get("href"),
                        }

                        if audio_li.find("ul"):
                            voiceLine["isVariance"] = True
                            voiceLine["variances"] = {}

                            for variance_i, variance_li in enumerate(
                                audio_li.find("ul").find_all("li")
                            ):
                                voiceLine["variances"][f"variance {variance_i + 1}"] = {
                                    "name": f"voice line variance {variance_i + 1}",
                                    "text": variance_li.get_text("/", strip=True)
                                    .split("/")[1]
                                    .strip(),
                                    "audio": variance_li.find("span")
                                    .find("a")
                                    .get("href"),
                                }
                        else:
                            voiceLine["isVariance"] = False

                    if div.find("p", recursive=False):
                        voiceLine["note"] = (
                            div.find("p")
                            .get_text("", strip=True)
                            .replace("[Note", "")
                            .replace("]", "")
                            .strip()
                        )
                    data[situations[i]].append(voiceLine)

        return data
