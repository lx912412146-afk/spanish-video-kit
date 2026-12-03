"""HSK1 每日一读（TikTok 竖屏版）的朗读：先读标题，再逐句读课文，语速和原来的 HSK1 中文阅读视频一样。

    cd <工具包根目录> && python make_hsk_daily_audio.py <工具包根目录> <文章.json> <原音频目录> <输出目录> <SenseVoice 模型目录>

- 声音、语速沿用原来那篇的设置（原音频目录里 <id>_timings.json 的 voice_cfg：Qwen3 克隆 ref_zh.wav，0.75 倍，
  个别篇 0.73—0.76 倍）。用户要求“语速不用变”，所以先用原来这篇的语速；核查不过时才按原程序的语速梯度换相差 0.01—0.02 倍的语速。
- 每段先用原来通过核对的那个种子合成（<id>_识别核对.json 的 seed），同一台机器上同样的输入结果逐位相同，所以课文朗读和原视频一样；
  标题是新加的一段（标题后加。，西语标题是问句的加？），用默认种子，识别不对再换种子。
- 时间安排按西语每日一读：片头 0.5 秒，标题和每句之间 1.0 秒，结尾 1.2 秒；核查不过时先在原语速下依次试句间 0.9、0.8 秒、
  换标题的种子（最多再试 3 个），都不行才换语速；
  句中停顿同原来（，、；： 0.35 秒，句中的 ！？。 0.5 秒）。
- 核对：每段用 SenseVoice 识别，去掉标点后逐字和原文比；同音的 的/得/地、在/再、他/她/它 当作相同
  （原来的程序按带声调拼音比，这几组同音字在原来的核对记录里出现过，其余都要逐字一致，比原来严）。
  成品 MP3 每句（含标题）再切出来识别一遍。响度、电磁音核查用西语工具包的 verify（和原来一样）。
输出：<输出目录>/<id>.mp3、<id>_timings.json（第 1 句是标题）、<id>_识别核对.json。合成缓存在 <输出目录>/_合成缓存/。
"""
import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np

SAME = {'得': '的', '地': '的', '再': '在', '她': '他', '它': '他'}
PAUSES = (1.0, 0.9, 0.8)


def han(t):
    return ''.join(SAME.get(c, c) for c in t if '一' <= c <= '鿿')


def main():
    ap = argparse.ArgumentParser()
    for x in ('kit', 'article', 'prev', 'out', 'asr'):
        ap.add_argument(x)
    a = ap.parse_args()
    kit, prev, out = Path(a.kit).resolve(), Path(a.prev), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(kit / '西班牙语' / 'tools'))
    import c4
    MA = c4.load('es_make_audio', '西班牙语/tools/make_audio.py')
    H = c4.load('hsk_make_audio', '中文阅读/tools/make_audio.py')
    MA.CACHE = out / '_合成缓存'
    G, SR = MA.G, MA.SR
    p = json.loads(Path(a.article).read_text('utf-8'))
    pid = p['id']
    old = json.loads((prev / f'{pid}_timings.json').read_text('utf-8'))
    oldchk = json.loads((prev / f'{pid}_识别核对.json').read_text('utf-8'))

    cfg = dict(old['voice_cfg'])
    cfg['ref_audio'] = str(kit / cfg['ref_audio'])
    cfg.update(lead_in=0.5, tail=1.2)
    MA.chain(cfg)
    tempo0 = cfg['tempo']
    tempos = [tempo0] + [t for t in H.TEMPO_LADDER if t != tempo0]
    old_seed = {r['text']: r['seed'] for r in oldchk}
    old_asr = {r['text']: r['asr'] for r in oldchk}
    old_len = {}
    for s in old['sentences']:
        for txt, (t0, t1) in zip(s['segments'], s['parts']):
            old_len[txt] = round(t1 - t0, 3)

    title = p['title_zh'] + ('？' if p['title_es'].startswith('¿') else '。')
    plan = [(1, title, H.segments(title))] + [(k + 1, s['zh'], H.segments(s['zh'])) for k, s in enumerate(p['sents'], 1)]
    texts = list(dict.fromkeys(t for *_, segs in plan for t, _ in segs))
    seed_of = {t: old_seed.get(t, cfg['seed']) for t in texts}
    raw = {}
    for seed in sorted(set(seed_of.values())):
        grp = [t for t in texts if seed_of[t] == seed]
        for t, res in zip(grp, MA.Worker(dict(cfg, seed=seed)).synth_all(grp)):
            raw[t] = res

    import soxr
    asr = H.ASR(a.asr)

    def hear(x, sr):
        st = asr.rec.create_stream()
        st.accept_waveform(16000, soxr.resample(x, sr, 16000).astype(np.float32))
        asr.rec.decode_stream(st)
        return st.result.text.strip()

    hyp = {t: hear(*raw[t]) for t in texts}
    for seed in H.SEEDS:
        bad = [t for t in texts if han(hyp[t]) != han(t) and seed != seed_of[t]]
        if not bad:
            break
        for t, res in zip(bad, MA.Worker(dict(cfg, seed=seed)).synth_all(bad)):
            h = hear(*res)
            print(f'  种子 {seed}：{t} → {h}', flush=True)
            if han(h) == han(t):
                raw[t], hyp[t], seed_of[t] = res, h, seed
    rows = [{'text': t, 'ok': han(hyp[t]) == han(t), 'asr': hyp[t], 'seed': seed_of[t],
             'same_seed_as_before': t in old_seed and seed_of[t] == old_seed[t],
             'asr_same_as_before': old_asr.get(t) == hyp[t] if t in old_asr else None} for t in texts]
    left = [r for r in rows if not r['ok']]
    print(f'识别核对：{len(texts)} 段，' + ('全部一致' if not left else f'仍有出入 {len(left)} 段：' + '；'.join(f"{r['text']}→{r['asr']}" for r in left)), flush=True)
    if left:
        (out / f'{pid}_识别核对.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), 'utf-8')
        raise SystemExit('识别核对未通过，未输出音频')

    def assemble(tempo, pause, over=None):
        over = over or {}
        pieces = [np.zeros(int(round(cfg['lead_in'] * SR)), np.float32)]
        t = len(pieces[0]) / SR
        items = []
        for n, (k, text, segs) in enumerate(plan):
            st, parts = t, []
            for txt, cp in segs:
                a0, sr = over[txt][0] if txt in over else raw[txt]
                seg = G.fade(G.level(G.trim(MA.to_sr(MA.tempo_pitch(a0, sr, tempo, 0), sr))))
                parts.append([round(t, 3), round(t + len(seg) / SR, 3)])
                pieces.append(seg)
                t += len(seg) / SR
                if cp:
                    pieces.append(np.zeros(int(round(cp * SR)), np.float32))
                    t += cp
            items.append({'k': k, 'para': 0 if k == 1 else 1, 'start': round(st, 3), 'end': round(t, 3), 'parts': parts,
                          'segments': [x for x, _ in segs], 'text': text, 'read': text})
            g = cfg['tail'] if n == len(plan) - 1 else pause
            pieces.append(np.zeros(int(round(g * SR)), np.float32))
            t += g
        a48 = G.master(np.concatenate(pieces), cfg.get('lufs', -16.0))
        mp3 = G.encode_mp3(a48, kbps=cfg.get('kbps', 128))
        lrep, errs = MA.verify(mp3, items, cfg.get('lufs', -16.0))
        import soundfile as sf
        fin, fsr = sf.read(io.BytesIO(mp3), dtype='float32')
        fin = fin if fin.ndim == 1 else fin.mean(1)
        for it in items:
            h = hear(fin[int(it['start'] * fsr):int(it['end'] * fsr)], fsr)
            it['asr_final'] = h
            if han(h) != han(it['text']):
                errs.append(f"成品识别：第 {it['k']} 句「{it['text']}」→「{h}」")
        return a48, mp3, items, lrep, errs

    # 用户要求语速不变：先在原语速下换句间停顿、换标题的种子（标题是唯一新合成的一段），都不行才按语速梯度换语速
    tsegs = [t for t, _ in plan[0][2] if t not in old_seed]
    variants = [{}]
    asked = []

    def more_variants():
        if asked:
            return
        asked.append(1)
        used = {seed_of[t] for t in tsegs} | {s for v in variants for (_, s) in v.values()}
        for seed in H.SEEDS:
            if seed in used or len(variants) >= 4:
                continue
            res = MA.Worker(dict(cfg, seed=seed)).synth_all(tsegs)
            hs = [hear(*r) for r in res]
            print(f"  标题换种子 {seed}：" + '；'.join(f'{t}→{h}' for t, h in zip(tsegs, hs)), flush=True)
            if all(han(h) == han(t) for t, h in zip(tsegs, hs)):
                variants.append({t: (r, seed, h) for t, r, h in zip(tsegs, res, hs)})

    done = None
    for tempo in tempos:
        for vi in range(4):
            if vi >= len(variants):
                if vi == 1 and tsegs:
                    more_variants()
                if vi >= len(variants):
                    break
            over = {t: (r, s) for t, (r, s, h) in variants[vi].items()}
            for pause in PAUSES:
                a48, mp3, items, lrep, errs = assemble(tempo, pause, over)
                print(f"标题版本 {vi}，" + f"句间 {pause} 秒，语速 {tempo} 倍：响度 {lrep['integrated_lufs']} LUFS，句间最大偏差 {lrep['sentence_max_dev_lu']} LU，"
                      f"短时波动 {lrep['short_term_std_lu']} LU，峰值 {lrep['peak_dbfs']} dBFS；电磁音：梳状线 {lrep['comb_db']:+.2f} dB，"
                      f"最强 {lrep['buzz_hz']:.0f} Hz {lrep['buzz_db']:+.1f} dB" + (('；未通过：' + '；'.join(errs)) if errs else '；全部通过'), flush=True)
                if not errs:
                    done = (tempo, pause, vi)
                    break
            if done:
                break
        if done:
            break
    if not done:
        raise SystemExit('核查未通过：' + '；'.join(errs))
    tempo, pause, vi = done
    for t, (r, sd, h) in variants[vi].items():
        raw[t], seed_of[t], hyp[t] = r, sd, h
        for row in rows:
            if row['text'] == t:
                row.update(seed=sd, asr=h, ok=True)
    cfg['tempo'] = tempo
    seglen = {}
    for it in items:
        for txt, (t0, t1) in zip(it['segments'], it['parts']):
            seglen[txt] = round(t1 - t0, 3)
    for r in rows:
        r['len_now'] = seglen[r['text']]
        r['len_before'] = old_len.get(r['text'])
    (out / f'{pid}_识别核对.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), 'utf-8')
    (out / f'{pid}.mp3').write_bytes(mp3)
    dur = round(len(a48) / MA.OUT_SR, 3)
    (out / f'{pid}_timings.json').write_text(json.dumps(
        {'file': f'{pid}.mp3', 'duration': dur, 'tempo': tempo, 'tempo_before': tempo0, 'sentence_pause': pause,
         'title_read': title, 'title_variant': vi, 'loudness': lrep,
         'voice_cfg': dict(cfg, ref_audio=str(Path(cfg['ref_audio']).relative_to(kit))), 'sentences': items},
        ensure_ascii=False, indent=1), 'utf-8')
    known = [r for r in rows if r['len_before'] is not None]
    same = sum(1 for r in known if abs(r['len_now'] - r['len_before']) < 0.002)
    print(f'已生成 {pid}.mp3（{dur:.1f} 秒，语速 {tempo} 倍，原来 {tempo0} 倍，句间 {pause} 秒）；'
          f'{len(rows)} 段里 {len(known)} 段原来就有，其中 {same} 段长度和原来逐毫秒相同', flush=True)


if __name__ == '__main__':
    main()
