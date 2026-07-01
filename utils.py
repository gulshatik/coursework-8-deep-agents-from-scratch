"""
Utility functions and classes for virtual file handling.
"""

from pathlib import Path
from typing import Dict


class VirtualFileSystem:
    """
    In‑memory virtual file system.

    Stores files in a dictionary mapping filenames to their content.
    Provides a method to export all files to the real filesystem.
    """

    def __init__(self) -> None:
        self.files: Dict[str, str] = {}

    def add_file(self, filename: str, content: str) -> None:
        """Add or overwrite a file in the virtual FS."""
        self.files[filename] = content

    def export_to_disk(self, base_path: Path) -> None:
        """
        Write all virtual files to the real filesystem.

        Parameters
        ----------
        base_path : Path
            Directory where the files will be written.
        """
        base_path.mkdir(parents=True, exist_ok=True)
        for filename, content in self.files.items():
            file_path = base_path / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")
