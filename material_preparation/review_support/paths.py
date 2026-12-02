"""Keep exporter receipts separate from workbooks, with read compatibility for old layouts."""
from pathlib import Path


def review_record(folder, filename, write=False):
    folder=Path(folder)
    path=folder/'records'/filename
    if write:
        path.parent.mkdir(parents=True,exist_ok=True)
    elif not path.exists() and (folder/filename).exists():
        return folder/filename
    return path
