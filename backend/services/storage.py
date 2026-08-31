from abc import ABC, abstractmethod
from pathlib import Path


class StorageService(ABC):

    @abstractmethod
    def upload(self, file_path: Path) -> str:
        pass