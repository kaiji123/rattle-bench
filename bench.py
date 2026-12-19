import json
import platform
import subprocess
import threading
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from urllib.request import urlopen
from urllib.error import HTTPError
from server import HTTPServer, Handler, worker

Path('out').mkdir(exist_ok=True)
langs = ['c', 'rt']
samples = {}


def measure(name, rounds, action):
    data = samples[name] = {k: [] for k in langs}
    for i in range(rounds + 1):
        for k in langs[::1 if i % 2 else -1]:
            start = perf_counter_ns()
            action(k)
            if i:
                data[k].append((perf_counter_ns() - start) / 1e6)
    print(name, {k: median(v) for k, v in data.items()}, flush=True)


def build(k):
    Path('out', k).unlink(missing_ok=True)
    subprocess.run(['./build', k, 'quote.' + k, 'out/' + k], check=True)


def expected(n):
    return n * (1000 if n < 10 else 800)


measure('build_ms', 5, build)
with HTTPServer(('127.0.0.1', 0), Handler) as http:
    threading.Thread(target=http.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{http.server_port}'

    def request(k, n=10):
        with urlopen(f'{base}/{k}?seats={n}', timeout=6) as response:
            value = json.load(response)['cents']
        assert value == expected(n), (k, n, value)

    for k in langs:
        for n in range(1, 101):
            request(k, n)
        for n in (0, 101, 'x', '1&seats=2'):
            try:
                request(k, n)
            except HTTPError as e:
                assert e.code == 400
            else:
                raise AssertionError(n)
    measure('http_ms', 101, request)
    http.shutdown()


def batch(k):
    actual = worker(k, 1, 20_000_000)
    assert actual == sum(map(expected, range(1, 101))) * 200_000


measure('batch_ms', 11, batch)
samples['bytes'] = {k: Path('out', k).stat().st_size for k in langs}
samples['host'] = platform.platform()
samples['gcc'] = subprocess.check_output(['gcc', '-dumpfullversion'], text=True).strip()
Path('results.json').write_text(json.dumps(samples, indent=2) + '\n')
