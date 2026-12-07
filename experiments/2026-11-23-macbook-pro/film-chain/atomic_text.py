"""Remplace un fichier texte sans exposer de fichier partiellement écrit."""

import os
import stat
import tempfile
from pathlib import Path


def write_text(path, text, *, previous=None):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        mode = 0
    if stat.S_ISREG(mode):
        permissions = stat.S_IMODE(mode)
    else:
        # mkstemp réserve le fichier à son propriétaire ; un fichier neuf garde les droits habituels.
        mask = os.umask(0)
        os.umask(mask)
        permissions = 0o666 & ~mask

    handle, partial = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
            os.fchmod(stream.fileno(), permissions)
        if previous is not None and path.read_bytes() != previous:
            raise ValueError(f"{path.name} a changé pendant l’écriture")
        os.replace(partial, path)
    except BaseException:
        Path(partial).unlink(missing_ok=True)
        raise
