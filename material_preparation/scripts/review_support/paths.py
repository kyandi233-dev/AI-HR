"""Keep exporter receipts separate from workbooks, with read compatibility for old layouts."""
from pathlib import Path
from shared import common as c


def review_record(folder, filename, write=False):
    folder=Path(folder)
    review=c.ROOT/'material_preparation/review'
    if folder.resolve().is_relative_to(review.resolve()):
        records=c.ROOT/'material_preparation/results/review_exports'
        if filename=='morality_review_manifest.json':
            path=records/'morality'/('round2' if 'round2' in folder.parts else 'round1')/filename
        else:
            path=records/'occupation'/filename
    else:
        path=folder/'records'/filename
    if write:
        path.parent.mkdir(parents=True,exist_ok=True)
    elif not path.exists():
        for legacy in [folder/'records'/filename,folder/filename]:
            if legacy.exists():return legacy
    return path


def personal_review_folder(master, group):
    parent=Path(master).parent
    if parent.name=='occupation':
        return parent/'round1' if group=='occupation' else parent.parent/'morality/round1'
    return parent/group
