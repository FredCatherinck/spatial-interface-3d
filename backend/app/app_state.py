from typing import Literal

Mode = Literal["3d", "web", "system"]


class ServerState:
    def __init__(self) -> None:
        self.mode: Mode = "3d"


state = ServerState()
