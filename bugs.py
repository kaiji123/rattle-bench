from pathlib import Path
import subprocess

out = Path('out')
out.mkdir(exist_ok=True)
changes = {
    'boundary': ('>= 10', '> 10'),
    'name': ('seats >=', 'seat >='),
    'type': ('800', '"800"'),
}
log = []
for name, (before, after) in changes.items():
    for lang in ['c', 'rt']:
        source = Path('quote.' + lang).read_text()
        assert source.count(before) == 1
        path = out / f'{name}.{lang}'
        path.write_text(source.replace(before, after))
        binary = out / f'{name}-{lang}'
        result = subprocess.run(['./build', lang, path, binary],
                                text=True, capture_output=True)
        log.append(f'{name} {lang} exit {result.returncode}\n{result.stderr}')
        if name == 'boundary':
            result.check_returncode()
            value = subprocess.check_output([binary, '10', '1'], text=True).strip()
            log.append(f'10 seats: got {value}, expected 8000\n')
            assert value == '10000'
        else:
            assert result.returncode and 'error' in result.stderr, result.stderr
Path('diagnostics.txt').write_text('\n'.join(log))
