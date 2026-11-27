#!/usr/bin/env python3
"""Check delivered HTML for a TikTok browser Pixel without running JavaScript."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


EVENTS = ("SubmitForm", "Lead")
MAX_BYTES = 8 * 1024 * 1024
PIXEL_ID = re.compile(r"[A-Za-z0-9]{10,64}\Z")
ENDPOINT = re.compile(r"(?:https?:)?//analytics\.tiktok\.com(?=[/:?#\s'\"]|$)", re.I)
LOAD = re.compile(r"(?<![\w$])ttq\s*\.\s*load\s*\(")
TRACK = re.compile(r"(?<![\w$])ttq\s*\.\s*track\s*\(\s*(['\"])(Lead|SubmitForm)\1(?=\s*[,)])")
GUARD = re.compile(r"if\s*\(\s*window\.tiktokB2BCanTrack\?\.\(\)\s*\)\s*$")
BUTTON_CLICK = re.compile(r"""(?:\baddEventListener|\.on|\.click)\s*\(\s*['"]click['"]|\.on\s*\(\s*['"]click\.|\.click\s*\(|\bonclick\s*=""", re.I)
JS_PART = re.compile(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|/\*[\s\S]*?\*/|//[^\r\n]*""")
JS_TYPES = {"", "module", "text/javascript", "application/javascript",
            "text/ecmascript", "application/ecmascript"}
GATE_ID = "tiktok-b2b-consent-pixel"


def uncomment(code):
    return JS_PART.sub(lambda m: m[1] or " ", code)


def normalize(code):
    parts = []
    start = 0
    for token in JS_PART.finditer(code):
        parts.append(re.sub(r"\s+", "", code[start:token.start()]))
        if token[1]:
            parts.append(token[1])
        start = token.end()
    parts.append(re.sub(r"\s+", "", code[start:]))
    return "".join(parts)


def code_matches(pattern, code):
    strings = iter(JS_PART.finditer(code))
    literal = next(strings, None)
    for match in pattern.finditer(code):
        while literal and literal.end() <= match.start():
            literal = next(strings, None)
        if not literal or match.start() < literal.start():
            yield match


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.tags = []
        self.links = []
        self.handlers = []
        self.script = None
        self.link = None
        self.inert_html = 0

    def handle_starttag(self, tag, items):
        if tag in ("template", "noscript"):
            self.inert_html += 1
        if self.inert_html:
            return
        attrs = {key: value or "" for key, value in items}
        self.tags.append((tag, attrs))
        if tag == "script":
            self.script = [attrs, ""]
            self.scripts.append(self.script)
        if tag == "a":
            self.link = [attrs.get("href", ""), ""]
            self.links.append(self.link)
        for name, value in attrs.items():
            if name.startswith("on") and value:
                self.handlers.append((name, value))

    def handle_endtag(self, tag):
        if self.inert_html:
            if tag in ("template", "noscript"):
                self.inert_html -= 1
            return
        if tag == "script":
            self.script = None
        if tag == "a":
            self.link = None

    def handle_data(self, data):
        if self.inert_html:
            return
        if self.script is not None:
            self.script[1] += data
        elif self.link is not None:
            self.link[1] += data


def privacy_links(page):
    pattern = re.compile(r"privacy|datenschutz|confidentialit|privacidad|隐私|隱私", re.I)
    links = []
    for href, label in page.links:
        href = href.strip()
        try:
            parsed = urlsplit(href)
        except ValueError:
            continue
        if parsed.scheme in ("", "https", "http") and (parsed.path or parsed.netloc):
            if pattern.search(parsed.path) or pattern.search(label):
                links.append(href.split("?")[0].split("#")[0])
    return sorted(set(links))


def inspect(page):
    forms = []
    plugins = set()
    wordpress = False
    shopify = False
    gtm = False
    ajax_hint = False
    markers = {
        "CF7": r"\bwpcf7\b|\bcontact-form-7\b",
        "Elementor": r"\belementor-form\b|/elementor-pro/",
        "WPForms": r"\bwpforms(?:-form|-container|-ajax-form)?\b",
        "WPCode": r"\bwpcode\b|\binsert-headers-and-footers\b",
    }
    for tag, attrs in page.tags:
        if tag == "form":
            forms.append({"id": attrs.get("id") or None,
                          "method": attrs.get("method", "get").lower()})
        values = " ".join(attrs.values())
        wordpress |= bool(re.search(r"wp-(content|includes|json)|\bwordpress\b", values, re.I))
        shopify |= bool(re.search(r"cdn\.shopify\.com|\bshopify-section\b", values, re.I))
        gtm |= "googletagmanager.com" in values
        for plugin, pattern in markers.items():
            if re.search(pattern, values, re.I):
                plugins.add(plugin)
        ajax_hint |= any(name.startswith("data-ajax") for name in attrs)
    for _, code in page.scripts:
        gtm |= "googletagmanager.com/gtm.js" in code
        ajax_hint |= bool(re.search(r"\btiktok-b2b:form-success\b|\bfetch\s*\(|\.ajax\s*\(", code))

    form_types = sorted(plugins.intersection({"CF7", "Elementor", "WPForms"}))
    if forms and not form_types:
        form_types.append("Generic AJAX candidate" if ajax_hint else "Generic HTML")
    platform = "WordPress" if wordpress or plugins else "Shopify" if shopify else "Template/static or unknown"
    return {
        "platform": platform, "plugins": sorted(plugins), "form_types": form_types,
        "forms": forms, "gtm": gtm, "privacy_links": privacy_links(page),
    }


def valid_id(value):
    return bool(PIXEL_ID.fullmatch(value) and not
                re.search(r"YOUR|REPLACE|PLACEHOLDER|PIXELID|^X+$", value, re.I))


def verify(page, summary, args, urls):
    checks = []

    def add(status, check, message):
        checks.append(dict(status=status, check=check, message=message))

    if urls:
        secure = all(urlsplit(url).scheme == "https" for url in urls)
        add("PASS" if secure else "WARN", "https",
            "初始地址与跳转链使用 HTTPS。" if secure else "请求或跳转链使用了 HTTP。公开站请改用 HTTPS。")

    if args.inspect:
        add("PASS", "inspect", "已读取页面。平台、插件和表单类型依据 HTML 线索推断。")
        return checks

    eu = args.region in ("eu", "us-eu")
    scripts = []
    inert = []
    direct = 0
    for attrs, code in page.scripts:
        kind = attrs.get("type", "").strip().lower().split(";")[0]
        src = attrs.get("src", "")
        if kind in JS_TYPES:
            direct += bool(src and ENDPOINT.match(src))
            if not src:
                scripts.append(uncomment(code))
        elif kind == "text/plain" and attrs.get("id") == GATE_ID and not src:
            inert.append(uncomment(code))

    handler_code = [uncomment(code) for _, code in page.handlers]
    active = scripts + handler_code
    all_code = active + inert
    calls = [(code, call) for code in all_code for call in code_matches(LOAD, code)]
    endpoint_count = direct + sum(len(ENDPOINT.findall(code)) for code in all_code)
    if not calls or not endpoint_count:
        add("FAIL", "pixel_base", "缺少 TikTok 脚本地址或 ttq.load。若由 GTM 或外部 JS 注入，请在浏览器验证。")
    elif len(calls) > 1 or direct or endpoint_count > 1:
        add("FAIL", "pixel_base", "发现重复 Pixel 加载或多个基础脚本地址。检查主题、插件和 GTM。")
    elif not ENDPOINT.search(calls[0][0]):
        add("FAIL", "pixel_base", "TikTok 脚本地址与 ttq.load 分散在不同代码块。请核对基础代码。")
    else:
        add("PASS", "pixel_base", "找到一处 TikTok 脚本地址和一次 ttq.load。")

    if len(calls) == 1:
        code, call = calls[0]
        match = re.match(r"""\s*(['"])([^'"]+)\1\s*[,)]""", code[call.end():])
        pixel_id = match[2] if match else ""
        if not valid_id(pixel_id):
            add("FAIL", "pixel_id", "Pixel ID 是占位符、格式异常或无法从 HTML 读取。")
        elif args.pixel_id and pixel_id != args.pixel_id:
            add("FAIL", "pixel_id", "页面 Pixel ID 与指定 ID 不一致。")
        else:
            add("PASS", "pixel_id", "Pixel ID 与指定值一致。" if args.pixel_id else
                "Pixel ID 格式有效。可传入后台 ID 来核对归属。")

    if inert and not eu:
        add("WARN", "inert_pixel", "发现同意后才运行的基础代码。使用 --region eu 检查门控结构。")

    tracked = [(code, match) for code in all_code for match in code_matches(TRACK, code)]
    matched = [match[2] for _, match in tracked if not args.event or match[2] == args.event]
    if not args.base_only:
        if not matched:
            add("FAIL", "conversion", "未找到所需转化事件。感谢页方案应检查感谢页源代码。")
        elif len(tracked) > 1:
            add("WARN", "conversion", "找到多处 Lead/SubmitForm。请确认同一次成功只回传一次。")
        else:
            add("PASS", "conversion", f"找到 {matched[0]}。实际触发需用浏览器验证。")

    unsafe_click = any(TRACK.search(code) and BUTTON_CLICK.search(code) for code in scripts)
    unsafe_click |= any(name == "onclick" and TRACK.search(code) for name, code in page.handlers)
    if unsafe_click:
        add("WARN", "button_click", "转化可能直接绑在点击上，未校验表单提交成功。请改接成功回调并测失败提交。")
    if any(re.search(r"YOUR_(CF7|ELEMENTOR|WPFORMS)_FORM_ID", code) for code, _ in tracked):
        add("FAIL", "form_id", "触发片段仍含表单 ID 占位符。请填写实际表单或组件 ID。")

    add("PASS" if summary["privacy_links"] else ("FAIL" if eu else "WARN"),
        "privacy", "找到隐私政策链接线索。" if summary["privacy_links"] else "未找到可识别的隐私政策链接。")

    if eu:
        wrapper = Path(__file__).resolve().parents[1] / "assets" / "eu-consent-wrapper.js"
        expected = normalize(wrapper.read_text(encoding="utf-8"))
        gate_seen = any(normalize(code) == expected for code in scripts)
        early_links = any(tag == "link" and ENDPOINT.match(attrs.get("href", ""))
                          for tag, attrs in page.tags)
        exposed = direct or early_links or any(LOAD.search(code) or ENDPOINT.search(code) for code in active)
        if len(inert) != 1 or not gate_seen or exposed:
            add("FAIL", "consent", "基础代码裸放或无法识别门控。请按指南接入门控，外部 CMP/GTM 方案须浏览器验收。")
        elif any(code in inert or not GUARD.search(code[:match.start()]) for code, match in tracked):
            add("FAIL", "consent", "转化事件缺少可识别的同意判断。")
        else:
            add("PASS", "consent", "识别到门控结构。须实测 CMP 同意、拒绝和撤回。")
    return checks


def read_input(args):
    def decode(data, encoding):
        if len(data) > MAX_BYTES:
            raise ValueError("页面超过 8 MiB。")
        return data.decode(encoding or "utf-8-sig", errors="replace")

    if args.file:
        with args.file.open("rb") as source:
            return decode(source.read(MAX_BYTES + 1), None), []
    parsed = urlsplit(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None:
        raise ValueError("请输入无账号密码的 HTTP 或 HTTPS 网址。")


    urls = [args.url]

    class RecordRedirects(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            target = urlsplit(newurl)
            if target.scheme not in ("http", "https") or target.username is not None:
                raise ValueError("跳转目标必须是无账号密码的 HTTP 或 HTTPS 网址。")
            urls.append(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = build_opener(RecordRedirects())
    request = Request(args.url, headers={"User-Agent": "TikTok-B2B-Pixel-Check/1.0", "Accept": "text/html"})
    with opener.open(request, timeout=10) as response:
        if response.headers.get_content_type() not in ("text/html", "application/xhtml+xml"):
            raise ValueError("网址返回的内容不是 HTML。")
        return decode(response.read(MAX_BYTES + 1), response.headers.get_content_charset()), urls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path)
    source.add_argument("--url")
    parser.add_argument("--inspect", action="store_true", help="识别页面，未安装 Pixel 仍可识别。")
    parser.add_argument("--pixel-id")
    parser.add_argument("--event", choices=EVENTS)
    parser.add_argument("--region", choices=("us", "eu", "us-eu"), default="us")
    parser.add_argument("--base-only", action="store_true", help="只要求基础代码，适用于独立感谢页流程中的表单入口。")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.base_only and args.event:
        parser.error("--base-only 与 --event 不能同时使用")
    if args.pixel_id and not valid_id(args.pixel_id):
        parser.error("--pixel-id 需要有效的 Pixel ID")

    summary = {}
    try:
        html, urls = read_input(args)
        page = Page()
        page.feed(html)
        page.close()
        summary = inspect(page)
        checks = verify(page, summary, args, urls)
    except (OSError, URLError, ValueError, LookupError) as exc:
        checks = [{"status": "FAIL", "check": "input", "message": str(exc)}]

    overall = next((level for level in ("FAIL", "WARN")
                    if any(item["status"] == level for item in checks)), "PASS")
    if args.json:
        print(json.dumps({"status": overall, "inspection": summary, "checks": checks}, ensure_ascii=False))
    else:
        if args.inspect and summary:
            print(f"平台 {summary['platform']}")
            print("插件 " + (", ".join(summary["plugins"]) or "未识别"))
            print("表单 " + (", ".join(summary["form_types"]) or "未识别"))
            print("表单数量 " + str(len(summary["forms"])))
            print("隐私链接 " + (", ".join(summary["privacy_links"]) or "未识别"))
            print("GTM 线索 " + ("有" if summary["gtm"] else "未识别"))
        for item in checks:
            print(f"{item['status']} [{item['check']}] {item['message']}")
        print(f"总结果 {overall}")
    return int(overall == "FAIL")


if __name__ == "__main__":
    raise SystemExit(main())
