"""HSK1 中文阅读每日一读（TikTok 竖屏 1080×1920）单页：按文章 JSON 和插图 SVG 排出一页（CSS 720×1280，输出 1.5 倍），
截出静态页 page_static.png；给了时间表时再截出逐句高亮页 page_hl_01.png…（第 1 句 = 标题）。

    python render_page_hsk.py <文章.json> <插图.svg> <输出目录> [<id>_timings.json]

版式照西语每日一读（render_page_v.py，TikTok 竖屏版）：
- 标题栏：中文标题（每个字上方注拼音）| 西语标题，右边 “Lectura diaria · HSK 1”；
- 左栏：插图（左上角叠中文标题，Noto Serif SC），下面是中文课文，每个字上方注拼音（照文章 JSON 的 ruby，就是原视频用的注音）；
- 右栏：重点词汇（照文章 JSON 每句的 w，按出现先后）：汉字＋拼音，下一行西语释义；
- 左栏课文下面：西语翻译（照文章 JSON 每句的 es）。
- 朗读到哪句，中文原句（连拼音）和它的西语翻译一起标浅黄；读标题时标题栏的标题标浅黄。
- 安全区同 render_page_v.py：顶部 84、底部 996、左 52、右 80（CSS px）。整页按倍数 U 放大，从 1.28 起每次减 0.04，
  取能放进安全区的最大一档；标题太长时只把标题栏缩小一两档，保证标题和右边的 Lectura diaria 之间留空 ≥ 12 px。
- 课文左对齐（字距均匀；两端对齐在大字号、带拼音时会把一行拉得很散）。标点不出现在行首（句末标点和前一个字连在一起、前引号和后一个字连在一起）。
写出 layout.json（各区块位置、每句的行框、标点行首检查、拼音越界检查、所用字体）。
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
FONTS = (Path(__file__).resolve().parents[3] / '四级' / 'tools' / 'fonts' / 'fonts.css').as_uri()  # 工具包根目录/四级/tools/fonts
W, H, SCALE = 720, 1280, 1.5
TOP, BOTTOM, LEFT, RIGHT = 84, 996, 52, 80
US = [1.28, 1.24, 1.20, 1.16, 1.12, 1.08, 1.04, 1.00, 0.96]
SLOGAN = 'Lectura diaria · HSK 1'
CLOSE = set('，。！？、；：”’）》')
OPEN = set('“‘（《')


def px(x):
    return f'{round(x, 2):g}px'


def css(U, UH):
    aside, gap = 150 * U, 24 * U
    lw = W - LEFT - RIGHT - aside - gap
    ih, k = lw * 0.65, lw / 384
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:#fffdf8}}
body{{font-family:"Helvetica Neue","PingFang SC",sans-serif;color:#222;-webkit-font-smoothing:antialiased}}
.page{{position:relative;width:{W}px;height:{H}px;padding:{TOP}px {RIGHT}px 0 {LEFT}px;
  background:radial-gradient(ellipse at 50% 40%,#fffefa 0%,#fffcf5 62%,#fbf7ee 100%)}}
ruby{{ruby-position:over}}
rt{{font-family:"Helvetica Neue",sans-serif;font-weight:400;letter-spacing:0;color:#6d675e}}
.wd{{display:inline-block;white-space:nowrap;text-indent:0}}
header{{display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:{px(7 * U)};border-bottom:{px(3 * U)} solid #474747;
  box-shadow:0 1px 0 #d9d6cf}}
header .t{{font-size:{px(17 * UH)};font-weight:700;white-space:nowrap;line-height:1.2}}
header .t .tzh{{font-family:"PingFang SC",sans-serif;font-weight:600;letter-spacing:{px(1 * UH)}}}
header .t .tzh rt{{font-size:{px(8.5 * UH)};font-weight:500}}
header .t .bar{{font-weight:400;color:#555;margin:0 {px(6 * UH)}}}
header .t .tes{{font-weight:700}}
header .s{{font-size:{px(13.5 * UH)};color:#333;letter-spacing:.3px;white-space:nowrap}}
.body{{display:flex;gap:{px(gap)};margin-top:{px(20 * U)}}}
.left{{width:{px(lw)};flex:none}}
.ill{{position:relative;width:{px(lw)};height:{px(ih)}}}
.ill svg{{width:{px(lw)};height:{px(ih)};display:block}}
.ill .it{{position:absolute;left:{px(19.2 * k)};top:{px(18.2 * k)};font:500 {px(14.4 * k)} 'Noto Serif SC',serif;letter-spacing:{px(0.96 * k)};color:#55524c;white-space:nowrap}}
.zh{{margin-top:{px(18 * U)};font-family:"PingFang SC",sans-serif;font-size:{px(23 * U)};line-height:2.3;text-align:left;letter-spacing:{px(1 * U)}}}
.zh rt{{font-size:{px(10 * U)};padding:0 .12em}}
.zh p{{text-indent:2em}}
aside{{width:{px(aside)};flex:none;padding-top:{px(4 * U)}}}
aside .vh{{font-size:{px(13 * U)};color:#222;margin-bottom:{px(12 * U)};letter-spacing:.3px}}
aside .v{{margin-bottom:{px(10 * U)}}}
aside .v .h{{font-family:"PingFang SC",sans-serif;font-weight:600;font-size:{px(16 * U)};letter-spacing:{px(1 * U)};white-space:nowrap}}
aside .v .p{{font-size:{px(13 * U)};color:#6d675e;margin-left:{px(5 * U)};white-space:nowrap}}
aside .v .g{{display:block;font-size:{px(12.5 * U)};line-height:1.3;color:#333;margin-top:{px(1 * U)}}}
.tr{{margin-top:{px(16 * U)};font-size:{px(14.5 * U)};line-height:1.62;text-align:left;text-wrap:pretty;hyphens:none}}
.tr p{{text-indent:2em}}
.sn{{border-radius:2px;-webkit-box-decoration-break:clone;box-decoration-break:clone;transition:none}}
.zh .sn{{padding:{px(10 * U)} 0 {px(1 * U)}}}
header .sn{{padding:{px(8 * UH)} 0 0}}
.sn.cur{{background:linear-gradient(to bottom,transparent 4%,#ffe7a3 4%,#ffe7a3 96%,transparent 96%)}}
"""


def word_groups(pairs, py):
    """按这句拼音（py，词与词之间有空格）把逐字注音分成词：连续几个字的拼音连起来等于一个拼音词，就是一个词。
    对不上时返回 None（退回逐字排）。"""
    import re
    import unicodedata

    def norm(t):
        return unicodedata.normalize('NFC', t).lower().replace("'", '').replace('’', '')
    words = [norm(w) for w in re.findall(r"[^\s,.!?;:，。！？、；：“”\"()（）]+", py)]
    groups, i = [], 0
    chars = [(ch, p) for ch, p in pairs]
    for w in words:
        if i < len(chars) and not chars[i][1]:
            return None
        acc, j = '', i
        while j < len(chars) and chars[j][1] and len(acc) < len(w):
            acc += norm(chars[j][1])
            j += 1
        if acc != w:
            return None
        groups.append((i, j))
        while j < len(chars) and not chars[j][1]:          # 词后面的标点
            j += 1
        i = j
    return groups if i == len(chars) else None


def ruby_html(pairs, py=None):
    """[(字, 拼音)…] → ruby，标点不注音。给了这句的拼音（py）时，一个词（连同后面的标点）放进一个 inline-block，
    词不会被拆到两行（初学者看着拼音读，公园、中文这样的词断开不好读）；词与词之间照常换行。
    句末标点、后引号跟在词后面不会出现在行首；前引号放进后一个词。排完再由 MEASURE_JS 逐行检查。
    （试过把“字＋标点”包在 white-space:nowrap 的 span 里，Chromium 在这种 span 后面不肯断行，整句会提前折到下一行；inline-block 没有这个问题。）"""
    def piece(ch, p):
        return f'<ruby>{html.escape(ch)}<rt>{html.escape(p)}</rt></ruby>' if p else html.escape(ch)
    groups = word_groups(pairs, py) if py else None
    if groups is None:
        return ''.join(piece(ch, p) for ch, p in pairs), False
    out, k = [], 0
    lead = ''
    for gi, (i, j) in enumerate(groups):
        end = groups[gi + 1][0] if gi + 1 < len(groups) else len(pairs)
        body = ''.join(piece(ch, p) for ch, p in pairs[i:end])
        tail_open = ''
        # 词后标点里如果有前引号（“），留给下一个词
        seg = pairs[j:end]
        if seg and seg[-1][0] in OPEN:
            body = ''.join(piece(ch, p) for ch, p in pairs[i:end - 1])
            tail_open = piece(*pairs[end - 1])
        out.append(f'<span class="wd">{lead}{body}</span>')
        lead = tail_open
    pre = ''.join(piece(ch, p) for ch, p in pairs[:groups[0][0]])
    return pre + ''.join(out), True


sents = a['sents']
zh_parts = [ruby_html(s['ruby'], s['py']) for s in sents]
WORDS_OK = [ok for _, ok in zh_parts]
zh_html = ''.join(f'<span class="sn" data-k="{k}">{h}</span>' for k, (h, _) in enumerate(zh_parts, 2))
tr_html = ' '.join(f'<span class="sn" data-k="{k}">{html.escape(s["es"])}</span>' for k, s in enumerate(sents, 2))
NS = len(sents) + 1
vocab = []
for s in sents:
    for w in s['w']:
        vocab.append(w)
vocab_html = ''.join(f'<div class="v"><span class="h">{html.escape(w["h"])}</span><span class="p">{html.escape(w["py"])}</span>'
                     f'<span class="g">{html.escape(w["es"])}</span></div>' for w in vocab)
title_ruby = ruby_html(a['title_ruby'])[0]


def page_html(U, UH):
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}"><style>{css(U, UH)}</style></head><body>
<div class="page">
 <header><div class="t"><span class="sn" data-k="1"><span class="tzh" lang="zh-CN">{title_ruby}</span><span class="bar">|</span><span class="tes" lang="es">{html.escape(a['title_es'])}</span></span></div>
 <div class="s" lang="es">{html.escape(SLOGAN)}</div></header>
 <div class="body">
  <div class="left">
   <div class="ill">{svg}<div class="it">{html.escape(a['title_zh'])}</div></div>
   <div class="zh" lang="zh-CN"><p>{zh_html}</p></div>
   <div class="tr" lang="es"><p>{tr_html}</p></div>
  </div>
  <aside><div class="vh" lang="es">Vocabulario</div>{vocab_html}</aside>
 </div>
</div></body></html>"""


OUT.mkdir(parents=True, exist_ok=True)

MEASURE_JS = """() => {
  const r = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
  const q = s => document.querySelector(s);
  const aside = q('aside').getBoundingClientRect();
  const vs = [...document.querySelectorAll('aside .v')];
  // 行首标点：.zh 里每个汉字/标点按位置分行，看每行第一个字符是不是句末标点
  const zh = q('.zh p');
  const chars = [];
  const walker = document.createTreeWalker(zh, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement.closest('rt') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
  let n;
  while ((n = walker.nextNode())) {
    for (let i = 0; i < n.data.length; i++) {
      const rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1);
      const b = rg.getBoundingClientRect(); if (b.width > 0) chars.push([Math.round(b.top), b.left, n.data[i]]);
    }
  }
  const lines = {};
  for (const c of chars) (lines[c[0]] = lines[c[0]] || []).push(c);
  const tops = Object.keys(lines).map(Number).sort((x, y) => x - y);
  const line_starts = tops.map(t => lines[t].sort((x, y) => x[1] - y[1])[0][2]);
  const rts = [...document.querySelectorAll('rt')];
  const rt_over = rts.filter(e => { const b = e.getBoundingClientRect(); return b.right > q('.page').getBoundingClientRect().right - 80 + 0.5; }).length;
  const bottom = Math.max(q('.tr').getBoundingClientRect().bottom, aside.bottom);
  return {header: r(q('header')), header_t: r(q('header .t')), header_s: r(q('header .s')), ill: r(q('.ill')), ill_title: r(q('.ill .it')),
          zh: r(q('.zh')), aside: r(q('aside')), tr: r(q('.tr')), bottom,
          header_gap: q('header .s').getBoundingClientRect().left - q('header .t').getBoundingClientRect().right,
          vocab: vs.map(r),
          vocab_out: vs.filter(e => [...e.querySelectorAll('span')].some(c => c.getBoundingClientRect().right > aside.right + 0.5)).length,
          vocab_gloss_lines: vs.map(e => Math.round(e.querySelector('.g').getBoundingClientRect().height / parseFloat(getComputedStyle(e.querySelector('.g')).lineHeight))),
          zh_lines: tops.length, line_starts, rt_over,
          fonts: [...new Set([...document.querySelectorAll('.zh ruby, rt, aside span, .tr span, header span, .ill .it')].map(e => getComputedStyle(e).fontFamily))],
          font_errors: [...document.fonts].filter(f => f.status === 'error').map(f => f.family),
          sentences: [...document.querySelectorAll('.sn')].map(e => [e.dataset.k, e.getClientRects().length])};
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=SCALE)
    lay = None
    for U in US:
        for UH in [x for x in US if x <= U]:            # 标题太长时只缩小标题栏
            pg.set_content(page_html(U, UH))
            pg.evaluate('document.fonts.ready')
            pg.wait_for_timeout(300)
            m = pg.evaluate(MEASURE_JS)
            if m['header_gap'] >= 12:
                break
        if m['bottom'] <= BOTTOM and m['header_gap'] >= 12:
            lay = m
            break
    if lay is None:
        b.close()
        sys.exit(f'放不下：U={US[-1]} 时底部到 {m["bottom"]:.0f} px（要 ≤ {BOTTOM}），标题栏留空 {m["header_gap"]:.0f} px')
    (OUT / 'page.html').write_text(page_html(U, UH), 'utf-8')
    lay.update(safe=[LEFT, TOP, W - RIGHT, BOTTOM], u=U, u_header=UH, words_grouped=WORDS_OK, n_vocab=len(vocab),
               scroll=pg.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]'))
    (OUT / 'layout.json').write_text(json.dumps(lay, ensure_ascii=False, indent=1), 'utf-8')
    pg.screenshot(path=str(OUT / 'page_static.png'))
    if TIM:
        for kk in range(1, NS + 1):
            pg.evaluate(f"""() => {{ document.querySelectorAll('.sn').forEach(e => e.classList.toggle('cur', e.dataset.k === '{kk}')); }}""")
            pg.wait_for_timeout(60)
            pg.screenshot(path=str(OUT / f'page_hl_{kk:02d}.png'))
    b.close()
bad_start = [c for c in lay['line_starts'] if c in CLOSE]
print(f"静态页 {OUT / 'page_static.png'}；句数（含标题）{NS}；放大 {U}（标题栏 {UH}）；课文 {lay['zh_lines']} 行，行首标点 {len(bad_start)} 处；"
      f"底部 {lay['bottom']:.0f} px（≤ {BOTTOM}），标题栏留空 {lay['header_gap']:.0f} px，词汇 {len(vocab)} 条、越界 {lay['vocab_out']} 条；"
      f"字体加载失败 {lay['font_errors']}；按词排的句子 {sum(WORDS_OK)}/{len(WORDS_OK)}")
