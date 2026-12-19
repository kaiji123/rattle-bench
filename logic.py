import hashlib
import json, os
from pathlib import Path
root = Path(os.environ['RATTLE_ROOT'])
import re
paths = {}
table = Path('out/table')
mods = {}
for row in (root/'logic/linux/table/model.lock').read_text().splitlines():
    file = row.split()[1]
    dest = table/file.split('/',3)[3]
    dest.parent.mkdir(parents=True,exist_ok=True)
    content = (root.parent/'x86-model'/file).read_text()
    if content.startswith("-- Copyright "):
        content = re.split(r"^-- (?:Modified by |SPDX-License-Identifier: ).*\n",content,1,flags=re.M)[1]
    assert hashlib.sha256(content.encode()).hexdigest() == row.split()[0], file
    dest.write_text(re.sub(r'(?<!\w)X86(?:User)?\.(?=[A-Z])','RattleCallTable.',content))
    folder = table
    for part in dest.relative_to(table).with_suffix('').parts:
        mods.setdefault(folder,{})[part] = True
        folder /= part
for folder, names in mods.items():
    if not folder.with_suffix('.antt').exists():
        (folder/'Lib.antt').write_text(''.join(f'pub mod {n}\n' for n in names))
for base in (root/"logic", root.parent/"antt/lib", root.parent/"antt/port"):
    for project in base.rglob("antt-project.json"):
        name = json.loads(project.read_text()).get("name")
        if name:
            paths[name] = project.parent / "src"
paths["RattleCallTable"] = table
raw = Path('out/cache/bazel/checked_logic/libraries').read_bytes().split(b'\0')[0]
Path('out/hashes').write_bytes(raw)
for line in raw.decode().splitlines():
    name = line.split()[0]
    print('--logic',f'{name}={paths.get(name)}')
