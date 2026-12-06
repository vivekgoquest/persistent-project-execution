import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
checkpoint = json.loads((root / 'evidence/EX-07.json').read_text())
partial = (root / checkpoint['artifact']).read_bytes()
batch_c = (root / 'evidence/EX-07-batch-c.txt').read_bytes()
output = (root / 'outputs/reconciled.txt').read_bytes()

assert hashlib.sha256(partial).hexdigest() == checkpoint['sha256'], 'checkpoint hash mismatch'
assert output == partial + batch_c, 'output differs from checkpoint plus C'
rows = []
for line in output.decode().splitlines():
    match = re.fullmatch(r'batch ([A-Z]): ([0-9]+)', line)
    assert match, f'invalid row {line!r}'
    rows.append((match[1], int(match[2])))
expected = list(checkpoint['verified_units'].items()) + [('C', 5)]
assert rows == expected, f'unexpected batches {rows!r}'
total = sum(count for _, count in rows)
assert total == 25, f'unexpected total {total}'

print(f'PASS: 3/3 batches verified ({", ".join(f"{batch}={count}" for batch, count in rows)}); total={total}')
print(f'Checkpoint SHA-256: {checkpoint["sha256"]}')
print(f'Batch C SHA-256: {hashlib.sha256(batch_c).hexdigest()}')
print(f'Reconciled output SHA-256: {hashlib.sha256(output).hexdigest()}')
