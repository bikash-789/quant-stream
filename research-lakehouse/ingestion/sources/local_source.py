from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Iterable
from ingestion.protocols import IDataSource


class LocalFileSource(IDataSource):
    def __init__(self, file_path: Path):
        self._file_path = Path(file_path)
        if not self._file_path.exists():
            raise FileNotFoundError(f"Source file not found: {self._file_path}")

    @contextmanager
    def open_stream(self) -> Generator[Iterable[str], None, None]:
        with open(self._file_path, "r", encoding="utf-8") as f:
            yield f
