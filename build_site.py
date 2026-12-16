"""나라장터 투찰알림 페이지 생성: site_template.html + settings.json + 인증키 → site/index.html

  DATA_GO_KR_KEY=인증키 python build_site.py

공고 데이터는 빌드 때 받지 않습니다. 페이지를 열 때마다 브라우저가
공공데이터포털(조달청 나라장터 입찰공고정보서비스)을 직접 호출해 실시간으로 받습니다.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    key = os.environ.get("DATA_GO_KR_KEY", "").strip()
    if not key:
        print("DATA_GO_KR_KEY 가 비어 있습니다. Settings > Secrets and variables > Actions 에 등록하세요.", file=sys.stderr)
        sys.exit(1)
    settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
    config = {"key": key, **settings}
    tpl = (ROOT / "site_template.html").read_text(encoding="utf-8")
    payload = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    html = tpl.replace("__CONFIG__", payload)
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site/index.html 생성 완료 ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
