"""Run: PYTHONPATH=. python3 tests/test_disable_enable_all.py

Disable All / Enable All panel buttons: every account flips at once,
counts are reported, and the state persists in the accounts file.
Uses a temporary home and fake accounts only.
"""
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
HOME = tempfile.TemporaryDirectory(prefix="muse-disable-all-test-")
os.environ.update(MUSE2API_HOME=HOME.name, MUSE2API_PROFILE_ROOT=HOME.name,
                  MUSE2API_KEY="test-only")
import app

store = app.store
store.accounts = [
    {"id": "a1", "label": "1", "enabled": True, "cookies": {}},
    {"id": "a2", "label": "2", "enabled": True, "cookies": {}},
    {"id": "a3", "label": "3", "enabled": False, "cookies": {}},
    {"id": "a4", "label": "4", "cookies": {}},  # no enabled key = enabled
]

# Endpoint functions directly (auth dependency bypassed in this unit test).
result = app.disable_all_accounts()
assert result == {"total": 4, "changed": 3, "enabled": 0}, result
assert all(a["enabled"] is False for a in store.accounts)

# Persisted to the accounts file, so a restart keeps them disabled.
on_disk = json.loads(Path(app.CFG.accounts_file).read_text())
assert all(a["enabled"] is False for a in on_disk), on_disk

# Second press changes nothing but still reports the counts.
result = app.disable_all_accounts()
assert result == {"total": 4, "changed": 0, "enabled": 0}, result

result = app.enable_all_accounts()
assert result == {"total": 4, "changed": 4, "enabled": 4}, result
assert all(a["enabled"] is True for a in store.accounts)
on_disk = json.loads(Path(app.CFG.accounts_file).read_text())
assert all(a["enabled"] is True for a in on_disk), on_disk

# Panel carries both buttons next to Pause Jobs.
html = (ROOT / "admin.html").read_text()
assert "Disable All" in html and "Enable All" in html
assert "/admin/accounts/disable-all" in html
assert "/admin/accounts/enable-all" in html

print("PASS: disable-all/enable-all flip every account, counts reported, state persisted")
