from ingestion.constants import UserAgent
from contextlib import contextmanager
import hashlib
import io
import logging
from pathlib import Path
from typing import Generator, Iterable, Optional
import urllib.request
import zipfile

from ingestion.protocols import IDataSource

logger = logging.getLogger("HttpArchiveSource")


class HttpArchiveSource(IDataSource):
    def __init__(
        self,
        archive_url: str,
        checksum_url: Optional[str] = None,
        cache_dir: Optional[Path] = None,
    ):
        self._archive_url = archive_url
        self._checksum_url = checksum_url
        self._cache_dir = cache_dir or Path("/tmp/market_data_cache")
        self._cache_dir.mkdir(parents=True, exist_ok=True)

    def _verify_sha256(self, file_path: Path, expected_hash: str) -> bool:
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        actual = hasher.hexdigest().lower()
        expected = expected_hash.strip().split()[0].lower()
        return actual == expected

    @contextmanager
    def open_stream(self) -> Generator[Iterable[str], None, None]:
        filename = Path(self._archive_url).name
        local_archive = self._cache_dir / filename

        headers = {"User-Agent": UserAgent.PSEUDO_AGENT}

        if not local_archive.exists():
            logger.info(f"Downloading: {self._archive_url}")
            req = urllib.request.Request(self._archive_url, headers=headers)
            with urllib.request.urlopen(req) as resp, open(local_archive, "wb") as out:
                out.write(resp.read())

        if self._checksum_url:
            chk_req = urllib.request.Request(self._checksum_url, headers=headers)
            with urllib.request.urlopen(chk_req) as resp:
                expected_checksum = resp.read().decode("utf-8")
            if not self._verify_sha256(local_archive, expected_checksum):
                raise ValueError(f"Checksum mismatch for {filename}!")

        with zipfile.ZipFile(local_archive, "r") as zf:
            csv_names = [n for n in zf.namelist() if n.endswith(".csv")]
            if not csv_names:
                raise ValueError(f"No CSV file found in archive {filename}")

            with zf.open(csv_names[0], "r") as raw_stream:
                text_stream = io.TextIOWrapper(raw_stream, encoding="utf-8")
                yield text_stream
