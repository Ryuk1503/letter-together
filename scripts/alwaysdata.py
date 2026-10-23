"""Read-only alwaysdata connection check. Never prints credentials or raw responses."""
import argparse
import base64
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]


def load_settings(path: Path) -> dict[str, str]:
    """Parse literal KEY=value assignments; no shell execution/interpolation."""
    values = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator or not re.fullmatch(r"ALWAYSDATA_[A-Z_]+", key.strip()):
            raise ValueError("Invalid configuration line")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def api_get(resource: str, token: str, account: str = ""):
    if resource not in {"account", "site"}:
        raise ValueError("Unsupported read-only resource")
    username = token + (f" account={account}" if account else "")
    basic = base64.b64encode((username + ":").encode("utf-8")).decode("ascii")
    request = Request(
        f"https://api.alwaysdata.com/v1/{resource}/",
        headers={"Authorization": "Basic " + basic, "Accept": "application/json"},
        method="GET",
    )
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def check(settings: dict[str, str], get=api_get) -> int:
    token = settings.get("ALWAYSDATA_API_TOKEN", "")
    account = settings.get("ALWAYSDATA_ACCOUNT", "")
    if not token:
        print("Chưa có API token. Điền ALWAYSDATA_API_TOKEN trong .env.alwaysdata.")
        return 2
    if re.search(r"[\s:]", token):
        print("Token không hợp lệ: chỉ dán giá trị token, không thêm dấu hai chấm.")
        return 2
    if account and not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", account):
        print("Tên hosting không hợp lệ: dùng tên account, không dùng email hoặc URL.")
        return 2
    if not account:
        accounts = get("account", token)
        if not isinstance(accounts, list):
            raise ValueError("Unexpected account response")
        print("API đã kết nối. Các hosting truy cập được:")
        for item in accounts[:50]:
            if not isinstance(item, dict):
                raise ValueError("Unexpected account item")
            name = item.get("name", "")
            if isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", name):
                print("  " + name)
        print("Điền tên hosting vào ALWAYSDATA_ACCOUNT rồi chạy lại.")
        return 2
    sites = get("site", token, account)
    if not isinstance(sites, list):
        raise ValueError("Unexpected site response")
    print(f"API đã kết nối với hosting {account}. Có {len(sites)} site.")
    for site in sites[:50]:
        if not isinstance(site, dict):
            raise ValueError("Unexpected site item")
        site_id = site.get("id")
        if isinstance(site_id, int):
            print(f"  Site ID: {site_id}")
    print("Chỉ kiểm tra quyền đọc; chưa upload code, chỉnh cấu hình hay restart.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Read-only check (default)")
    args = parser.parse_args()
    try:
        settings = load_settings(ROOT / ".env.alwaysdata")
        return check(settings)
    except FileNotFoundError:
        print("Thiếu .env.alwaysdata. Copy từ .env.alwaysdata.example trước.")
        return 2
    except HTTPError as error:
        if error.code in (401, 403):
            print("API từ chối truy cập. Kiểm tra token và quyền đối với hosting.")
        elif error.code == 429:
            print("API đang giới hạn tần suất. Đợi một chút rồi thử lại.")
        else:
            print(f"alwaysdata trả HTTP {error.code}. Chưa thay đổi dữ liệu nào.")
        return 3
    except (URLError, TimeoutError):
        print("Chưa kết nối được alwaysdata. Kiểm tra mạng rồi thử lại.")
        return 3
    except (ValueError, UnicodeError, OSError):
        print("Không đọc được cấu hình hoặc phản hồi API. Không hiển thị dữ liệu bí mật.")
        return 2


if __name__ == "__main__":
    sys.exit(main())
