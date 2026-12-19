"""Keep only the logic and core contracts from the pinned nested archive."""
import tarfile

with tarfile.open('checked.tar.gz', 'r|gz') as outer:
    for item in outer:
        if not item.isfile():
            continue
        with tarfile.open(fileobj=outer.extractfile(item), mode='r|') as inner:
            for entry in inner:
                if entry.isfile() and entry.name.startswith(
                        ('bazel/checked_logic/', 'library/core/core.contracts')):
                    inner.extract(entry, 'cache', filter='data')
