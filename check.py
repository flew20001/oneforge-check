"""OneForge Check. Local workflow verification for synthetic test projects."""
import argparse
import base64
from datetime import datetime, timezone
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, Error, TimeoutError as BrowserTimeout

HOME = Path(__file__).resolve().parent
DEVICES = {'Desktop': (1280, 840), 'Phone': (390, 844)}
ARITY = {'fill': 3, 'click': 2, 'select': 3, 'reload': 1, 'expect': 3, 'visible': 2}


def origin(url):
    if not isinstance(url, str) or not re.fullmatch(r'http://127\.0\.0\.1:[1-9][0-9]{0,4}(?:/[!-~]*)?', url) or '\\' in url:
        raise ValueError('Use http://127.0.0.1:PORT/ with an optional path on your local test server.')
    p = urlsplit(url)
    if not p.port:
        raise ValueError('Port required')
    return p.scheme + '://' + p.netloc


def validate(plan):
    if not isinstance(plan,dict) or not isinstance(plan.get('title'),str) or not plan['title'].strip():
        raise ValueError('Expected a title')
    if not isinstance(plan.get('flows'),list) or not 1 <= len(plan['flows']) <= 20:
        raise ValueError('Expected 1–20 flows')
    seen=set()
    for flow in plan['flows']:
        if not isinstance(flow,dict) or not isinstance(flow.get('name'),str) or not flow['name'].strip() or flow['name'] in seen:
            raise ValueError('Expected a unique flow name')
        seen.add(flow['name'])
        steps=flow.get('steps')
        if not isinstance(steps,list) or not 1 <= len(steps) <= 30:
            raise ValueError('Expected 1–30 steps')
        for step in steps:
            if not isinstance(step,list) or not step or any(not isinstance(s,str) for s in step) or ARITY.get(step[0])!=len(step):
                raise ValueError('Invalid step. See examples/studio.json')
            if len(step)>1 and not step[1].strip():
                raise ValueError('Empty selector')
        if steps[-1][0] not in ('expect','visible'):
            raise ValueError('End each flow with a visible or expect assertion.')


def launch(pw):
    for channel in (None,'chrome','msedge'):
        try:
            return pw.chromium.launch(channel=channel,headless=True)
        except Error:
            continue
    raise ValueError('Install Chromium with python -m playwright install chromium')


def perform(page,step):
    op=step[0]
    if op=='reload':
        r=page.reload(wait_until='domcontentloaded')
        if not r or not r.ok:
            raise AssertionError('Reload failed')
        return 'Reload the page'
    field=page.locator(step[1])
    field.wait_for(state='attached' if op=='expect' and not step[2] else 'visible')
    if op=='expect':
        from playwright.sync_api import expect
        try:
            expect(field).to_have_text(step[2],use_inner_text=True,timeout=1800)
        except AssertionError:
            actual=field.inner_text(timeout=800).strip()[:160]
            raise AssertionError(f'Expected {step[2]!r}. Observed {actual!r}.') from None
        return f'Check text on {step[1]} = {step[2]!r}'
    if op=='fill':
        field.fill(step[2])
    elif op=='select':
        field.select_option(value=step[2])
    elif op=='click':
        field.click()
    return f'{op.capitalize()} {step[1]}' + (' with synthetic input' if op in ('select','fill') else '')


def exercise(browser,url,flow,device):
    width,height=DEVICES[device]
    root=origin(url)
    ctx=browser.new_context(viewport={'width':width,'height':height},service_workers='block',
                            accept_downloads=False,reduced_motion='reduce')
    issues,trace=[],[]
    def add(msg):
        if msg not in issues:
            issues.append(msg)
    def allow(route):
        if route.request.url.startswith(root+'/'):
            return route.continue_()
        add('A request outside the test origin was blocked. Use a self-contained test build.')
        return route.abort()
    ctx.route('**/*',allow)
    def block_socket(ws):
        add('WebSocket traffic was blocked. This build requires a local mock.')
        ws.close()
    ctx.route_web_socket('**/*',block_socket)
    page=ctx.new_page()
    page.set_default_timeout(3000)
    page.on('pageerror',lambda _:add('The page raised an uncaught JavaScript error. Check the browser console.'))
    page.on('popup',lambda _:add('The flow opened a second page. This runner only verifies the original tab.'))
    page.on('dialog',lambda d:(add('A browser dialog interrupted the workflow.'),d.dismiss()))
    def layout():
        size=page.evaluate("""() => ({w:document.documentElement.scrollWidth,
                    empty:!document.body || document.body.getBoundingClientRect().height===0})""")
        if size['w']>width+1:
            add(f"Horizontal overflow. Page width {size['w']}px exceeds {width}px. Check fixed widths and long text.")
        if size['empty']:
            add('No visible document body at this checkpoint.')
    image=''
    label='Open test page'
    try:
        r=page.goto(url,wait_until='domcontentloaded',timeout=8000)
        if not r or not r.ok:
            raise AssertionError('The page did not return a successful response.')
        page.wait_for_selector('body',state='visible')
        layout()
        for i,step in enumerate(flow['steps'],1):
            label=f'Step {i} · '+ ' '.join(step[:2])
            trace.append(perform(page,step))
            layout()
        page.wait_for_timeout(120)
        layout()
    except AssertionError as e:
        add(f'{label} · {e}')
    except BrowserTimeout:
        add(f'{label} · Timed out waiting for the page or control.')
    except Error:
        add(f'{label} · Browser action failed. Check the server, selector and page state.')
    finally:
        try:
            image=base64.b64encode(page.screenshot(type='jpeg',quality=84,timeout=3500)).decode()
        except Error:
            add('Screenshot unavailable.')
        ctx.close()
    return dict(flow=flow['name'],device=device,width=width,height=height,
                passed=not issues,steps=trace,issues=issues,image=image)


def report(title,rows,date):
    passed=sum(r['passed'] for r in rows)
    blocks=[]
    for r in sorted(rows,key=lambda t:t['passed']):
        state='Pass' if r['passed'] else 'Review'
        items=''.join('<li>'+escape(s)+'</li>' for s in r['steps'])
        warnings=''.join('<p class="issue">'+escape(s)+'</p>' for s in r['issues'])
        shot=f'<img alt="Last browser view" src="data:image/jpeg;base64,{r["image"]}">' if r['image'] else ''
        blocks.append(f'<article><div><small>{r["device"]} · {r["width"]} × {r["height"]}</small>'
                      f'<h2>{escape(r["flow"])}</h2><b class="{state}">{state}</b>{warnings}'
                      f'<h3>Steps completed</h3><ol>{items}</ol></div>{shot}</article>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{escape(title)} | OneForge Check</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f7f6;color:#12362e;font:16px/1.5 system-ui}}
main{{width:min(94%,1000px);margin:36px auto}}header{{background:#103b34;color:white;padding:30px;border-radius:20px}}
h1,h2{{line-height:1.15;letter-spacing:-.04em;overflow-wrap:anywhere}}strong{{color:#caff9f;font-size:28px}}
article{{background:white;margin:18px 0;padding:26px;display:grid;grid-template-columns:1fr 48%;gap:24px;border:1px solid #d7e4dc;border-radius:16px;break-inside:avoid}}
img{{max-height:480px;max-width:100%;justify-self:center;border:1px solid #d8dfdf;border-radius:10px}}
small,h3{{font:14px monospace}}h3{{margin-top:24px}}li,p{{overflow-wrap:anywhere}}b{{padding:5px 12px;border-radius:8px}}
.Review,.issue{{background:#fff0db;color:#813311}}.Pass{{background:#dbf9df;color:#124b38}}.issue{{padding:10px}}
@media(max-width:680px){{article{{grid-template-columns:100%;padding:18px}}}}@media print{{header{{color:black;background:white}}strong{{color:black}}}}
</style><main><header>OneForge Check &nbsp; / &nbsp; {date}<h1>{escape(title)}</h1>
<strong>{passed} of {len(rows)} runs passed</strong><p>Chromium · desktop and phone-sized viewports · synthetic inputs</p></header>
{''.join(blocks)}<p>Each flow starts in a fresh browser context. Screenshots show the last view. Results cover only the listed actions and checks. No physical devices, security audit or production certification.</p></main></html>"""


def run(url,plan,out):
    validate(plan)
    origin(url)
    out.mkdir(parents=True,exist_ok=False)
    with sync_playwright() as pw:
        browser=launch(pw)
        try:
            rows=[exercise(browser,url,f,d) for f in plan['flows'] for d in DEVICES]
        finally:
            browser.close()
    date=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    (out/'report.html').write_text(report(plan['title'],rows,date),encoding='utf8')
    for i,r in enumerate(rows,1):
        img=r.pop('image')
        if img:
            r['screenshot']=f'view-{i}.jpg'
            (out/r['screenshot']).write_bytes(base64.b64decode(img))
    (out/'results.json').write_text(json.dumps(dict(title=plan['title'],date=date,results=rows),
                                               indent=2,ensure_ascii=False),encoding='utf8')
    good=sum(r['passed'] for r in rows)
    print(f"{good}/{len(rows)} passed | {out/'report.html'}")
    return int(good!=len(rows))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def main():
    p=argparse.ArgumentParser(description=__doc__)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo',choices=['broken','fixed'])
    source.add_argument('--url')
    p.add_argument('--plan',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if bool(args.url)!=bool(args.plan):
        p.error('Use --url and --plan together.')
    target=args.out
    if args.demo:
        plan=json.loads((HOME/'examples/studio.json').read_text(encoding='utf-8-sig'))
        plan['title']+=' / '+args.demo.title()
        with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(HOME/'examples'))) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                return run(f'http://127.0.0.1:{server.server_port}/studio.html?{args.demo}',plan,target)
            finally:
                server.shutdown()
    return run(args.url,json.loads(args.plan.read_text(encoding='utf-8-sig')),target)


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,Error) as e:
        print('Check could not run:',e,file=sys.stderr)
        sys.exit(2)
