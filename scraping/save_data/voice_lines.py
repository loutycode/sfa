import asyncio

import GLOBAL_VAR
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
