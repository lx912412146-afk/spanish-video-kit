"""“每日一读”单页（TikTok 竖屏版，第三批起）：按文章 JSON 和插图 SVG 排出一页（CSS 720×1280，输出 1.5 倍 = 1080×1920），
截出静态页 page_static.png；给了时间表时再截出逐句高亮页 page_hl_01.png…（第 1 句 = 标题）。

    python render_page_v.py <文章.json> <插图.svg> <输出目录> [<id>_timings.json]

由 1080×1512 的 render_page.py 改来，版式（标题栏、插图、右栏重点词汇、西语两段、中文译文两段、逐句高亮）不变，只改尺寸：
- 所有内容放在 TikTok 的安全区里（CSS px，× 1.5 是成品像素）：顶部 84 以下（避开顶部的“关注/推荐”栏），底部 996 以上
  （避开下方的账号名、文案和音乐条），右边距 80（避开右侧的点赞、评论、分享按钮），左边距 52。安全区外只有纸面，不放文字。
- 内容区比原来宽 11%。整页按倍数 U 放大（字号、插图、词汇栏、间距一起放大）：U 从 1.10 起每次减 0.02，取能放进安全区、
  西语两端对齐最大词间空白 ≤ 7.5×U 的最大一档；最小 0.96（字和原来 1080×1512 版差不多大）。
- 每一档 U 里西语正文的字号、字距照原来的办法挑：原来的范围（12.6—13.4 px、−0.15—+0.1 px）× U，离 13.1×U 最近的一组。
  所有档都达不到词间空白要求时，取放得下的档里空白最小的一组；最小一档也放不下就报错退出。
- 其余同 render_page.py：插图里没有 <text> 时叠西语标题；词汇一条放不下时释义整体换行；写出 layout.json。
"""
import html
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ART, SVG, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
TIM = Path(sys.argv[4]) if len(sys.argv) > 4 else None
a = json.loads(ART.read_text('utf-8'))
svg = SVG.read_text('utf-8')
OVERLAY = '<text' not in svg
W, H, SCALE = 720, 1280, 1.5
TOP, BOTTOM, LEFT, RIGHT = 84, 996, 52, 80
US = [1.10, 1.08, 1.06, 1.04, 1.02, 1.00, 0.98, 0.96]
FS0 = [13.1, 13.0, 13.2, 12.9, 13.3, 12.8, 13.4, 12.7, 12.6]
LS = [-0.05, 0.0, -0.1, 0.05, -0.15, 0.1]


def px(x):
    return f'{round(x, 2):g}px'


def geometry(U):
    aside, gap = 120 * U, 26 * U
    lw = W - LEFT - RIGHT - aside - gap
    return aside, gap, lw, lw * 0.65, lw / 384


def css(U):
    aside, gap, lw, ih, k = geometry(U)
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:#fffdf8}}
body{{font-family:"Helvetica Neue","PingFang SC",sans-serif;color:#222;-webkit-font-smoothing:antialiased}}
.page{{position:relative;width:{W}px;height:{H}px;padding:{TOP}px {RIGHT}px 0 {LEFT}px;
  background:radial-gradient(ellipse at 50% 40%,#fffefa 0%,#fffcf5 62%,#fbf7ee 100%)}}
header{{display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:{px(7 * U)};border-bottom:{px(3 * U)} solid #474747;
  box-shadow:0 1px 0 #d9d6cf}}
header .t{{font-size:{px(15 * U)};font-weight:700;letter-spacing:.1px;white-space:nowrap}}
header .t .tzh{{font-family:"PingFang SC",sans-serif;font-weight:600}}
header .t .bar{{font-weight:400;color:#555;margin:0 {px(5 * U)}}}
header .s{{font-family:"PingFang SC",sans-serif;font-size:{px(14 * U)};color:#333;letter-spacing:1px;white-space:nowrap}}
.body{{display:flex;gap:{px(gap)};margin-top:{px(20 * U)}}}
.left{{width:{px(lw)};flex:none}}
.ill{{position:relative;width:{px(lw)};height:{px(ih)}}}
.ill svg{{width:{px(lw)};height:{px(ih)};display:block}}
.ill .it{{position:absolute;left:{px(19.2 * k)};top:{px(20.64 * k)};font:{px(13.92 * k)} Georgia,"Times New Roman",serif;color:#55524c;white-space:nowrap}}
.es{{margin-top:{px(14 * U)};font-size:{px(13.1 * U)};letter-spacing:-0.05px;line-height:1.62;text-align:justify;hyphens:none;text-wrap:pretty}}
.es p{{text-indent:2em;margin-bottom:{px(8 * U)}}}
aside{{width:{px(aside)};flex:none;padding-top:{px(6 * U)}}}
aside .vh{{font-family:"PingFang SC",sans-serif;font-size:{px(12.5 * U)};color:#222;margin-bottom:{px(11 * U)}}}
aside .v{{font-size:{px(12.5 * U)};line-height:{px(18 * U)};margin-bottom:{px(11 * U)}}}
aside .v .w,aside .v .z{{white-space:nowrap}}
aside .v .z{{font-family:"PingFang SC",sans-serif;margin-left:{px(2.5 * U)}}}
.zh{{width:{px(lw)};margin-top:{px(26 * U)};font-family:"PingFang SC",sans-serif;font-size:{px(13 * U)};line-height:1.78;text-align:justify;text-wrap:pretty}}
.zh p{{text-indent:2em;margin-bottom:{px(8 * U)}}}
.sn{{border-radius:2px;-webkit-box-decoration-break:clone;box-decoration-break:clone;transition:none}}
.sn.cur{{background:linear-gradient(to bottom,transparent 8%,#ffe7a3 8%,#ffe7a3 94%,transparent 94%)}}
"""


def sent_spans(sents, key, k0):
    return ' '.join(f'<span class="sn" data-k="{k0 + i}">{html.escape(s[key])}</span>' for i, s in enumerate(sents))


k = 2
es_html, zh_html = '', ''
for para in a['paras']:
    es_html += f'<p>{sent_spans(para, "es", k)}</p>'
    zh_html += '<p>' + sent_spans(para, 'zh', k).replace('</span> <span', '</span><span') + '</p>'
    k += len(para)
NS = k - 1                                            # 句数（含标题）
vocab = ''.join(f'<div class="v"><span class="w">{html.escape(v[0])}</span> <span class="z">{html.escape(v[1])}</span></div>'
                for v in a['vocab'])
it = f'<div class="it">{html.escape(a["title_es"])}.</div>' if OVERLAY else ''


def page_html(U):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{css(U)}</style></head><body>
<div class="page">
 <header><div class="t"><span class="sn" data-k="1"><span class="es-t">{html.escape(a['title_es'])}</span><span class="bar">|</span><span class="tzh">{html.escape(a['title_zh'])}</span></span></div>
 <div class="s">{html.escape(a['slogan'])}</div></header>
 <div class="body">
  <div class="left">
   <div class="ill">{svg}{it}</div>
   <div class="es" lang="es">{es_html}</div>
  </div>
  <aside><div class="vh">重点词汇</div>{vocab}</aside>
 </div>
 <div class="zh" lang="zh">{zh_html}</div>
</div></body></html>"""


OUT.mkdir(parents=True, exist_ok=True)

GAPS_JS = """() => {
  const gaps = [];
  for (const p of document.querySelectorAll('.es p')) {
    const words = [];
    const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      const re = /\\S+/g; let m;
      while ((m = re.exec(n.data))) {
        const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
        const b = rg.getBoundingClientRect(); words.push([Math.round(b.top), b.left, b.right, m[0]]);
      }
    }
    const lines = {};
    for (const w of words) (lines[w[0]] = lines[w[0]] || []).push(w);
    const keys = Object.keys(lines).map(Number).sort((x, y) => x - y);
    keys.forEach((k, i) => { const ws = lines[k].sort((x, y) => x[1] - y[1]); let g = 0;
      for (let j = 1; j < ws.length; j++) g = Math.max(g, ws[j][1] - ws[j - 1][2]);
      gaps.push([i === keys.length - 1 ? 'last' : 'mid', Math.round(g * 10) / 10, ws.map(w => w[3]).join(' ')]); });
  }
  const mid = gaps.filter(g => g[0] === 'mid').map(g => g[1]);
  const bottom = Math.max(document.querySelector('.zh').getBoundingClientRect().bottom,
                          document.querySelector('aside').getBoundingClientRect().bottom);
  return {gaps, max_gap: mid.length ? Math.max(...mid) : 0, bottom};
}"""

LAYOUT_JS = """() => {
  const r = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
  const q = s => document.querySelector(s);
  const aside = q('aside').getBoundingClientRect();
  const vs = [...document.querySelectorAll('aside .v')];
  return {header: r(q('header')), ill: r(q('.ill')), es: r(q('.es')), aside: r(q('aside')), zh: r(q('.zh')),
          ill_title: q('.ill .it') ? r(q('.ill .it')) : null,
          header_gap: q('header .s').getBoundingClientRect().left - q('header .t').getBoundingClientRect().right,
          vocab: vs.map(r),
          vocab_wrapped: vs.filter(e => e.getBoundingClientRect().height > parseFloat(getComputedStyle(e).lineHeight) * 1.1).length,
          vocab_out: vs.filter(e => [...e.children].some(c => c.getBoundingClientRect().right > aside.right + 0.5)).length,
          overflow: [...document.querySelectorAll('header .t, header .s')].filter(e => e.scrollWidth > e.clientWidth + 0.5).length,
          fonts: [...new Set([...document.querySelectorAll('.es span, .zh span, aside span')].map(e => getComputedStyle(e).fontFamily))],
          sentences: [...document.querySelectorAll('.sn')].map(e => [e.dataset.k, e.getClientRects().length])};
}"""


def set_es(pg, fs, ls):
    pg.evaluate(f"() => {{ const e = document.querySelector('.es'); e.style.fontSize = '{fs}px'; e.style.letterSpacing = '{ls}px'; }}")


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=SCALE)
    tried = []                                    # (U, 字号, 字距, 最大词间空白, 底部)
    pick = None
    for U in US:
        pg.set_content(page_html(U))
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(200)
        cand = []
        for fs in [round(x * U, 2) for x in FS0]:
            for ls in LS:
                set_es(pg, fs, ls)
                m = pg.evaluate(GAPS_JS)
                cand.append((U, fs, ls, m['max_gap'], m['bottom']))
        tried += cand
        good = [t for t in cand if t[4] <= BOTTOM and t[3] <= 7.5 * U]
        if good:
            pick = min(good, key=lambda t: abs(t[1] - 13.1 * U) * 10 + abs(t[2] + 0.05) * 4)
            break
    if pick is None:
        fit = [t for t in tried if t[4] <= BOTTOM]
        if not fit:
            b.close()
            sys.exit(f'放不下：U={US[-1]}、字号 {round(FS0[-1] * US[-1], 2)} px 时底部仍到 {min(t[4] for t in tried):.0f} px（要 ≤ {BOTTOM}）')
        pick = min(fit, key=lambda t: (t[3], -t[0], abs(t[1] - 13.1 * t[0])))
    U, fs, ls = pick[0], pick[1], pick[2]
    page = page_html(U)
    old_es = f'font-size:{px(13.1 * U)};letter-spacing:-0.05px;line-height:1.62;text-align:justify'
    assert page.count(old_es) == 1
    page_final = page.replace(old_es, f'font-size:{fs}px;letter-spacing:{ls}px;line-height:1.62;text-align:justify')
    (OUT / 'page.html').write_text(page_final, 'utf-8')
    pg.set_content(page_final)
    pg.evaluate('document.fonts.ready')
    pg.wait_for_timeout(400)
    m = pg.evaluate(GAPS_JS)
    lay = pg.evaluate(LAYOUT_JS)
    lay.update(safe=[LEFT, TOP, W - RIGHT, BOTTOM], u=U, es_gaps=m['gaps'], es_max_gap=m['max_gap'], es_font=[fs, ls],
               gap_limit=round(7.5 * U, 3), scroll=pg.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]'))
    (OUT / 'layout.json').write_text(json.dumps(lay, ensure_ascii=False, indent=1), 'utf-8')
    pg.screenshot(path=str(OUT / 'page_static.png'))
    if TIM:
        for kk in range(1, NS + 1):
            pg.evaluate(f"""() => {{ document.querySelectorAll('.sn').forEach(e => e.classList.toggle('cur', e.dataset.k === '{kk}')); }}""")
            pg.wait_for_timeout(60)
            pg.screenshot(path=str(OUT / f'page_hl_{kk:02d}.png'))
    b.close()
print(f"静态页 {OUT / 'page_static.png'}；句数（含标题）{NS}；放大 {U}；西语 {fs} px 字距 {ls} px，最大词间空白 {lay['es_max_gap']} px"
      f"（上限 {7.5 * U:.2f}），底部 {max(lay['zh'][3], lay['aside'][3]):.0f} px（≤ {BOTTOM}），标题栏留空 {lay['header_gap']:.0f} px，"
      f"词汇换行 {lay['vocab_wrapped']} 条、越界 {lay['vocab_out']} 条")
