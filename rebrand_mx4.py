import glob, io, os, py_compile, re, shutil, tokenize

candidates = (
    glob.glob('main.py')
    + glob.glob('/sdcard/Download/aryanmod/main.py')
    + glob.glob('/sdcard/Download/ariyan_final/main3.py')
    + glob.glob('/sdcard/**/main.py', recursive=True)
)
if not candidates:
    raise SystemExit("[!] main.py not found")

target = candidates[0]
backup = target + ".bak"
shutil.copy2(target, backup)
print(f"[+] Target: {target}")
print(f"[+] Backup: {backup}")

with open(target, "r", encoding="utf-8") as f:
    src = f.read()

SKIP_MODULES = {"ARIYANTeam_pb2", "ARIYANFF_pb2", "ARIYAN_XT", "ARIYAN_X"}

def replace_brand(text: str) -> str:
    if any(m in text for m in SKIP_MODULES):
        return text
    text = re.sub(r'ARIYAN\s+GLORY\s+PRO', 'MX4 GLORY PRO', text, flags=re.IGNORECASE)
    text = re.sub(r'ARIYAN\s+ACCOUNT\s+CREATOR', 'MX4 ACCOUNT CREATOR', text, flags=re.IGNORECASE)
    text = text.replace('Aʀɪʏᴀɴ', 'MX4').replace('ᴀʀɪʏᴀɴ', 'MX4')
    text = text.replace('ARIYAN', 'MX4').replace('Ariyan', 'MX4').replace('ariyan', 'mx4')
    return text

XOR_RE = re.compile(
    r'bytes\(\[\s*_x\s*\^\s*(\d+)\s+for\s+_x\s+in\s+\[([0-9,\s]+)\]\s*\]\)\.decode\((["\'][^"\']+["\'])\)'
)

def decode_and_patch_xor(expr: str) -> str:
    def _sub(m):
        key = int(m.group(1))
        nums = [int(x.strip()) for x in m.group(2).split(',') if x.strip()]
        enc = m.group(3)
        try:
            plain = bytes([n ^ key for n in nums]).decode('utf-8')
        except Exception:
            return m.group(0)
        patched = replace_brand(plain)
        if patched == plain:
            return m.group(0)
        new_nums = ', '.join(str(b ^ key) for b in patched.encode('utf-8'))
        print(f"  [XOR] {plain!r} -> {patched!r}")
        return f"bytes([_x ^ {key} for _x in [{new_nums}]]).decode({enc})"
    return XOR_RE.sub(_sub, expr)

src = decode_and_patch_xor(src)

changes = 0
new_tokens = []
for tok in tokenize.generate_tokens(io.StringIO(src).readline):
    t_type, t_str, start, end, line = tok
    t_name = tokenize.tok_name.get(t_type, "")
    if t_type in (tokenize.STRING, tokenize.COMMENT) or t_name.startswith("FSTRING_"):
        updated = replace_brand(t_str)
        if updated != t_str:
            changes += 1
            print(f"  [L{start[0]}] {t_str.strip()[:70]} -> {updated.strip()[:70]}")
            t_str = updated
    new_tokens.append((t_type, t_str, start, end, line))

out_src = tokenize.untokenize(new_tokens)
with open(target, "w", encoding="utf-8") as f:
    f.write(out_src)

py_compile.compile(target, doraise=True)
print(f"[+] Done! Updated {changes} credit strings/comments and verified syntax OK.")
