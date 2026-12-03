# spanish-video-kit

西班牙语逐句精读视频：把一篇西班牙语短文做成 4K 视频。视频有逐句朗读、中文翻译和生词栏，朗读用 Qwen3-TTS 克隆音色或 Supertonic 3。
程序、文章、音色设置都在这个仓库里，模型和成品视频放在 [Releases](../../releases)。换一台 Mac 也能马上接着用。

## 快速开始（macOS）

在“终端”里依次运行（不需要 git，也不需要管理员密码）：

```bash
curl -L https://github.com/lx912412146-afk/spanish-video-kit/archive/refs/heads/main.tar.gz | tar -xz
cd spanish-video-kit-main
zsh setup_mac.sh        # 装环境、下载并校验模型（约 10 GB 磁盘、20 分钟）
zsh run_mac.sh es02     # 生成朗读音频 + 4K 视频（Apple 芯片上约 5 分钟）
```

- 要用 `.tar.gz`：macOS 自带的 `unzip` 解压 GitHub 的 `.zip` 时，中文文件名会出错。
- 装了 git 也可以用 `git clone https://github.com/lx912412146-afk/spanish-video-kit.git`。
- `zsh setup_mac.sh --cache`：另外下载 Qwen3 原始合成缓存（Release `work-files`，约 161 MB）。有了缓存，重做 es02 和分级阅读 50 篇不用重新合成，可以省约 2.5 小时。

常用命令：

- 只看画面：`./run_mac.sh es02 --stills`（截图写到 `预览截图/es02/`）
- 换音色：`./run_mac.sh es02 qwen3_M1F5_25_slow`（音色名见 `西班牙语/tools/voices.json`）
- 音频已经有了，只重做视频：`./run_mac.sh es02 --video-only`
- 批量生成：`./batch_mac.sh`（分级阅读全部 50 篇，音色 `qwen3_M1F5_25_slow`）或 `./batch_mac.sh 音色名 a1_01 b2_03 …`
  - 已经核查通过的会跳过，中断后重新运行会接着做；结果记在 `西班牙语/最终视频/批量日志.txt`。

## 音色

| 名字 | 说明 |
|---|---|
| `qwen3_M1F5_25` | 推荐：Qwen3-TTS 1.7B 克隆音色，原速 |
| `qwen3_M1F5_25_slow` | 同一个音色，**0.8 倍速、音高 +1 半音**（分级阅读 50 篇用的）。语速和音高在合成之后处理：soxr 重采样升调，再用 ffmpeg `atempo` 放慢。句间停顿 0.8 秒、逗号停顿 0.28 秒不变 |
| `supertonic3_*` | Supertonic 3，快、轻量 |

### 响度检查（2026-10-18 调整）

“短时响度波动 ≤ 1.0 LU”这一项，现在**只统计朗读范围内**（第一句开始到最后一句结束）的 3 秒窗口，上限不变。见 `西班牙语/tools/loudness.py`。
- 为什么改：原测法把模板规定的片头 1.5 秒、结尾 2 秒静音也算进了“朗读响度的起伏”，首尾窗口一半是静音。分级阅读的短文按原测法，原模板原速原调 50 篇里也有 16 篇过不了。
- 片头、结尾静音另有两项单独核查。原测法的数值照样算，写在核查报告的 `info` 里，只记录不判定。
- 视频核查会对视频里的音轨再测一次，所以 `qwen3_M1F5_25_slow` 在音频阶段先压到 0.97 以下（`safe_short_term`）。超过的那一篇，按 `leveler_ladder` 依次加强慢速电平再试（四级 c14 用过同样的做法）。50 篇里有 5 篇用到。

Qwen3 每一段的原始合成都缓存在 `西班牙语/audio/_合成缓存/`（不进 git）。只改语速、音高、停顿、电平时，重跑不用重新合成，几秒钟就好。
要换速度或音高，复制一个音色，改 `tempo`（0.8 = 慢到 0.8 倍）和 `pitch_cents`（100 = 一个半音）就行。
- 缓存的文件名由文字、合成设置和参考录音的内容算出来，不含本机路径，所以换电脑也能直接用。
- 2026-10-18 的缓存打包在 Release `work-files` 的 `qwen3-synthesis-cache.zip`：可以用 `setup_mac.sh --cache` 下载，也可以手动 `unzip qwen3-synthesis-cache.zip -d 西班牙语/audio/_合成缓存`。

## 辅助工具（`西班牙语/tools/`）

| 脚本 | 用途 |
|---|---|
| `check_articles.py 编号… [-v]` | 生成前检查文章 JSON：生词、词性图例、不停顿逗号；`-v` 打印朗读分段 |
| `fill_cache.py 音色 编号…` | 只做 Qwen3 合成、存进缓存，不做后期也不出视频。批量生成前先跑它，最慢的一步就和后期参数无关了 |
| `long_merge_rule.py 编号…` | 不停顿合并后超过 100 字符的长段恢复逗号停顿，并写进 `_说明` |
| `loudness_survey.py [--voices 音色,…] 编号…` | 只用缓存，比较“原测法”和“朗读范围”两种短时响度波动 |
| `prep_release.py 输出文件夹 [说明文件]` | 把 50 个视频复制成英文文件名，合并核查报告，写好 Release 说明 |
| `check_wraps.py 编号…` | 检查画面折行：生词释义在词中间断开、译文最后一行只剩一个字、一页放不下 |

## 仓库里的其他资料

- `原始资料/`：用户发来的《西班牙语A1-C1分级阅读文章集》Word 原件、从中提取的文本 `articles.txt`、生成 50 篇骨架的 `make_skeletons.py`。
- `记录/`：
  - `文章补写/`：补写翻译和生词时给 5 个助手的统一规范 `补写规范.md`，以及他们的填写脚本和数据（结果以 `西班牙语/文章/*.json` 为准）。
  - `响度测法对比_50篇.txt`：两种测法在 50 篇上的对比数据。
  - `日志/`：合成缓存填充、截图排版检查、批量生成的日志，本机路径已替换成 `<KIT>` 等占位符。
  - `分级阅读第二批/`：第二批 50 篇的编写要求、审读要求、选题表、审读后的改动，写作和生产用的小工具和脚本，每篇的音频、视频、识别核对日志和折行检查结果（本机路径已替换成占位符），说明见其中的 `README.md`。

## 新文章怎么加

1. 照 `西班牙语/文章/es02.json` 或分级阅读的 `a1_01.json` 写 `西班牙语/文章/<编号>.json`：
   - 每句要有 `es` 原文、`zh` 翻译，以及 3–5 个生词 `w`（`h` 词头、`pos` 词性、`zh` 释义、`surface` 句中写法）。
   - 生词的 `surface` 必须是句中的完整词，恰好出现一次，生词之间不能重叠。
2. 列举（A, B y C）里“不停顿”的逗号，写在文章自己的 `no_pause_commas` 里（也可以写在 `西班牙语/tools/逗号停顿.json`）。不停顿合并后超过 100 个字符的长段，照常停顿。
3. 原文不能有阿拉伯数字、引号和括号，数字要写成单词（dieciocho、las diez y media）。
4. 先检查：`python 西班牙语/tools/check_articles.py <编号> -v`（`-v` 会打印朗读分段，`|` 是停顿的地方）。
5. 生成：`./run_mac.sh <编号> [音色]`。生成后会自动核查 15 项：响度、电磁音、片头 1.5 秒、句间 0.8 秒、结尾 2 秒、4K、30 帧、声画一致等，任何一项不通过就不输出。
6. 逐句识别核对（可选，需要 Parakeet 识别模型 `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`）：`python 西班牙语/tools/asr_check_reading.py . <识别模型目录> <音色> <编号>`。从成品 MP3 按 `timings.json` 切出每句识别，和朗读文本逐词比，比对规则和 `B1-B2听力练习/tools/make_tracks.py` 相同。
7. 检查画面折行（可选）：`python 西班牙语/tools/check_wraps.py <编号>…`。用生成视频的同一套版式在浏览器里排出每一句，量出每行的字：生词释义在词中间断开、译文最后一行只剩一个字、一页放不下，都会列出来，要改文章或措辞；原文最后一行只有一个词、译文最后一行两个字只是提示。有要处理的地方时退出码是 1。

## 已做的文章

| 编号 | 标题 | 成品 |
|---|---|---|
| es01 | Mi pasión por los viajes 我对旅行的热爱 | 示例文章（原作者） |
| es02 | Mi vida diaria 我的日常生活 | Release `videos`；音频、字幕在 `西班牙语/audio/qwen3_M1F5_25/`，0.8 倍速版在 `qwen3_M1F5_25_slow/` |
| a1_01–c1_10 | 西班牙语分级阅读 A1–C1，每级 10 篇（来自《西班牙语A1-C1分级阅读文章集》） | 视频在 Release `graded-reading`；音频、字幕在 `西班牙语/audio/qwen3_M1F5_25_slow/` |
| a1_11–c1_20 | 西班牙语分级阅读第二批 A1–C1，每级 10 篇（原创短文，每篇约 1 分钟；A1—A2 0.8 倍速，B1—C1 原速） | 视频在 Release `graded-reading-2`；音频、字幕在 `西班牙语/audio/qwen3_M1F5_25_slow/`（A1—A2）和 `西班牙语/audio/qwen3_M1F5_25/`（B1—C1） |

分级阅读 50 篇的中文翻译和生词栏是 2026-10-18 补写的。原文档只有西班牙语原文，每篇的特别判断写在各自 JSON 的 `_说明` 里。

分级阅读第二批（2026-11-10）：每篇约 1 分钟；A1—A2 用 `qwen3_M1F5_25_slow`（0.8 倍速），B1—C1 用 `qwen3_M1F5_25`（原速）。文章是原创的，不是《西班牙语A1-C1分级阅读文章集》里的，编号接着第一批（`a1_11`—`c1_20`），版式和第一批相同。A1—C1 每级 10 篇，共 50 篇，每篇 55–65 秒。先做了 A1-11 给用户试看，用户认可后做了其余 49 篇。每篇除了工具包的 15 项核查，还用 `asr_check_reading.py` 逐句识别核对（识别和原文对不上的句子改写措辞重新合成，直到逐词一致），用 `check_wraps.py` 检查画面折行。编写要求、审读意见、生产脚本和日志在 `记录/分级阅读第二批/`。

<details><summary>第一批 A1 基础入门（10 篇）</summary>

| 编号 | 标题 | 中文 | 句数 · 生词 |
|---|---|---|---|
| a1_01 | Mi familia | 我的家庭 | 7 句 · 30 词 |
| a1_02 | Un día normal | 平常的一天 | 7 句 · 30 词 |
| a1_03 | Mi ciudad | 我的城市 | 7 句 · 32 词 |
| a1_04 | En el supermercado | 在超市 | 7 句 · 32 词 |
| a1_05 | Mi mejor amiga | 我最好的朋友 | 8 句 · 33 词 |
| a1_06 | Un fin de semana | 一个周末 | 7 句 · 31 词 |
| a1_07 | Mi habitación | 我的房间 | 7 句 · 32 词 |
| a1_08 | En el restaurante | 在餐厅 | 8 句 · 31 词 |
| a1_09 | El tiempo | 天气 | 6 句 · 29 词 |
| a1_10 | Aprender español | 学习西班牙语 | 7 句 · 32 词 |

</details>

<details><summary>第一批 A2 初级进阶（10 篇）</summary>

| 编号 | 标题 | 中文 | 句数 · 生词 |
|---|---|---|---|
| a2_01 | Mi primer trabajo | 我的第一份工作 | 6 句 · 29 词 |
| a2_02 | Una visita a Salamanca | 萨拉曼卡之行 | 7 句 · 31 词 |
| a2_03 | Una vida más saludable | 更健康的生活 | 7 句 · 32 词 |
| a2_04 | La compra por internet | 网上购物 | 7 句 · 31 词 |
| a2_05 | Una nueva compañera de piso | 新室友 | 7 句 · 32 词 |
| a2_06 | El transporte público | 公共交通 | 6 句 · 28 词 |
| a2_07 | Una celebración familiar | 一次家庭庆祝会 | 7 句 · 33 词 |
| a2_08 | Aprender de los errores | 从错误中学习 | 6 句 · 29 词 |
| a2_09 | Un día sin móvil | 没有手机的一天 | 7 句 · 34 词 |
| a2_10 | Una excursión a la montaña | 一次山间远足 | 8 句 · 35 词 |

</details>

<details><summary>第一批 B1 中级（10 篇）</summary>

| 编号 | 标题 | 中文 | 句数 · 生词 |
|---|---|---|---|
| b1_01 | La importancia de organizar el tiempo | 合理安排时间的重要性 | 5 句 · 21 词 |
| b1_02 | Vivir en otro país | 在国外生活 | 6 句 · 24 词 |
| b1_03 | El valor de las bibliotecas | 图书馆的价值 | 6 句 · 25 词 |
| b1_04 | Turismo responsable | 负责任的旅游 | 5 句 · 23 词 |
| b1_05 | La comida y la memoria | 食物与记忆 | 6 句 · 28 词 |
| b1_06 | Estudiar en grupo | 小组学习 | 5 句 · 22 词 |
| b1_07 | El comercio de barrio | 社区小商店 | 5 句 · 22 词 |
| b1_08 | La influencia de las redes sociales | 社交网络的影响 | 6 句 · 25 词 |
| b1_09 | Aprender durante toda la vida | 终身学习 | 6 句 · 24 词 |
| b1_10 | La ciudad y los espacios verdes | 城市与绿地 | 6 句 · 24 词 |

</details>

<details><summary>第一批 B2 中高级（10 篇）</summary>

| 编号 | 标题 | 中文 | 句数 · 生词 |
|---|---|---|---|
| b2_01 | La flexibilidad laboral: oportunidad y desafío | 弹性工作：机遇与挑战 | 5 句 · 22 词 |
| b2_02 | ¿Es suficiente con reciclar? | 只靠回收就够了吗？ | 6 句 · 25 词 |
| b2_03 | La vivienda en las ciudades | 城市住房 | 5 句 · 24 词 |
| b2_04 | La inteligencia artificial en la educación | 教育中的人工智能 | 5 句 · 24 词 |
| b2_05 | La cultura de la inmediatez | 即时文化 | 5 句 · 22 词 |
| b2_06 | La preservación del patrimonio | 文化遗产的保护 | 5 句 · 23 词 |
| b2_07 | La brecha digital | 数字鸿沟 | 5 句 · 23 词 |
| b2_08 | La importancia de escuchar | 倾听的重要性 | 5 句 · 23 词 |
| b2_09 | Consumir menos, elegir mejor | 少消费，选得更好 | 6 句 · 27 词 |
| b2_10 | El valor de los errores | 错误的价值 | 6 句 · 26 词 |

</details>

<details><summary>第一批 C1 高级（10 篇）</summary>

| 编号 | 标题 | 中文 | 句数 · 生词 |
|---|---|---|---|
| c1_01 | La atención como recurso escaso | 作为稀缺资源的注意力 | 6 句 · 27 词 |
| c1_02 | La paradoja de la conectividad | 互联互通的悖论 | 5 句 · 23 词 |
| c1_03 | La ciudad como espacio de negociación | 作为协商空间的城市 | 5 句 · 23 词 |
| c1_04 | El idioma y la identidad | 语言与身份认同 | 5 句 · 24 词 |
| c1_05 | El trabajo y el sentido de la vida | 工作与人生意义 | 5 句 · 23 词 |
| c1_06 | La memoria colectiva y sus silencios | 集体记忆及其沉默 | 5 句 · 22 词 |
| c1_07 | La sostenibilidad más allá del individuo | 超越个人层面的可持续性 | 5 句 · 24 词 |
| c1_08 | La confianza en la información | 对信息的信任 | 6 句 · 27 词 |
| c1_09 | La innovación y sus consecuencias imprevistas | 创新及其意外后果 | 5 句 · 23 词 |
| c1_10 | La paciencia como forma de resistencia | 作为抵抗方式的耐心 | 6 句 · 27 词 |

</details>

<details><summary>第二批 A1 基础入门（10 篇，0.8 倍速）</summary>

| 编号 | 标题 | 中文 | 句数 · 词数 · 生词 | 时长 |
|---|---|---|---|---|
| a1_11 | Mi mascota | 我的宠物 | 12 句 · 129 词 · 51 个 | 60 秒 |
| a1_12 | Mi escuela | 我的学校 | 12 句 · 129 词 · 54 个 | 65 秒 |
| a1_13 | El desayuno | 早餐 | 12 句 · 131 词 · 51 个 | 64 秒 |
| a1_14 | Mi cumpleaños | 我的生日 | 12 句 · 126 词 · 53 个 | 57 秒 |
| a1_15 | Comprar ropa | 买衣服 | 13 句 · 128 词 · 57 个 | 62 秒 |
| a1_16 | Mis aficiones | 我的爱好 | 12 句 · 126 词 · 51 个 | 64 秒 |
| a1_17 | En el médico | 看医生 | 12 句 · 126 词 · 49 个 | 56 秒 |
| a1_18 | Un día en la playa | 海滩的一天 | 12 句 · 125 词 · 51 个 | 61 秒 |
| a1_19 | El trabajo de mi madre | 妈妈的工作 | 12 句 · 127 词 · 50 个 | 63 秒 |
| a1_20 | Mi vecina | 我的邻居 | 12 句 · 129 词 · 51 个 | 63 秒 |

</details>

<details><summary>第二批 A2 初级进阶（10 篇，0.8 倍速）</summary>

| 编号 | 标题 | 中文 | 句数 · 词数 · 生词 | 时长 |
|---|---|---|---|---|
| a2_11 | Un viaje en tren | 一次火车旅行 | 11 句 · 127 词 · 49 个 | 57 秒 |
| a2_12 | Mi primera clase de cocina | 我的第一节烹饪课 | 10 句 · 111 词 · 48 个 | 55 秒 |
| a2_13 | Una tarde en el museo | 博物馆的一个下午 | 10 句 · 109 词 · 46 个 | 56 秒 |
| a2_14 | Cuando era pequeña | 我小时候 | 11 句 · 122 词 · 48 个 | 58 秒 |
| a2_15 | Un concierto inolvidable | 一场难忘的音乐会 | 10 句 · 114 词 · 45 个 | 60 秒 |
| a2_16 | El día que perdí la maleta | 丢行李的那天 | 10 句 · 111 词 · 45 个 | 56 秒 |
| a2_17 | El huerto de mi abuelo | 爷爷的菜园 | 10 句 · 110 词 · 46 个 | 55 秒 |
| a2_18 | Cambiar de casa | 搬家 | 11 句 · 122 词 · 49 个 | 59 秒 |
| a2_19 | Aprender a nadar | 学游泳 | 11 句 · 126 词 · 46 个 | 58 秒 |
| a2_20 | Las fiestas de mi pueblo | 我们镇上的节日 | 10 句 · 112 词 · 46 个 | 57 秒 |

</details>

<details><summary>第二批 B1 中级（10 篇，原速）</summary>

| 编号 | 标题 | 中文 | 句数 · 词数 · 生词 | 时长 |
|---|---|---|---|---|
| b1_11 | El voluntariado | 志愿服务 | 9 句 · 149 词 · 37 个 | 61 秒 |
| b1_12 | Dormir bien | 睡个好觉 | 9 句 · 147 词 · 37 个 | 61 秒 |
| b1_13 | La bicicleta en la ciudad | 城市里的自行车 | 9 句 · 146 词 · 36 个 | 62 秒 |
| b1_14 | Aprender a tocar un instrumento | 学一门乐器 | 9 句 · 143 词 · 33 个 | 58 秒 |
| b1_15 | Comer en familia | 全家一起吃饭 | 9 句 · 149 词 · 39 个 | 63 秒 |
| b1_16 | Hablar en público | 当众讲话 | 9 句 · 143 词 · 40 个 | 61 秒 |
| b1_17 | Los videojuegos | 电子游戏 | 9 句 · 149 词 · 41 个 | 62 秒 |
| b1_18 | El deporte en equipo | 团队运动 | 9 句 · 149 词 · 39 个 | 61 秒 |
| b1_19 | Amistades a distancia | 异地的友谊 | 9 句 · 145 词 · 35 个 | 60 秒 |
| b1_20 | Aprender a ahorrar | 学会存钱 | 9 句 · 149 词 · 37 个 | 60 秒 |

</details>

<details><summary>第二批 B2 中高级（10 篇，原速）</summary>

| 编号 | 标题 | 中文 | 句数 · 词数 · 生词 | 时长 |
|---|---|---|---|---|
| b2_11 | La soledad en las grandes ciudades | 大城市里的孤独 | 7 句 · 128 词 · 32 个 | 60 秒 |
| b2_12 | Una sociedad que envejece | 老龄化社会 | 7 句 · 130 词 · 31 个 | 59 秒 |
| b2_13 | El deporte profesional y el dinero | 职业体育与金钱 | 7 句 · 132 词 · 32 个 | 58 秒 |
| b2_14 | La publicidad dirigida a los niños | 面向儿童的广告 | 7 句 · 132 词 · 28 个 | 59 秒 |
| b2_15 | El derecho a desconectar | 下班后断开联系的权利 | 7 句 · 128 词 · 29 个 | 55 秒 |
| b2_16 | La lectura en la era de las pantallas | 屏幕时代的阅读 | 7 句 · 130 词 · 28 个 | 59 秒 |
| b2_17 | La comida que tiramos | 被扔掉的食物 | 7 句 · 132 词 · 25 个 | 60 秒 |
| b2_18 | La ciencia ciudadana | 公民科学 | 7 句 · 129 词 · 30 个 | 59 秒 |
| b2_19 | El valor del aburrimiento | 无聊的价值 | 7 句 · 127 词 · 29 个 | 59 秒 |
| b2_20 | La ciudad de los quince minutos | 十五分钟城市 | 7 句 · 135 词 · 28 个 | 59 秒 |

</details>

<details><summary>第二批 C1 高级（10 篇，原速）</summary>

| 编号 | 标题 | 中文 | 句数 · 词数 · 生词 | 时长 |
|---|---|---|---|---|
| c1_11 | Traducir es interpretar | 翻译即诠释 | 8 句 · 140 词 · 38 个 | 62 秒 |
| c1_12 | Los límites de la meritocracia | 能力主义的局限 | 8 句 · 141 词 · 35 个 | 58 秒 |
| c1_13 | La nostalgia como mercancía | 作为商品的怀旧 | 8 句 · 142 词 · 37 个 | 60 秒 |
| c1_14 | El anonimato en la red | 网络上的匿名 | 8 句 · 135 词 · 37 个 | 65 秒 |
| c1_15 | Los algoritmos y el gusto | 算法与品味 | 8 句 · 141 词 · 35 个 | 62 秒 |
| c1_16 | La privacidad como bien común | 作为公共利益的隐私 | 8 句 · 140 词 · 36 个 | 64 秒 |
| c1_17 | El humor como herramienta crítica | 作为批判工具的幽默 | 8 句 · 141 词 · 38 个 | 61 秒 |
| c1_18 | La ciudad de noche | 夜晚的城市 | 8 句 · 140 词 · 36 个 | 63 秒 |
| c1_19 | La fragilidad de la memoria digital | 数字记忆的脆弱 | 8 句 · 140 词 · 38 个 | 62 秒 |
| c1_20 | El valor de la duda | 怀疑的价值 | 8 句 · 139 词 · 39 个 | 65 秒 |

</details>

## 试卷

- [`试卷/第一册高考模拟卷/`](试卷/第一册高考模拟卷/)：按 2024 年起的高考西班牙语新课标卷题型出的原创模拟卷，范围是《现代西班牙语》第一册老版，满分 150 分。
  - 原文是 `试卷.md`。学生版、教师版 PDF 和约 10 分钟的听力音频在 Release `exam-book1`。
  - 听力用本仓库的 Qwen3 音色合成男女声对话，每句都用语音识别和录音稿逐词核对过。
- [`试卷/第一册分阶段模拟卷/`](试卷/第一册分阶段模拟卷/)：同样题型的 8 套分阶段卷，范围分别是第 1–4、1–8、1–12、1–14、1–16、1–18 课和第 1–20 课（A、B 两套）。每套另有第四部分“基础知识”（单项选择、冠词填空、前置词填空、动词变位，40 题、30 分），各题分值相应调整，全卷 150 分、150 分钟。
  - 每套一个文件夹，原文是 `试卷.md`；`课程大纲.md` 是各课语法和话题，`出题要求.md`、`审校要求.md` 是出题和审校的规则。
  - PDF 和听力音频在 Release `exam-book1-stages`。
- [`试卷/Metodo1-2高考模拟卷/`](试卷/Metodo1-2高考模拟卷/)：《Método de español》第 1–2 册（按 A1、A2 理解）的高考西班牙语模拟卷，按 2024 年起的新课标卷题型原创，满分 150 分、120 分钟。
  - 原文是 `试卷.md`；试卷、答题卡、答案与评分说明（Word 和 PDF，A4）和听力 MP3 在 Release `exam-metodo12`。
  - 听力按高考格式：试音、中文指令语、读题时间、每段播两遍、作答停顿；每句都用语音识别核对过，成品 MP3 又逐句复核。
- [`试卷/第二册分阶段模拟卷/`](试卷/第二册分阶段模拟卷/)：《现代西班牙语》第二册（老版）的 7 套分阶段高考模拟卷，范围分别是第 1–2、1–4、1–6、1–8、1–10、1–14、1–18 课，每套都加上第一册全部。题型、题量和分值同 Método 卷：满分 150 分、120 分钟，含听力。
  - 每套一个文件夹，原文是 `试卷.md`，另有审校记录和两次盲做的答案；`出题要求.md`、`审校要求.md` 是出题和审校的规则；`tools/` 里是格式自检、查超范围（按课次）、听力和排版程序。
  - 每套都经过独立审校和两次盲做；听力每句用语音识别核对，成品 MP3 又逐句复核。试卷、答题卡、答案与评分说明（Word 和 PDF）和听力 MP3 在 Release `exam-book2-stages`。
- [`试卷/SIELE模拟卷/`](试卷/SIELE模拟卷/)：按 SIELE Global 公开的考试结构出的一整套原创模拟卷（非官方，与 SIELE、塞万提斯学院无关），阅读、听力、写作、口语四项，每项的 tarea、题型、题量、时间和计分都按考试规格（`考试规格.md`）。考生试题册 21 页、答题卡 4 页、教师用书 28 页（答案、解析、听力原文和译文、写作和口语的评分标准和范文、成绩换算），听力约 45 分钟、口语提问约 26 分钟。
  - 内容是 `content/` 里的四个 JSON，`tools/build_pdf.py` 排成 PDF；录音由 `tools/make_audio.py` 用本仓库的 Qwen3-TTS 合成，逐句语音识别核对，成品再逐句复核（461 句）。PDF 和录音在 Release `siele-mock-1`。
  - [`试卷/SIELE模拟卷/第二套/`](试卷/SIELE模拟卷/第二套/)：第二套（非官方），结构、题型和计分同第一套，话题全部不同；考生试题册 21 页、答题卡 4 页、教师用书 29 页，听力约 46 分钟、口语提问约 26 分钟，录音成品逐句复核 493 句。PDF 和录音在 Release `siele-mock-2`。
  - [`试卷/SIELE模拟卷/第三套/`](试卷/SIELE模拟卷/第三套/)：第三套（非官方），结构、题型和计分同第一套，话题全部不同；考生试题册 21 页、答题卡 4 页、教师用书 30 页，听力约 45 分钟、口语提问约 26 分钟，录音成品逐句复核 505 句。PDF 和录音在 Release `siele-mock-3`。
  - [`试卷/SIELE模拟卷/第四套/`](试卷/SIELE模拟卷/第四套/)：第四套（非官方），结构、题型和计分同第一套，话题全部不同；考生试题册 21 页、答题卡 4 页、教师用书 31 页，听力约 46 分钟、口语提问约 26 分钟，录音成品逐句复核 501 句。PDF 和录音在 Release `siele-mock-4`。
  - [`试卷/SIELE模拟卷/第五套/`](试卷/SIELE模拟卷/第五套/)：第五套（非官方），结构、题型和计分同第一套，话题全部不同；考生试题册 21 页、答题卡 4 页、教师用书 30 页，听力约 46 分钟、口语提问约 26 分钟，录音成品逐句复核 505 句。PDF 和录音在 Release `siele-mock-5`。
- [`试卷/DELE模拟卷/`](试卷/DELE模拟卷/)：按塞万提斯学院公开的 DELE 考试结构出的 A1—C1 原创模拟卷（非官方，与塞万提斯学院无关），每级一整套，阅读、听力、写作、口语四项，tarea、题型、题量、时间和计分按考试规格（`考试规格.md`）；每级有考生题册、答题卡、教师用书（答案、解析、听力原文和译文、写作和口语的评分标准、范文和考官材料、成绩换算）和听力录音。已完成：A1、A2、B1、B2、C1。
  - 内容是 `content/<级别>/` 里的 JSON，`tools/build_pdf.py` 排成 PDF；录音由 `tools/make_audio.py` 用本仓库的 Qwen3-TTS 合成，逐句语音识别核对，成品再逐句复核。每一部分都经过另一位审校逐题审校（`review/`）。PDF 和录音在 Release `dele-mock-a1-c1`。

## 课件

- [`课件/第一册/`](课件/第一册/)：《现代西班牙语》第一册（老版）第 1–24 课的分课课件（PowerPoint 16:9，另有 PDF）。每课：目标、语音（第 1–8 课）、词汇、课文、语法、常用表达、练习和答案、小结、作业，附教学备注。
  - 每课内容是一个 JSON（`content/Lxx.json`），`build_decks.js` 统一排版生成。PPTX 和 PDF 在 Release `courseware-book1`。
  - [`课件/第一册/单词表/`](课件/第一册/单词表/)：按课整理的单词表，682 个词条（单词、词性、中文释义），各课第一次出现的动词形式和原形，127 个动词的完整变位表。Word、PDF（128 页）和 CSV 在 Release `book1-vocab`。
- [`课件/第二册/`](课件/第二册/)：第二册（老版）第 1–18 课的分课课件，版式同上（第二册没有语音部分；第 6、12、18 课是复习课）。PPTX 和 PDF 在 Release `courseware-book2`。
  - [`课件/第二册/单词表/`](课件/第二册/单词表/)：接着第一册单词表按课整理，525 个词条（单词、词性、中文释义，第一册学过的词有了新意思的单列），各课第一次出现的动词形式和原形，142 个新动词的完整变位表（含将来时、条件式、虚拟式现在时、否定命令式），书后附第一册动词的新时态。Word、PDF（165 页）和 CSV 在 Release `book2-vocab`。
- [`课件/第三册/`](课件/第三册/)：第三册（老版）第 1–18 课的分课课件，版式同上（第 6、12、18 课按复习课处理）。PPTX 和 PDF 在 Release `courseware-book3`。
  - [`课件/第三册/单词表/`](课件/第三册/单词表/)：接着第一、二册单词表按课整理，671 个词条（单词、词性、中文释义，前两册学过的词有了新意思的单列），各课第一次出现的动词形式和原形，200 个新动词的完整变位表（含虚拟式过去未完成时 -ra、-se 形式），书后附前两册动词的虚拟式过去未完成时。Word、PDF（204 页）和 CSV 在 Release `book3-vocab`。
- [`课件/第四册/`](课件/第四册/)：第四册（老版）第 1–18 课的分课课件，版式同上。PPTX 和 PDF 在 Release `courseware-book4`。
  - [`课件/第四册/单词表/`](课件/第四册/单词表/)：接着第一、二、三册单词表按课整理，640 个词条（单词、词性、中文释义，前三册学过的词有了新意思的单列），各课第一次出现的动词形式和原形，192 个新动词的完整变位表，书后附前三册动词变位表索引。Word、PDF（195 页）和 CSV 在 Release `book4-vocab`。

## 学习白皮书

- [`白皮书/`](白皮书/)：《西班牙语学习白皮书》，把《现代西班牙语》（老版）第一至四册 78 课的知识点按专题整理成一本书（395 页）：四册学习路线和语法进度总表、语音与正字法、词法、动词、句法、分课索引和全部重点词汇、常见错误、术语对照。每个知识点标出处〔册·课〕。
  - 各章正文是 `chapters/*.md`，`build_whitepaper.js` 读各章和四册课件 JSON 排成 Word；PDF 由 LibreOffice 转出。Word 和 PDF 在 Release `whitepaper`。

## DELE 考试白皮书

- [`DELE白皮书/`](DELE白皮书/)：《DELE 考试白皮书》（A1–C2，436 页），面向准备 DELE 的中国考生和老师：各级考试结构（部分、任务、题量、时长、字数、及格规则），每个任务的题型模板、原创样题和答案解析，写作范文和口语示范；语法用词易错点和各项技能的应试技巧；A1–C2 常用词汇、搭配、习语和写作口语常用表达；备考计划和术语对照。
  - 考试结构依据 2026 年 10 月的塞万提斯学院官方考试网站和考试指南整理（`资料/`），样题和范文都是原创的，不是真题或官方样卷。拼写按现行 RAE 规范（solo、este 不加重音）。
  - 各章正文是 `chapters/*.md`，`build_dele.js` 排成 Word，PDF 由 LibreOffice 转出。Word 和 PDF 在 Release `dele-whitepaper`。

## SIELE 考试白皮书

- [`SIELE白皮书/`](SIELE白皮书/)：《SIELE 考试白皮书》（A1–C1，332 页），面向准备 SIELE 的中国考生和老师：考试类型（Global、S1–S5）和四项考试的每个任务（级别、题型、题量、时长、字数），各项分数段，原创样题和答案解析、写作范文和口语示范；语法用词易错点、按级别的易错题精练、电脑考试的注意事项和应试技巧；A1–C1 常考词汇、写作口语常用表达；备考计划和术语对照。
  - 考试结构依据 2026 年 10 月的 siele.org 和 2021 年 4 月版官方考试指南整理（`资料/`），样题和范文都是原创的。第 6 章和第 9–12 章由 DELE 白皮书的相应各章改编。
  - 各章正文是 `chapters/*.md`，`build_siele.js` 排成 Word，PDF 由 LibreOffice 转出。Word 和 PDF 在 Release `siele-whitepaper`。

## 中文阅读（HSK1）

- [`中文阅读/`](中文阅读/)：把《HSK 1级中文阅读教材 · 第一册：我的中文生活》（面向西班牙语母语的中文初学者，50 篇）做成逐句精读视频，版式沿用西班牙语分级阅读：汉字上方逐字注拼音、重点词汇编号并给出拼音和西语释义、原文下面是西语翻译。朗读用 Qwen3-TTS 克隆中文女声（0.75 倍速），每段用 SenseVoice 识别核对。
  - 50 篇全部做完（2026-10-21）。视频在 Release `hsk1-reading`（`hsk1_01.mp4` … `hsk1_50.mp4`）。
  - **每日一读（TikTok 竖屏）**（2026-12-03）：同样 50 篇改成“每日一读”的单页形式，1080×1920，逐句高亮（课文和对应的西语译文一起标黄），语速和原来一样，每篇配一张新画的水彩插图；15.8—22.6 秒，核查共 1800 项全部通过。材料在 [`中文阅读/每日一读/`](中文阅读/每日一读/)，视频在 Release `hsk1-daily-reading`。

## 西班牙语高考白皮书

- [`高考白皮书/`](高考白皮书/)：《西班牙语高考白皮书》（415 页），面向参加普通高考、外语选考西班牙语的高中生和老师：新课标卷的试卷结构、考试时间和听力安排、各地差异和课标要点；听力、阅读、完形填空、语法填空、写作各一章（经典类型、做题方法、原创样题和解析、便签和短文范文）；语法易错点，用词、拼写和重音易错点，易错题精练，应试注意事项；按课标主题整理的常用词汇、高频动词和搭配、写作常用表达；备考计划、一套原创的全真格式模拟卷和语法术语一览。
  - 试卷结构依据教育部教育考试院 2024 年 1 月公布的适应性测试西班牙语新课标试卷和专家解读，语言范围依据普通高中西班牙语课程标准（`资料/` 里每条事实注明来源和可信度）；样题、范文和模拟卷都是原创的。
  - 各章正文是 `chapters/*.md`，`build_gaokao.js` 排成 Word，PDF 由 LibreOffice 转出。Word 和 PDF 在 Release `gaokao-whitepaper`。

## 西班牙语 A1 教程

- [`A1教程/`](A1教程/)：《西班牙语 A1 教程》，面向中国大学生和成人零起点学习者：12 个单元＋3 个复习单元，学生用书（547 页）和教师用书（349 页），配 115 段录音。讲解以中文为主，课文、例句和练习用西语；依据 CEFR A1 和塞万提斯学院《课程计划》A1，编排参考海外交际法教材（Método、Prisma、Aula 等）的通行做法，课文、对话、练习和人物全部原创。教师用书含逐单元教学建议、全部答案、录音稿和 3 套阶段测试。
  - 各单元是 `student/`、`teacher/`、`audio/`（录音稿）下的 Markdown，`build_a1.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（五个声音），逐句语音识别核对。Word、PDF 和录音在 Release `a1-textbook`。

## 西班牙语 A2 教程

- [`A2教程/`](A2教程/)：《西班牙语 A2 教程》，《西班牙语 A1 教程》的续篇，面向学完 A1 的中国大学生和成人学习者：10 个单元＋2 个复习单元，学生用书（520 页）和教师用书（330 页），配 94 段录音。讲解以中文为主，课文、例句和练习用西语；依据 CEFR A2 和塞万提斯学院《课程计划》A2，编排参考海外交际法教材（Método、Prisma、Aula 等）的通行做法，课文、对话、练习和人物全部原创；人物和 A1 相同，故事接着讲第二学期。教师用书含逐单元教学建议、全部答案、录音稿和 2 套阶段测试。
  - 各单元是 `student/`、`teacher/`、`audio/`（录音稿）下的 Markdown，`build_a2.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（和 A1 相同的五个声音），逐句语音识别核对。Word、PDF 和录音在 Release `a2-textbook`。

## 西班牙语 B1 教程

- [`B1教程/`](B1教程/)：《西班牙语 B1 教程》，《西班牙语 A1 教程》《西班牙语 A2 教程》的续篇，面向学完 A2 的中国大学生和成人学习者：10 个单元＋2 个复习单元，学生用书（602 页）和教师用书（373 页），配 92 段录音。讲解以中文为主，课文、例句和练习用西语；依据 CEFR B1 和塞万提斯学院《课程计划》B1（现在虚拟式的高频用法、否定命令式和代词组合、条件式、过去完成时、将来时、间接引语等），自测、复习和测试用 DELE B1 题型；编排参考海外交际法教材（Prisma、Aula、Nuevo Español en marcha、Método 等）的通行做法，课文、对话、练习和人物全部原创；人物接着 A1、A2，加上格拉纳达来的交换生 Irene，故事讲第二学年的秋季学期。教师用书含逐单元教学建议、全部答案、录音稿和 2 套阶段测试。
  - 各单元是 `student/`、`teacher/`、`audio/`（录音稿）下的 Markdown，`build_b1.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（A1、A2 的五个声音，加上 Irene 的新声音），逐句语音识别核对。Word、PDF 和录音在 Release `b1-textbook`。

## 西班牙语 A0—A1 听力练习

- [`A0-A1听力练习/`](A0-A1听力练习/)：10 套西班牙语听力练习，从 A0（零起点：字母和拼读、数字、颜色、星期月份和日期、时间）逐套过渡到 A1（家人和个人信息、购物、问路、天气和日程、打电话和通知）。每套 23—24 题、4 个部分，题型有听词或听句选择、判断对错、配对、听写数字和时间、拼写、短对话三选一、填空，全部原创（DELE A1 只借用题型格式）。学生版（25 页）只有题目和答题处，可以直接打印；教师版（65 页）有逐题答案和原文依据、全部录音原文和中文译文、使用建议；40 段录音（约 89 分钟）。
  - 每套是 `sets/NN.md` 里的一个 Markdown 文件，`build_listening.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（和 A1、A2 教程相同的声音），逐句语音识别核对。Word、PDF 和录音在 Release `a0a1-listening`。

## 西班牙语 A1—A2 听力练习

- [`A1-A2听力练习/`](A1-A2听力练习/)：10 套西班牙语听力练习，《A0—A1 听力练习》的续篇，从 A1 巩固（日常生活、住房和街区）逐套过渡到 A2（饭馆和订餐、周末和假期、人生故事和经历、小时候和以前、健康和看病、旅行、购物和服务、学习和工作）。每套 25 题、4 个部分，题型有短对话三选一、广播通知和广告、整段对话或采访（选择、判断对错）、配对、留言和讲座填空、听写信息，题干和选项都用西语，全部原创（DELE A2 只借用题型格式）。学生版（34 页）只有题目和答题处，可以直接打印；教师版（112 页）有逐题答案和原文依据、全部录音原文和中文译文、使用建议；40 段录音（约 203 分钟）。
  - 每套是 `sets/NN.md` 里的一个 Markdown 文件，`build_listening.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（和 A1、A2、B1 教程相同的声音），逐句语音识别核对。Word、PDF 和录音在 Release `a1a2-listening`。

## 西班牙语 B1—B2 听力练习

- [`B1-B2听力练习/`](B1-B2听力练习/)：10 套西班牙语听力练习，《A1—A2 听力练习》的续篇：第 1—6 套 B1（经历和趣事、计划和将来、合住和规矩、观点和感受、留言和投诉、旅行和传说），第 7—10 套 B2（工作、城市和环境、科学和技术、文化和社会）。每套 30 题、5 个部分，题型参照 DELE B1、B2 听力的五个任务（短讯息和短对话、独白、新闻、采访、讲座、配对、“谁说的”），题干和选项都用西语，全部原创（DELE 只借用题型格式）。学生版（55 页）只有题目和答题处，可以直接打印；教师版（186 页）有逐题答案和原文依据、全部录音原文和中文译文、使用建议；50 段录音（约 369 分钟）。
  - 每套是 `sets/NN.md` 里的一个 Markdown 文件，`build_listening.js` 排成 Word，PDF 由 LibreOffice 转出；录音由 `tools/make_tracks.py` 用本仓库的 Qwen3-TTS 合成（和 A1、A2、B1 教程相同的声音），逐句语音识别核对。Word、PDF 和录音在 Release `b1b2-listening`。

## 每日一读（单页朗读视频）

- [`每日一读/`](每日一读/)：竖版一页“阅读卡”配西语朗读的新形式（2026-11-11 按用户给的参考视频的形式试做，内容全部原创）。一页上有：
  - 标题栏（西语标题 | 中文标题）；
  - 水彩风插图；
  - 重点词汇 15 条；
  - 西语短文两段、中文译文两段。
- 朗读先读标题再逐句读，句间 1.0 秒，约 1 分钟。视频 1080×1512，24 帧/秒。
- 成品形式：用户选定**逐句高亮版**，正在读的那句西语和译文标浅黄。静态版留作备用。
- 第 01 篇样片：Mi pequeño huerto（我的小菜园），A2—B1，62.8 秒。
  - 逐句语音识别核对、逐帧画面比对、版面测量，47 项全部通过。
  - 视频在 Release `daily-reading`。
- **50 篇**（2026-11-11）：A1—C1 每级 10 篇，逐句高亮版，每篇 54.5—64.8 秒（平均 59.9 秒）。
  - A1、A2 用 `qwen3_M1F5_25_slow`（0.8 倍速），B1—C1 用 `qwen3_M1F5_25`（原速）。
  - 文章、插图、朗读 MP3、时间表、核查报告、审读记录在 `每日一读/批量/`；篇目见 `每日一读/批量/选题表.md`，每篇的时长、响度、版面数据见 `每日一读/批量/成品一览.md`。
  - 每篇的成品核查（逐句语音识别、逐段画面比对、响度、版面）全部通过，50 篇共 2074 项。
  - 视频在 Release `daily-reading-50`。
- **第二批 50 篇**（2026-11-24）：A1—C1 各级第 11—20 篇，形式、音色和做法同第一批，题目、文章、插图都是新的；每篇 53.5—64.1 秒（平均 59.3 秒）。
  - 文章、插图、朗读 MP3、时间表、核查报告、审读记录在 `每日一读/批量2/`；篇目见 `每日一读/批量2/选题表.md`，每篇的数据见 `每日一读/批量2/成品一览.md`。
  - 每篇的成品核查全部通过，50 篇共 2076 项。
  - 视频在 Release `daily-reading-batch2`。
- **第三批 50 篇**（2026-12-03，TikTok 竖屏 1080×1920）：A1—C1 各级第 21—30 篇，音色、逐句高亮和做法同前两批，内容都在 TikTok 安全区里，整页按篇幅放大；先写文章、再照文章画插图。每篇 53.4—63.0 秒（平均 59.2 秒）。
  - 文章、插图、画面说明、朗读 MP3、时间表、核查报告、审读记录在 `每日一读/批量3/`；篇目见 `每日一读/批量3/选题表.md`，每篇的数据见 `每日一读/批量3/成品一览.md`。
  - 每篇的成品核查全部通过，50 篇共 2090 项。
  - 视频在 Release `daily-reading-batch3`。

## 教学视频

- [`教学视频/第一册第1课/`](教学视频/第一册第1课/)：《现代西班牙语》第一册第一课 ¿Quién es él? 的教学视频（约 13 分钟，1920×1080）。中文讲解＋西语示范和跟读：元音、辅音、音节划分、重音、连读，仿照课文的对话，语法、单词和小练习。
  - 讲解和每个示范词句都用语音识别核对过（中文比带声调拼音）。视频在 Release `lesson-videos`。

## Releases

| 标签 | 内容 |
|---|---|
| `es-kit-preview` | 原始工具包 `SPANISH-video-kit-preview.zip`、Qwen3-TTS 1.7B 模型分卷 `.001–.003`、`join_qwen3_parts.py`、`SHA256SUMS.txt` |
| `videos` | es02 的视频（MP4）、朗读、字幕和核查报告；0.8 倍速样片 `es02_Mi_vida_diaria_4K_slow.mp4` 和它的核查报告 |
| `graded-reading` | 分级阅读 50 篇的 4K 视频（`A1-01_….mp4` …）和全部核查报告 |
| `graded-reading-2` | 分级阅读第二批 50 篇的 4K 视频（`A1-11_Mi_mascota.mp4` … `C1-20_….mp4`）、核查报告 `graded-reading-2_checks.json`、`graded-reading-2-SHA256SUMS.txt` |
| `work-files` | 工作文件：Qwen3 原始合成缓存 `qwen3-synthesis-cache.zip`（505 段）、50 篇和 es02 的预览截图 `preview-stills.zip`、`work-files-SHA256SUMS.txt` |
| `exam-book1` | 第一册高考模拟卷：学生版 / 教师版 PDF、整套听力 `listening_full.mp3`、分段听力 `texto_1.mp3` … `texto_9.mp3` |
| `exam-book1-stages` | 8 套分阶段卷，文件名以卷号开头（`L01-04` … `L01-20B`）：`_student.pdf`、`_teacher.pdf`、`_listening.mp3`、`_texto_1.mp3` … `_texto_9.mp3` |
| `siele-mock-1` | SIELE 模拟卷（第一套，非官方）：`siele-mock-1-candidate.pdf`（考生试题册）、`siele-mock-1-answer-sheet.pdf`（答题卡）、`siele-mock-1-teacher.pdf`（教师用书）、听力 `SIELE_CA_T1.mp3` … `SIELE_CA_T6.mp3` 和连播 `SIELE_CA_completa.mp3`、口语 `SIELE_EIO_*.mp3`（6 条）、`siele-mock-1-audio.zip`、`siele-mock-1-audio-checks.json`、`siele-mock-1-SHA256SUMS.txt` |
| `siele-mock-2` | SIELE 模拟卷（第二套，非官方）：`siele-mock-2-candidate.pdf`（考生试题册）、`siele-mock-2-answer-sheet.pdf`（答题卡）、`siele-mock-2-teacher.pdf`（教师用书）、听力 `SIELE2_CA_T1.mp3` … `SIELE2_CA_T6.mp3` 和连播 `SIELE2_CA_completa.mp3`、口语 `SIELE2_EIO_*.mp3`（6 条）、`siele-mock-2-audio.zip`、`siele-mock-2-audio-checks.json`、`siele-mock-2-SHA256SUMS.txt` |
| `siele-mock-3` | SIELE 模拟卷（第三套，非官方）：`siele-mock-3-candidate.pdf`（考生试题册）、`siele-mock-3-answer-sheet.pdf`（答题卡）、`siele-mock-3-teacher.pdf`（教师用书）、听力 `SIELE3_CA_T1.mp3` … `SIELE3_CA_T6.mp3` 和连播 `SIELE3_CA_completa.mp3`、口语 `SIELE3_EIO_*.mp3`（6 条）、`siele-mock-3-audio.zip`、`siele-mock-3-audio-checks.json`、`siele-mock-3-SHA256SUMS.txt` |
| `siele-mock-4` | SIELE 模拟卷（第四套，非官方）：`siele-mock-4-candidate.pdf`（考生试题册）、`siele-mock-4-answer-sheet.pdf`（答题卡）、`siele-mock-4-teacher.pdf`（教师用书）、听力 `SIELE4_CA_T1.mp3` … `SIELE4_CA_T6.mp3` 和连播 `SIELE4_CA_completa.mp3`、口语 `SIELE4_EIO_*.mp3`（6 条）、`siele-mock-4-audio.zip`、`siele-mock-4-audio-checks.json`、`siele-mock-4-SHA256SUMS.txt` |
| `siele-mock-5` | SIELE 模拟卷（第五套，非官方）：`siele-mock-5-candidate.pdf`（考生试题册）、`siele-mock-5-answer-sheet.pdf`（答题卡）、`siele-mock-5-teacher.pdf`（教师用书）、听力 `SIELE5_CA_T1.mp3` … `SIELE5_CA_T6.mp3` 和连播 `SIELE5_CA_completa.mp3`、口语 `SIELE5_EIO_*.mp3`（6 条）、`siele-mock-5-audio.zip`、`siele-mock-5-audio-checks.json`、`siele-mock-5-SHA256SUMS.txt` |
| `dele-mock-a1-c1` | DELE 模拟卷 A1—C1（非官方，已完成 A1、A2、B1、B2、C1）：每级 `dele-<级别>-candidate.pdf`（考生题册）、`dele-<级别>-answer-sheet.pdf`（答题卡）、`dele-<级别>-teacher.pdf`（教师用书）、听力分段音轨 `DELE_<级别>_CA_T*.mp3` 和连播 `DELE_<级别>_CA_completa.mp3`（B2、C1 另有写作录音 `DELE_<级别>_EIE_T1.mp3`）、`dele-<级别>-audio.zip`、`dele-<级别>-audio-checks.json`；`dele-mock-SHA256SUMS.txt` |
| `exam-metodo12` | Método 1–2 册高考模拟卷：试卷 `exam-metodo12-paper.docx/.pdf`、答题卡 `exam-metodo12-answer-sheet.docx/.pdf`、答案与评分说明 `exam-metodo12-key.docx/.pdf`、整套听力 `exam-metodo12-listening.mp3`、分段听力 `exam-metodo12-texto_1.mp3` … `texto_9.mp3`、核对报告 `exam-metodo12-asr-check.json`、`exam-metodo12-final-check.json`、`exam-metodo12-SHA256SUMS.txt` |
| `exam-book2-stages` | 《现代西班牙语》第二册分阶段高考模拟卷 7 套，文件名以卷号开头（`B2-L01-02` … `B2-L01-18`）：试卷 `_paper.docx/.pdf`、答题卡 `_answer-sheet.docx/.pdf`、答案与评分说明 `_key.docx/.pdf`、整套听力 `_listening.mp3`、分段听力 `_texto_1.mp3` … `_texto_9.mp3`；`exam-book2-stages-SHA256SUMS.txt` |
| `lesson-videos` | 教学视频：`book1_lesson01_quien_es_el.mp4`（第一册第一课）、`lesson-videos-SHA256SUMS.txt` |
| `courseware-book1` | 第一册分课课件：`book1_L01.pptx` … `book1_L24.pptx` 和同名 PDF、`courseware-book1-SHA256SUMS.txt` |
| `book1-vocab` | 第一册分课单词表：`book1-vocab.docx`、`book1-vocab.pdf`、`book1-vocab-words.csv`、`book1-vocab-verbs.csv`、`book1-vocab-SHA256SUMS.txt` |
| `courseware-book2` | 第二册分课课件：`book2_L01.pptx` … `book2_L18.pptx` 和同名 PDF、`courseware-book2-SHA256SUMS.txt` |
| `book2-vocab` | 第二册分课单词表：`book2-vocab.docx`、`book2-vocab.pdf`、`book2-vocab-words.csv`、`book2-vocab-verbs.csv`、`book2-vocab-SHA256SUMS.txt` |
| `courseware-book3` | 第三册分课课件：`book3_L01.pptx` … `book3_L18.pptx` 和同名 PDF、`courseware-book3-SHA256SUMS.txt` |
| `book3-vocab` | 第三册分课单词表：`book3-vocab.docx`、`book3-vocab.pdf`、`book3-vocab-words.csv`、`book3-vocab-verbs.csv`、`book3-vocab-SHA256SUMS.txt` |
| `courseware-book4` | 第四册分课课件：`book4_L01.pptx` … `book4_L18.pptx` 和同名 PDF、`courseware-book4-SHA256SUMS.txt` |
| `book4-vocab` | 第四册分课单词表：`book4-vocab.docx`、`book4-vocab.pdf`、`book4-vocab-words.csv`、`book4-vocab-verbs.csv`、`book4-vocab-SHA256SUMS.txt` |
| `whitepaper` | 西班牙语学习白皮书：`es-whitepaper.docx`、`es-whitepaper.pdf`、`whitepaper-SHA256SUMS.txt` |
| `dele-whitepaper` | DELE 考试白皮书（A1–C2）：`dele-whitepaper.docx`、`dele-whitepaper.pdf`、`dele-whitepaper-SHA256SUMS.txt` |
| `siele-whitepaper` | SIELE 考试白皮书（A1–C1）：`siele-whitepaper.docx`、`siele-whitepaper.pdf`、`siele-whitepaper-SHA256SUMS.txt` |
| `gaokao-whitepaper` | 西班牙语高考白皮书：`gaokao-whitepaper.docx`、`gaokao-whitepaper.pdf`、`gaokao-whitepaper-SHA256SUMS.txt` |
| `a1-textbook` | 西班牙语 A1 教程：`a1-student-book.docx/.pdf`、`a1-teacher-book.docx/.pdf`、全部录音 `A1_*.mp3` 和打包的 `a1-audio.zip`、`a1-audio-checks.json`、`a1-textbook-SHA256SUMS.txt` |
| `a2-textbook` | 西班牙语 A2 教程：`a2-student-book.docx/.pdf`、`a2-teacher-book.docx/.pdf`、全部录音 `A2_*.mp3` 和打包的 `a2-audio.zip`、`a2-audio-checks.json`、`a2-textbook-SHA256SUMS.txt` |
| `b1-textbook` | 西班牙语 B1 教程：`b1-student-book.docx/.pdf`、`b1-teacher-book.docx/.pdf`、全部录音 `B1_*.mp3` 和打包的 `b1-audio.zip`、`b1-audio-checks.json`、`b1-textbook-SHA256SUMS.txt` |
| `a0a1-listening` | 西班牙语 A0—A1 听力练习：`a0a1-listening-student.docx/.pdf`、按套拆开的 `a0a1-listening-student-sets.zip`、`a0a1-listening-teacher.docx/.pdf`、全部录音 `A0A1_*.mp3` 和打包的 `a0a1-listening-audio.zip`、`a0a1-listening-checks.json`、`a0a1-listening-SHA256SUMS.txt` |
| `a1a2-listening` | 西班牙语 A1—A2 听力练习：`a1a2-listening-student.docx/.pdf`、按套拆开的 `a1a2-listening-student-sets.zip`、`a1a2-listening-teacher.docx/.pdf`、全部录音 `A1A2_*.mp3` 和打包的 `a1a2-listening-audio.zip`、`a1a2-listening-checks.json`、`a1a2-listening-SHA256SUMS.txt` |
| `b1b2-listening` | 西班牙语 B1—B2 听力练习：`b1b2-listening-student.docx/.pdf`、按套拆开的 `b1b2-listening-student-sets.zip`、`b1b2-listening-teacher.docx/.pdf`、全部录音 `B1B2_*.mp3` 和打包的 `b1b2-listening-audio.zip`、`b1b2-listening-checks.json`、`b1b2-listening-SHA256SUMS.txt` |
| `hsk1-reading` | HSK1 中文阅读视频：`hsk1_01.mp4` … `hsk1_50.mp4`（50 篇）、`hsk1-reading-checks.json`、`hsk1-reading-SHA256SUMS.txt` |
| `daily-reading` | 每日一读（单页朗读视频）：第 01 篇样片 `daily_01_Mi_pequeno_huerto_highlight.mp4`（逐句高亮版，选定的成品）、`daily_01_Mi_pequeno_huerto.mp4`（静态版，备用）、`daily-reading-SHA256SUMS.txt` |
| `daily-reading-50` | 每日一读 50 篇（A1—C1 每级 10 篇，逐句高亮版）：`daily_A1-01_Mi_abuela.mp4` … `daily_C1-10_La_plaza_lugar_de_encuentro.mp4`、`daily-reading-50-SHA256SUMS.txt` |
| `daily-reading-batch2` | 每日一读第二批 50 篇（A1—C1 各级第 11—20 篇，逐句高亮版）：`daily_A1-11_La_tienda_de_flores.mp4` … `daily_C1-20_La_musica_y_la_memoria.mp4`、`daily-reading-batch2-SHA256SUMS.txt` |
| `daily-reading-batch3` | 每日一读第三批 50 篇（A1—C1 各级第 21—30 篇，TikTok 竖屏 1080×1920，逐句高亮版）：`daily_A1-21_La_piscina.mp4` … `daily_C1-30_La_vejez_como_etapa_plena.mp4`、`daily-reading-batch3-SHA256SUMS.txt` |
| `hsk1-daily-reading` | HSK1 每日一读（TikTok 竖屏 1080×1920，逐句高亮版）：`hsk1_daily_01_Me_llamo_Ana.mp4` … `hsk1_daily_50_Mi_vida_aprendiendo_chino.mp4`、`hsk1-daily-reading-SHA256SUMS.txt` |

## 来源与改动

- 原始工具包：[AlienCodes/university-entrance-examination · es-kit-preview](https://github.com/AlienCodes/university-entrance-examination/releases/tag/es-kit-preview)（2026-10-15）。原版说明见 `使用说明.md`，模型和程序的版权归原作者，请遵守各自的许可。
- 在原版基础上的改动：
  - 2026-10-17：
    - `逗号停顿.json` 改为按文章编号登记（原版只适用于 es01，用在别的文章上会报错）。
    - `voices.json` 的路径改为相对工具包根目录，`"python": "self"` 表示用当前环境，换电脑不用改路径。
    - 新增 `setup_mac.sh`（一键安装）、`run_mac.sh`（一键生成）和文章 `es02`。
  - 2026-10-18：
    - `make_audio.py`：
      - 新增合成缓存。
      - 新增合成后的变速变调（`tempo`、`pitch_cents`）。
      - 慢速电平参数可按音色设置（`leveler_win`、`leveler_rng`）。
      - 文章 JSON 里可以写 `no_pause_commas`。
    - `make_video.py`：页眉可按文章设置（`header`）；分级阅读按“等级-篇号”命名；新增 `--print-name`。
    - 新增 `batch_mac.sh`（批量生成）、`check_articles.py`（文章检查）、音色 `qwen3_M1F5_25_slow`、分级阅读 50 篇。
    - 新增 `loudness.py`：短时响度波动只统计朗读范围，用户确认。`make_audio.py` 新增安全线和逐级加强电平；`make_video.py` 的核查改用 `loudness.verify`，原测法数值记在 `info`。
  - 2026-10-19：
    - 新增 `原始资料/`、`记录/`，以及 `fill_cache.py`、`long_merge_rule.py`、`loudness_survey.py`、`prep_release.py` 四个辅助工具。
    - `setup_mac.sh` 新增 `--cache`；新增 Release `work-files`。
    - 新增 `试卷/第一册高考模拟卷/`（试卷原文、听力生成、语音识别核对、PDF 排版）和 Release `exam-book1`。
    - 新增 `试卷/第一册分阶段模拟卷/`（8 套）和 Release `exam-book1-stages`；全册卷按查到的第 22–24 课内容改了完形 51、57 题和知识点覆盖表；新增 `check_paper.py`（格式自检）、`asr_retry.py`（读错的句子换种子重合成）。
    - 新增 `教学视频/第一册第1课/`（脚本、合成和核对、画面模板）和 Release `lesson-videos`。
    - 新增 `课件/第一册/`（24 课的课件内容和生成程序）和 Release `courseware-book1`。
  - 2026-10-20：
    - 新增 `课件/第二册/`（18 课的课件内容、第二册课程大纲和生成程序）和 Release `courseware-book2`；课件生成程序改成按 JSON 里的 `book` 字段区分第几册；修正长标题不缩小的问题，第一册课件重新导出（文字不变）。
    - 新增 `课件/第三册/`（18 课的课件内容、第三册课程大纲和生成程序）和 Release `courseware-book3`。
    - 新增 `课件/第四册/`（18 课的课件内容、第四册课程大纲和生成程序）和 Release `courseware-book4`。
    - 新增 `白皮书/`（西班牙语学习白皮书的各章正文和生成程序）和 Release `whitepaper`；修正课件里的几处：第三册第 1、5、8 课几页语法标题只显示“语法 N”，第三册第 17 课 in- 在 r 前应作 ir-，第三册第 7 课四位数 2850 不分节，第二册第 10 课第二个“虚拟式现在时（二）”改为“（二，续）”，第一册第 20 课“以 j 结尾的词根用 -eron”限于不规则词根。
    - 新增 `DELE白皮书/`（DELE 考试白皮书 A1–C2 的各章正文、考试结构资料和生成程序）和 Release `dele-whitepaper`；学习白皮书的页数改为实际的 395 页。
  - 2026-10-21：
    - 新增 `SIELE白皮书/`（SIELE 考试白皮书 A1–C1 的各章正文、考试结构资料和生成程序）和 Release `siele-whitepaper`。
    - 新增 `中文阅读/`（HSK1 中文阅读视频的文章数据、生成程序和 Word 原件）和 Release `hsk1-reading`（第 01 篇试做）。
    - `中文阅读/` 50 篇全部做完：补写并审校了逐句西语翻译和补充词条，语速改为 0.75 倍；Release `hsk1-reading` 换成 50 篇的视频。
    - 新增 `高考白皮书/`（西班牙语高考白皮书的各章正文、考试事实资料和生成程序）和 Release `gaokao-whitepaper`。
  - 2026-10-23：
    - 新增 `A1教程/`（西班牙语 A1 教程的学生用书、教师用书、录音稿、生成和录音程序）和 Release `a1-textbook`。
  - 2026-10-24：
    - 新增 `A2教程/`（西班牙语 A2 教程的学生用书、教师用书、录音稿、生成和录音程序）和 Release `a2-textbook`。
  - 2026-10-25：
    - 新增 `A0-A1听力练习/`（10 套 A0—A1 听力练习的原文、排版和录音程序）和 Release `a0a1-listening`。
    - 新增 `B1教程/`（西班牙语 B1 教程的学生用书、教师用书、录音稿、生成和录音程序）和 Release `b1-textbook`。
  - 2026-10-30：
    - `试卷/第一册分阶段模拟卷/` 的 8 套卷子都加了第四部分“基础知识”（单项选择、冠词填空、前置词填空、动词变位；写作改为第五部分）；各题分值重新分配，全卷满分仍为 150 分；`check_paper.py` 会查这一部分，`build_pdf.py` 让标题和题目说明不单独留在页底；Release `exam-book1-stages` 的 16 个 PDF 换成新版。
  - 2026-11-02：
    - 新增 `A1-A2听力练习/`（10 套 A1—A2 听力练习的原文、排版和录音程序）和 Release `a1a2-listening`。
    - 新增 `课件/第一册/单词表/`（第一册分课单词表的数据和生成程序）和 Release `book1-vocab`。
  - 2026-11-06：
    - 新增 `B1-B2听力练习/`（10 套 B1—B2 听力练习的原文、排版和录音程序）和 Release `b1b2-listening`。
  - 2026-11-10：
    - 分级阅读第二批 50 篇（`a1_11`—`c1_20`，原创短文，每篇约 1 分钟；A1—A2 0.8 倍速，B1—C1 原速）和 Release `graded-reading-2`；新增 `记录/分级阅读第二批/`。
    - `make_video.py` 的折行：生词释义一行放不下时整段换到下一行（不在词中间断开），译文最后一行不只剩一个字；字号不变。第一批的视频是改之前做的，没有重新生成。
    - 新增 `check_wraps.py`（画面折行检查）；`voices.json`：`qwen3_M1F5_25`（原速）也加了安全线 `safe_short_term` 0.97 和逐级加强电平 `leveler_ladder`（和慢速音色同样的做法），`qwen3_M1F5_25_slow` 的 `leveler_ladder` 末尾加了两档（0.4 秒 ±10 dB、0.3 秒 ±12 dB）。只有短时响度波动超过安全线、前面各档都不过才会用到，已经通过的篇目结果不变。
  - 2026-11-11：
    - 新增 `每日一读/`（单页朗读视频的新形式：标题栏、插图、重点词汇、西语短文和中文译文在一页上，配西语朗读；第 01 篇样片 Mi pequeño huerto，静态版和逐句高亮版）和 Release `daily-reading`。
    - 用户看过样片后选定逐句高亮版作为每日一读的成品形式，`每日一读/README.md` 和 Release 说明已注明。
    - 每日一读 50 篇（A1—C1 每级 10 篇，原创短文和插图，逐句高亮版）和 Release `daily-reading-50`；新增 `每日一读/批量/`（选题表、编写和插图要求、文章、插图、朗读、核查报告、审读记录、成品一览）。
    - `每日一读/tools/`：新增 `run_batch.py`（批量合成、出片、核查）、`collect_batch.py`（归档）、`summary_batch.py`（成品一览）、`check_daily.py`（文章自查）、`render_svg.py`（插图自查）、`contact.py`（插图总览）；`make_daily_audio.py` 句间停顿不过时自动退到 0.9、0.8 秒，音色可以写在文章里；`render_page.py` 自动选西语字号和字距；`make_daily_video.py` 可以只出高亮版；`qa_daily.py` 多查几项版面。用新版工具重做第 01 篇样片核对过（朗读 MP3 逐字节相同），样片没有重新发布；`每日一读/article_01.json` 换成新版格式，内容没变。
  - 2026-11-17：
    - 新增 `课件/第二册/单词表/`（第二册分课单词表的数据和生成程序）和 Release `book2-vocab`。
    - 新增 `试卷/Metodo1-2高考模拟卷/`（《Método de español》第 1–2 册高考模拟卷的原文、排版和听力程序、核对报告）和 Release `exam-metodo12`。
    - 新增 `试卷/SIELE模拟卷/`（SIELE 模拟卷第一套的内容、考试规格、审校记录、插图、录音和排版程序）和 Release `siele-mock-1`。
  - 2026-11-18：
    - 新增 `试卷/DELE模拟卷/`（DELE A1—C1 模拟卷的内容、考试规格、审校记录、插图原稿、录音和排版程序）和 Release `dele-mock-a1-c1`（先发 A1）。
    - DELE 模拟卷加上 A2（`试卷/DELE模拟卷/` 和 Release `dele-mock-a1-c1`）。
    - DELE 模拟卷加上 B1（`试卷/DELE模拟卷/` 和 Release `dele-mock-a1-c1`）。
  - 2026-11-19：
    - DELE 模拟卷加上 B2（`试卷/DELE模拟卷/` 和 Release `dele-mock-a1-c1`）。
    - DELE 模拟卷加上 C1（`试卷/DELE模拟卷/` 和 Release `dele-mock-a1-c1`）。
    - 新增 `课件/第三册/单词表/`（第三册分课单词表的数据和生成程序）和 Release `book3-vocab`。
    - 新增 `试卷/SIELE模拟卷/第二套/`（SIELE 模拟卷第二套的内容、考试规格、审校记录、插图和程序）和 Release `siele-mock-2`。
    - 新增 `试卷/SIELE模拟卷/第四套/`（SIELE 模拟卷第四套的内容、考试规格、审校记录、插图和程序）和 Release `siele-mock-4`。
    - 新增 `试卷/SIELE模拟卷/第三套/`（SIELE 模拟卷第三套的内容、考试规格、审校记录、插图和程序）和 Release `siele-mock-3`。
    - 新增 `试卷/SIELE模拟卷/第五套/`（SIELE 模拟卷第五套的内容、考试规格、审校记录、插图和程序）和 Release `siele-mock-5`。
  - 2026-11-24：
    - 新增 `课件/第四册/单词表/`（第四册分课单词表的数据和生成程序）和 Release `book4-vocab`。
    - 每日一读第二批 50 篇（A1—C1 各级第 11—20 篇，原创短文和插图，逐句高亮版）和 Release `daily-reading-batch2`；新增 `每日一读/批量2/`（选题表、编写和插图要求、文章、插图、朗读、核查报告、审读记录、成品一览）。
    - `每日一读/tools/`：新增 `trygap.py`（离线试排，比较词间空白的改法）；`check_daily.py` 同时读第一批、第二批的选题表，容易读错的词加上 agricultores、preguntaos；`collect_batch.py`、`summary_batch.py` 可以用环境变量指定批次子目录、校验和文件名和标题。
    - `西班牙语/tools/voices.json`：`qwen3_M1F5_25`（原速）的 `leveler_ladder` 末尾也加 0.4 秒 ±10 dB、0.3 秒 ±12 dB 两档（同慢速音色）。只有前面各档都不过才会用到，已通过的篇目结果不变。
  - 2026-11-25：
    - 新增 `试卷/第二册分阶段模拟卷/`（《现代西班牙语》第二册 7 套分阶段高考模拟卷的原文、审校记录、两次盲做的答案、听力核对报告和程序）和 Release `exam-book2-stages`。
  - 2026-12-03：
    - 每日一读第三批 50 篇（A1—C1 各级第 21—30 篇，原创短文和插图，TikTok 竖屏 1080×1920，逐句高亮版）和 Release `daily-reading-batch3`；新增 `每日一读/批量3/`（选题表、编写／插图／审校要求、文章、插图、画面说明、朗读、核查报告、审读记录、成品一览）。
    - HSK1 每日一读（`中文阅读/` 的 50 篇改成每日一读的单页形式，TikTok 竖屏 1080×1920，逐句高亮，语速不变，新画插图）和 Release `hsk1-daily-reading`；新增 `中文阅读/每日一读/`（插图、画面说明、插图核对、朗读、核查报告和程序）。
    - `每日一读/tools/`：新增 `render_page_v.py`（TikTok 竖屏排版，内容放在安全区里，整页按倍数放大）；`run_batch.py` 按批次目录里的 `批次设置.json` 选排版程序；`qa_daily.py` 按 `layout.json` 自动切换竖屏的规格和版面检查；`make_daily_video.py` 尺寸跟页面图片走；`check_daily.py` 读第三批的选题表，第三批按前两批实测的每词秒数估算时长，caliento 列为高风险词；`collect_batch.py` 各批次带的说明文件可以不同，并复制画面说明；`summary_batch.py` 竖屏版多一列放大倍数，留白按安全区底边算。
