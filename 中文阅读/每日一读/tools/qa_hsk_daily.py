"""HSK1 中文阅读每日一读（TikTok 竖屏）成品核查，照西语每日一读的 qa_daily.py：

1. 规格：H.264 1080×1920、24 帧/秒、yuv420p，AAC 48 kHz；视频和音频时长相差不超过 1 帧，和朗读 MP3 相差不超过 1 帧；总时长 12—30 秒。
2. 声音：整体响度 −16±0.7 LUFS、峰值 ≤ −1 dBFS；从 MP4 音轨逐句（第 1 句是标题）切出，用 SenseVoice 识别，
   去掉标点后逐字和原文比（同音的 的/得/地、在/再、他/她/它 当作相同，同朗读程序），换四种切点取最好的，必须 0 处出入。
3. 画面：每一段取中间一帧，和全部源图（静态页＋各句高亮页）逐对比较（同 qa_daily.py）；每句从开口到读完都高亮这一句。
4. 版面（layout.json）：页面不滚动；所有区块在 TikTok 安全区里；插图、课文、译文、词汇栏互不重叠；行首没有标点；
   拼音不越界；词汇栏每条都在栏内；字体都加载成功；每句都按词排（词不拆到两行）；标题栏左右留空 ≥ 12 px；插图上的标题在插图内。
5. 内容：朗读文字＝标题＋课文逐句一致；词汇的汉字都在标题或课文里；中文没有半角标点；每句都有西语翻译。

    python qa_hsk_daily.py <文章.json> <朗读目录> <高亮版.mp4> <页面目录> <SenseVoice 模型目录>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ART, AUD, MP4, PAGE, ASRD = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
a = json.loads(ART.read_text('utf-8'))
pid = a['id']
T = json.loads((AUD / f'{pid}_timings.json').read_text('utf-8'))
MP3 = AUD / f'{pid}.mp3'
FPS, W, H = 24, 1080, 1920
SAME = {'得': '的', '地': '的', '再': '在', '她': '他', '它': '他'}
CLOSE = set('，。！？、；：”’）》」』…—')
errs, notes = [], []


def han(t):
    return ''.join(SAME.get(c, c) for c in t if '一' <= c <= '鿿')


def ok(cond, msg):
    (notes if cond else errs).append(('✓ ' if cond else '✗ ') + msg)


def probe(f):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(f)],
                                  capture_output=True, text=True, check=True).stdout)
    return r


r = probe(MP4)
v = next(s for s in r['streams'] if s['codec_type'] == 'video')
au = next(s for s in r['streams'] if s['codec_type'] == 'audio')
vd, ad = float(v['duration']), float(au['duration'])
ok(v['codec_name'] == 'h264' and (v['width'], v['height']) == (W, H) and v['r_frame_rate'] == '24/1'
   and v['pix_fmt'] == 'yuv420p' and au['codec_name'] == 'aac' and au['sample_rate'] == '48000',
   f"{MP4.name}：{v['codec_name']} {v['width']}×{v['height']} {v['r_frame_rate']} {v['pix_fmt']}，{au['codec_name']} {au['sample_rate']} Hz")
md = float(probe(MP3)['format']['duration'])
ok(abs(vd - ad) <= 1 / FPS + 0.03 and abs(vd - md) <= 1 / FPS + 0.05,
   f'视频 {vd:.3f} 秒，音频 {ad:.3f} 秒，朗读 MP3 {md:.3f} 秒，帧数 {v.get("nb_frames")}')
DUR = vd
ok(12 <= DUR <= 30, f'总时长 {DUR:.1f} 秒（12—30）')

x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(MP4), '-vn', '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'],
                                 capture_output=True, check=True).stdout, np.float32)
import pyloudnorm as pyln  # noqa: E402
il = pyln.Meter(48000).integrated_loudness(x.astype(np.float64))
pk = 20 * np.log10(np.abs(x).max())
ok(abs(il + 16) <= 0.7 and pk <= -1.0, f'MP4 音轨整体响度 {il:.2f} LUFS，峰值 {pk:.2f} dBFS')

# ---- 逐句识别（SenseVoice，设置同 中文阅读/tools/make_audio.py）
import sherpa_onnx  # noqa: E402
import soxr  # noqa: E402
d = ASRD if (ASRD / 'model.int8.onnx').exists() else next(p for p in ASRD.iterdir() if p.is_dir() and 'sense-voice' in p.name)
rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(d / 'model.int8.onnx'), tokens=str(d / 'tokens.txt'),
                                                     language='zh', use_itn=False, num_threads=4)


def hear(seg):
    st = rec.create_stream()
    st.accept_waveform(16000, soxr.resample(seg, 48000, 16000).astype(np.float32))
    rec.decode_stream(st)
    return st.result.text.strip()


SR = 48000
asr_bad = []
for s in T['sentences']:
    best = None
    for pre, post in ((0.15, 0.25), (0.3, 0.4), (0.05, 0.15), (0.4, 0.6)):
        h = hear(x[max(0, int((s['start'] - pre) * SR)):int((s['end'] + post) * SR)])
        good = han(h) == han(s['read'])
        if best is None or good:
            best = (good, h)
        if good:
            break
    if not best[0]:
        asr_bad.append(s['k'])
    print(f"{'✓' if best[0] else '✗'} {s['k']:2d} {s['read']}\n     识别：{best[1]}")
ok(not asr_bad, f"逐句识别：{len(T['sentences'])} 句，{len(asr_bad)} 句有出入" + (f'（第 {asr_bad} 句，第 1 句是标题）' if asr_bad else ''))


# ---- 画面
def frame_at(t):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(MP4), '-frames:v', '1',
                                         '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout,
                         np.uint8).reshape(H, W, 3).astype(np.int16)


def img(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                        capture_output=True, check=True).stdout, np.uint8).reshape(H, W, 3).astype(np.int16)


srcs = {p.name: img(p) for p in sorted(PAGE.glob('page_*.png'))}
plan = json.loads(MP4.with_suffix('.plan.json').read_text('utf-8'))
DIFF = {}


def pair_ok(fr, exp):
    worst = (0.0, '')
    for n, im in srcs.items():
        if n == exp:
            continue
        if (exp, n) not in DIFF:
            DIFF[(exp, n)] = np.abs(srcs[exp] - im).max(axis=2) > 12
        m = DIFF[(exp, n)]
        de, dc = float(np.abs(fr - srcs[exp])[m].mean()), float(np.abs(fr - im)[m].mean())
        worst = max(worst, (de / dc, n))
    return worst[0] < 0.35, worst


fr_bad = 0
for seg in plan:
    t = (seg['from_frame'] + seg['to_frame']) / 2 / FPS
    fr = frame_at(t)
    good, (ratio, who) = pair_ok(fr, seg['img'])
    whole = float(np.abs(fr - srcs[seg['img']]).mean())
    good = good and whole < 2.5
    fr_bad += not good
    print(f"{'✓' if good else '✗'} {t:6.2f} 秒 应为 {seg['img']}：最接近混淆的是 {who}（差值比 {ratio:.2f}，要求 < 0.35）；整页差 {whole:.2f}")
ok(fr_bad == 0, f'画面：{len(plan)} 段，{fr_bad} 处不对')
miss = []
for s in T['sentences']:
    for f0 in (int(s['start'] * FPS) + 1, int(s['end'] * FPS) - 1):
        seg = next(g for g in plan if g['from_frame'] <= f0 < g['to_frame'])
        if seg['img'] != f"page_hl_{s['k']:02d}.png":
            miss.append(s['k'])
ok(not miss, f'每句从开口到读完都高亮这一句（{len(T["sentences"])} 句，第 1 句是标题）' + (f'：不对的 {sorted(set(miss))}' if miss else ''))
ok(len(srcs) == len(T['sentences']) + 1, f'源图 {len(srcs)} 张＝静态页＋{len(T["sentences"])} 张高亮页')

# ---- 版面
L = json.loads((PAGE / 'layout.json').read_text('utf-8'))
ok(L['scroll'] == [720, 1280], f"页面不滚动（scroll {L['scroll']}）")
sl, st_, sr, sb = L['safe']
boxes = {k: L[k] for k in ('header', 'ill', 'zh', 'tr', 'aside')}
boxes.update({f'词汇{i + 1}': b for i, b in enumerate(L['vocab'])})
out = [k for k, (x0, y0, x1, y1) in boxes.items() if x0 < sl - 0.5 or y0 < st_ - 0.5 or x1 > sr + 0.5 or y1 > sb + 0.5]
ok(not out, f"全部区块在 TikTok 安全区 {L['safe']} 内（最下 {L['bottom']:.0f} px，放大 {L['u']}，标题栏 {L['u_header']}）"
   + (f'：超出的 {out}' if out else ''))
ok(L['header'][3] <= L['ill'][1] and L['ill'][3] < L['zh'][1] and L['zh'][3] < L['tr'][1]
   and L['aside'][0] > max(L['ill'][2], L['zh'][2], L['tr'][2]), '标题栏、插图、课文、译文、词汇栏互不重叠')
bad_start = [c for c in L['line_starts'] if c in CLOSE]
ok(not bad_start, f"课文 {L['zh_lines']} 行，行首标点：{bad_start or '无'}")
ok(L['rt_over'] == 0, f"拼音越界 {L['rt_over']} 处")
ok(L['vocab_out'] == 0, f"词汇 {L['n_vocab']} 条，越出词汇栏的 {L['vocab_out']} 条")
ok(not L['font_errors'] and any('PingFang SC' in f for f in L['fonts']) and any('Noto Serif SC' in f for f in L['fonts']),
   f"字体：{L['fonts']}，加载失败 {L['font_errors'] or '无'}")
ok(all(L['words_grouped']), f"按词排的句子 {sum(L['words_grouped'])}/{len(L['words_grouped'])}（词不拆到两行）")
ok(L['header_gap'] >= 12, f"标题栏左右留空 {L['header_gap']:.0f} px")
ok(L['ill_title'][2] <= L['ill'][2] - 10, f"插图上的标题在插图内（右端 {L['ill_title'][2]:.0f}，插图右端 {L['ill'][2]:.0f}）")

# ---- 内容
title = a['title_zh'] + ('？' if a['title_es'].startswith('¿') else '。')
read = [s['read'] for s in T['sentences']]
ok(read == [title] + [s['zh'] for s in a['sents']], '朗读文字＝标题＋课文（逐句一致）')
text = a['title_zh'] + ''.join(s['zh'] for s in a['sents'])
heads = re.findall(r'<span class="h">([^<]+)</span>', (PAGE / 'page.html').read_text('utf-8'))
miss_v = [h for h in heads if h not in text]
ok(len(heads) == L['n_vocab'] and not miss_v, f"词汇 {len(heads)} 条，标题和课文里找不到的：{miss_v or '无'}")
half = re.findall(r'[A-Za-z0-9,.;:!?()"\']', text)
ok(not half, f'中文半角字符：{half or "无"}')
ok(all(s.get('es', '').strip() for s in a['sents']) and a['title_es'].strip(), '每句和标题都有西语翻译')

print('\n'.join(notes + errs))
print('全部通过' if not errs else f'{len(errs)} 项不通过')
sys.exit(1 if errs else 0)
