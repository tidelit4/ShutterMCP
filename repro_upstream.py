"""Reproduce upstream behavior live on Chiado with the unchanged src/server.py (346df52).

1. timelock_encrypt: decode encrypted_data and show that it contains the plaintext.
2. check_decryption_status right after encrypting: shows the status it reports while locked.
3. The legacy endpoint paths: show the raw 308 redirects.
"""
import base64, json, os, sys, time
import requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from server import SHUTTER_API_BASE, check_decryption_status, timelock_encrypt

message = f"upstream repro {int(time.time())}"
enc = json.loads(timelock_encrypt(message, str(int(time.time()) + 3600)))
print("REPRO timelock_encrypt status:", enc["status"], "identity:", enc.get("identity"))
print("REPRO encrypted_data:", enc["encrypted_data"][:80] + "...")
blob = json.loads(base64.b64decode(enc["encrypted_data"].split(":", 1)[1]))
print("REPRO decoded encrypted_data:", json.dumps(blob))
print("REPRO plaintext readable before unlock:", blob["message"] == message)

time.sleep(15)
print("REPRO check_decryption_status while locked:", json.dumps(json.loads(check_decryption_status(enc["identity"]))))

for path in ["/register_identity", "/get_data_for_encryption", "/get_decryption_key"]:
    method = requests.post if path == "/register_identity" else requests.get
    r = method(SHUTTER_API_BASE + path, allow_redirects=False, timeout=30)
    print("REPRO", path, r.status_code, "Location:", r.headers.get("Location"))
