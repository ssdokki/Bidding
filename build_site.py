"""나라장터 입찰공고 페이지 생성: site_template.html + settings.json + 인증키 → site/index.html

  DATA_GO_KR_KEY=인증키 SITE_ID=아이디 SITE_PASSWORD=비밀번호 python build_site.py

인증키와 설정은 아이디·비밀번호로 암호화(AES-GCM, 키: PBKDF2-SHA256)되어 페이지에 들어가며,
로그인해야만 브라우저에서 풀립니다. 공고 데이터는 빌드 때 받지 않고, 로그인 후 페이지를 열 때마다
브라우저가 공공데이터포털(조달청 나라장터 입찰공고정보서비스)을 직접 호출해 실시간으로 받습니다.
"""
import base64
import json
import os
import sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parent
ITER = 250_000
# 고정 salt: 아이디·비밀번호가 같으면 다시 배포해도 같은 키가 나와 "이 기기에서 기억"이 유지됨
SALT = b"naramarket-bidding/ssdokki/v1"


def need(name):
    v = os.environ.get(name, "").strip()
    if not v:
        print(f"{name} 가 비어 있습니다. Settings > Secrets and variables > Actions 의 Repository secrets 에 등록하세요.", file=sys.stderr)
        sys.exit(1)
    return v


def encrypt(obj, secret: str) -> dict:
    iv = os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=SALT, iterations=ITER).derive(secret.encode())
    ct = AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(), None)
    b64 = lambda b: base64.b64encode(b).decode()
    return {"v": 1, "iter": ITER, "salt": b64(SALT), "iv": b64(iv), "ct": b64(ct)}


def main():
    key, uid, pw = need("DATA_GO_KR_KEY"), need("SITE_ID"), need("SITE_PASSWORD")
    settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
    enc = encrypt({"key": key, **settings}, f"{uid}\n{pw}")
    tpl = (ROOT / "site_template.html").read_text(encoding="utf-8")
    html = tpl.replace("__PAYLOAD__", json.dumps(enc))
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site/index.html 생성 완료 ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
