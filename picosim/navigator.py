



from fastapi import Path


class PicoSimNavigator:

    def __init__(self, path: Path=None):
        self._path = path

    def set_path(self, path: Path):
        self._path = path

    def get_path(self) -> Path:
        return self._path

