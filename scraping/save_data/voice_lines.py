import asyncio
import json
from itertools import zip_longest

import GLOBAL_VAR
from playwright.async_api import APIRequestContext, async_playwright
from rich.progress import Progress, TaskID
from save_data.sections import Section


class VoiceLine(Section):
    def __init__(
        self,
        VoiceLines: list[dict],
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.VoiceLines = VoiceLines
        self.sem: asyncio.Semaphore = asyncio.Semaphore(
            GLOBAL_VAR.MAX_CONCURENT_DOWNLOADS
        )
