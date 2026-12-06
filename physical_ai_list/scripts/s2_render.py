"""Stage 2c: read pages that answer the crawler normally but build their text with
JavaScript (single-page applications), by rendering them in a headless browser that
carries the same honest crawler user-agent.

Usage: python3 -I s2_render.py <keys.csv> <fetch_dir> <out_dir> [--concurrency 6] [--limit N]

Only pages that returned HTTP 200 to the plain fetch are rendered, and a page whose
plain or rendered text is a bot check (a JavaScript-and-cookie challenge, a captcha,
an access-denied notice) is skipped: no check is worked around. Appends to
<out_dir>/render.jsonl and writes <out_dir>/texts/<key>.txt.gz.
"""
import argparse, asyncio, gzip, json, os, re, sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s0_fetch as f0  # noqa: E402

CHECK = re.compile(r"requires? (js|javascript)[^.]{0,30}(and )?cookies|enable javascript and cookies|"
                   r"are you a robot|verify (that )?you are (a )?human|checking your browser|just a moment|"
                   r"captcha|incapsula|request unsuccessful|access denied|unusual traffic|pardon our interruption|"
                   r"request blocked|bot detection|security check", re.I)


async def render(ctx, sem, k, link, fetch_dir, out_dir):
    rec = {"key": k, "link": link}
    hp = os.path.join(fetch_dir, "html", k + ".html.gz")
    try:
        plain = gzip.open(hp, "rt", encoding="utf8").read() if os.path.exists(hp) else ""
    except (OSError, EOFError):
        plain = ""
    if CHECK.search(re.sub(r"<[^>]+>", " ", plain)[:4000]):  # including what the page says to script-less readers
        rec["route"] = "bot_check_not_rendered"
        return rec
    async with sem:
        page = await ctx.new_page()
        try:
            resp = await page.goto(link, wait_until="domcontentloaded", timeout=45000)
            try:
                await page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:  # noqa: BLE001
                pass
            await page.wait_for_timeout(1500)
            html = await page.content()
            body = await page.evaluate("document.body ? document.body.innerText : ''")
            rec["status"] = resp.status if resp else None
            rec["final_url"] = page.url
        except Exception as e:  # noqa: BLE001
            rec.update(route="render_failed", error=type(e).__name__ + ": " + str(e)[:150])
            return rec
        finally:
            await page.close()
    txt, title, _err, how = f0.html_text(html, link)
    if not f0.enough(txt) or len(body) > 3 * len(txt):
        txt = body if f0.enough(body) else txt
    if rec.get("status") and rec["status"] >= 400 or CHECK.search(txt[:2000]) and len(txt) < 3000:
        rec["route"] = "bot_check_or_error_after_render"
        return rec
    if not f0.enough(txt):
        rec["route"] = "no_text_after_render"
        return rec
    rec.update(route="rendered", via="page rendered with JavaScript (same crawler identity)",
               resolved_url=rec["final_url"], title=(title or "")[:300], text_words=len(txt.split()),
               text_chars=len(txt))
    with gzip.open(os.path.join(out_dir, "texts", k + ".txt.gz"), "wt", encoding="utf8") as f:
        f.write(txt)
    return rec


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys"); ap.add_argument("fetch_dir"); ap.add_argument("out")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    from playwright.async_api import async_playwright
    os.makedirs(os.path.join(a.out, "texts"), exist_ok=True)
    K = pd.read_csv(a.keys)
    log = os.path.join(a.out, "render.jsonl")
    done = {json.loads(l)["key"] for l in open(log)} if os.path.exists(log) else set()
    todo = [(r.key, str(r.link)) for r in K.itertuples() if r.key not in done][: a.limit]
    print(f"{len(K)} pages, {len(done)} done, {len(todo)} to render", flush=True)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    async with async_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH")  # a system Chromium, if Playwright's own is not installed
        br = await p.chromium.launch(proxy={"server": proxy} if proxy else None, executable_path=exe,
                                     args=["--no-sandbox"])
        ctx = await br.new_context(user_agent=f0.UA, locale="en-US")
        await ctx.route(re.compile(r"\.(png|jpe?g|gif|webp|svg|woff2?|ttf|mp4|ico)(\?|$)", re.I),
                        lambda route: route.abort())
        sem = asyncio.Semaphore(a.concurrency)
        with open(log, "a") as out:
            for fut in asyncio.as_completed([render(ctx, sem, k, l, a.fetch_dir, a.out) for k, l in todo]):
                rec = await fut
                out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
        await br.close()
    print("done", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
