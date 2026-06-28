"""File artifact storage for raw SEC filings and processed outputs."""

import hashlib
from pathlib import Path


class ArtifactStore:
    """Stores raw filing artifacts on the local filesystem under the data root."""

    def __init__(self, data_root: Path) -> None:
        """Create a store anchored at the given data root directory."""

        self.data_root = data_root

    def save_sec_filing_document(
        self,
        cik: str,
        accession_number: str,
        document_name: str,
        content: bytes,
    ) -> tuple[Path, str]:
        """Save a raw SEC filing document and return (relative_path, sha256).

        Paths follow: raw/sec/{cik_int}/{accession_nodash}/{document_name}
        Files are written immutably — an existing file with the same sha256 is not overwritten.
        """

        cik_int = str(int(cik))
        accession_path = accession_number.replace("-", "")
        dir_path = self.data_root / "raw" / "sec" / cik_int / accession_path
        dir_path.mkdir(parents=True, exist_ok=True)
        file_path = dir_path / document_name
        sha256 = hashlib.sha256(content).hexdigest()
        if not file_path.exists():
            file_path.write_bytes(content)
        relative = file_path.relative_to(self.data_root)
        return relative, sha256
