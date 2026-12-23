"""A16 item 2: executable reference model + exhaustive test vectors for FW-VAR-04 (MODEL_ID / NVS gate before KA_ARM).
This is a hardware-side specification for Codex, not firmware. Codex implements the gate in ESP-IDF and must pass every
vector in docs/svc100_din_r8/a16/fw_vectors/fw_var04_vectors.csv in a host test.
Inputs per vector
  iox     : 'ok' | 'nack_u47' | 'nack_u46'            (I2C ACK of 0x21 / 0x24)
  reads   : three 2-bit MODEL_ID reads 'ID1ID0' taken >= 10 ms apart, e.g. '10/10/10'
  nvs     : 'missing' | 'corrupt' (CRC/format bad) | 'unknown' (valid CRC, value not in table) | one of the model names
  mode    : 'normal' | 'service'   (USB service mode with SVC_BTN held at boot)
Outputs
  model   : decoded model or '-'
  fault   : '' or fault code
  arm     : 1 if KA_ARM may be started (all other interlocks still apply), else 0
  bus     : 'off' | 'std'   (RS-485 roles allowed)
  nvs_write_allowed : 1 only in service mode with a valid stable code (end-of-line T-VAR-1 writes hw_model)
Usage: python3 gen/a16_model_gate_ref.py   -> writes the CSV and runs the property checks (exit 1 on failure)."""
import csv, itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../../..'))
OUT = os.path.join(ROOT, 'docs/svc100_din_r8/a16/fw_vectors'); os.makedirs(OUT, exist_ok=True)
CODE = {'10': 'SVC-100', '01': 'SVC-200', '00': 'SVC-100-LITE'}      # '11' invalid
NVS = ['missing', 'corrupt', 'unknown'] + list(CODE.values())


def gate(iox, reads, nvs, mode):
    r = reads.split('/')
    if iox != 'ok':
        return dict(model='-', fault='IOX_MISSING', arm=0, bus='off', nvs_write_allowed=0)
    if len(set(r)) != 1:
        return dict(model='-', fault='MODEL_UNSTABLE', arm=0, bus='off', nvs_write_allowed=0)
    c = r[0]
    if c not in CODE:
        return dict(model='-', fault='MODEL_INVALID', arm=0, bus='off', nvs_write_allowed=0)
    m = CODE[c]; bus = 'off' if m == 'SVC-100-LITE' else 'std'
    if mode == 'service':   # end-of-line / repair: outputs never armed in service mode, hw_model may be (re)written
        return dict(model=m, fault='SERVICE_MODE', arm=0, bus='off', nvs_write_allowed=1)
    if nvs == 'missing':
        return dict(model=m, fault='NVS_MISSING', arm=0, bus='off', nvs_write_allowed=0)
    if nvs in ('corrupt', 'unknown'):
        return dict(model=m, fault='NVS_CORRUPT', arm=0, bus='off', nvs_write_allowed=0)
    if nvs != m:
        return dict(model=m, fault='MODEL_MISMATCH', arm=0, bus='off', nvs_write_allowed=0)
    return dict(model=m, fault='', arm=1, bus=bus, nvs_write_allowed=0)


codes = ['00', '01', '10', '11']
rows = []
for iox, mode, nvs in itertools.product(['ok', 'nack_u47', 'nack_u46'], ['normal', 'service'], NVS):
    for reads in itertools.product(codes, repeat=3):
        rd = '/'.join(reads)
        rows.append(dict(iox=iox, reads=rd, nvs=nvs, mode=mode, **gate(iox, rd, nvs, mode)))
cols = ['iox', 'reads', 'nvs', 'mode', 'model', 'fault', 'arm', 'bus', 'nvs_write_allowed']
with open(os.path.join(OUT, 'fw_var04_vectors.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
# property checks (the safety intent, independent of the table construction)
E = []
for r in rows:
    stable = len(set(r['reads'].split('/'))) == 1; c = r['reads'][:2]
    if r['arm'] and not (r['iox'] == 'ok' and stable and c in CODE and r['mode'] == 'normal' and r['nvs'] == CODE[c]):
        E.append(f'P1 arm allowed outside valid+stable+NVS match: {r}')
    if r['arm'] and r['fault']: E.append(f'P2 arm with fault: {r}')
    if c == '11' and stable and r['arm']: E.append(f'P3 arm on invalid code: {r}')
    if r['nvs'] in ('missing', 'corrupt', 'unknown') and r['arm']: E.append(f'P4 arm without valid NVS: {r}')
    if r['model'] == 'SVC-100-LITE' and r['bus'] != 'off': E.append(f'P5 Lite with bus enabled: {r}')
    if r['mode'] == 'service' and r['arm']: E.append(f'P6 arm in service mode: {r}')
    if r['nvs_write_allowed'] and r['mode'] != 'service': E.append(f'P7 NVS write outside service mode: {r}')
n_arm = sum(r['arm'] for r in rows)
print(f'{len(rows)} vectors, arm allowed in {n_arm} (expected 3 = one per valid model, iox ok, stable, NVS match, normal mode); property failures {len(E)}')
if n_arm != 3: E.append(f'expected exactly 3 arm vectors, got {n_arm}')
for e in E[:10]: print('FAIL', e)
sys.exit(1 if E else 0)
