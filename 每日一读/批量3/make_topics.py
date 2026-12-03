"""生成每日一读第三批 50 篇的选题表（选题表.json / 选题表.md）。各级接着第二批编号（21—30）。
标题避开每日一读第一批、第二批和分级阅读第一批、第二批已有的题目。第三批起视频是 TikTok 竖屏 1080×1920。
4 个标题是写作、审校和合成后定稿的写法（A2-26、A2-29 作者改、审校同意；B1-23、B2-30 为了朗读识别改，见 审读/朗读修正.md）。
工具包根目录默认是本文件往上两级（仓库里 每日一读/批量3/），也可以用环境变量 ES_KIT 指定。"""
import json
import glob
import os
from pathlib import Path

T = [
    # A1
    ("A1", 21, "La piscina", "游泳池", "夏天的露天游泳池：蓝色的水、泳池边的两张躺椅和一把遮阳伞、一条毛巾、泳池后面的树"),
    ("A1", 22, "Mi gato", "我的猫", "窗边的软垫上睡着一只橘色的猫，旁边一团毛线球、一个猫碗，窗外是蓝天"),
    ("A1", 23, "La heladería", "冰淇淋店", "冰淇淋店的玻璃柜台里一盒盒彩色冰淇淋、一摞蛋筒，门外一张小圆桌和两把椅子"),
    ("A1", 24, "El salón de mi casa", "我家的客厅", "客厅：一张沙发和靠垫、地毯、小茶几、一盏落地灯、一盆绿植、一个书架"),
    ("A1", 25, "La primavera", "春天", "春天的小路：开花的树（粉白色）、草地上的小花、两只小鸟、远处的房子"),
    ("A1", 26, "Mi deporte favorito", "我最喜欢的运动", "室外篮球场：篮球架和篮筐、地上一个篮球、场边一双运动鞋和一个水瓶、树"),
    ("A1", 27, "Mi guitarra", "我的吉他", "房间角落：一把木吉他靠在椅子上、一个空白的乐谱架、地上一个吉他盒、窗户"),
    ("A1", 28, "Mi escritorio", "我的书桌", "书桌：一盏台灯、几本书和笔记本（不写字）、一个笔筒、一盆小植物、桌前的窗户"),
    ("A1", 29, "El puerto", "港口", "小港口：几条彩色的小渔船、码头、几只海鸥、岸边的白房子"),
    ("A1", 30, "Desde mi ventana", "窗外的风景", "从窗口往外看：窗台上的花盆、对面的屋顶、一棵大树和树上的小鸟、远处的小山"),
    # A2
    ("A2", 21, "El verano en casa de mis tíos", "在叔叔家过暑假", "乡下的房子：门廊、两棵树之间的吊床、靠在墙边的自行车、院子里的花"),
    ("A2", 22, "Una excursión en barco", "坐船出游", "平静的海湾里一条白色小游船（不写字），船边一个救生圈，远处的海岸和悬崖"),
    ("A2", 23, "Una tarde en la feria", "游乐场的一个下午", "游乐场：摩天轮、旋转木马、一个棉花糖小摊、头顶的彩色灯串"),
    ("A2", 24, "La tienda de mi abuelo", "爷爷的小店", "老式杂货店里：木货架上的玻璃罐和纸袋、柜台上的老式秤、一个木钱箱"),
    ("A2", 25, "Mi primera clase de baile", "第一节舞蹈课", "舞蹈教室：木地板、一面镜子墙、把杆、地上一双舞鞋、角落里一个音箱"),
    ("A2", 26, "El perro de mi vecino", "邻居家的狗", "邻居家的院子：木栅栏、一只棕色的小狗和一个球、一个狗窝、几丛花"),
    ("A2", 27, "Un viaje en autocaravana", "房车旅行", "湖边停着一辆白色房车（不写字），旁边两把折叠椅和一张小桌，远处是山"),
    ("A2", 28, "Una visita al castillo", "参观城堡", "小山上一座古老的石头城堡（不是任何真实城堡），城墙、塔楼，一条小路通上去"),
    ("A2", 29, "El viejo álbum", "老相册", "桌上一本打开的旧相册（照片只画柔和的色块）、一盒旧照片、一副眼镜、一杯茶"),
    ("A2", 30, "Mi trabajo de verano", "我的暑期工", "海边咖啡馆的露台：几张小桌和椅子、一个托盘和几只杯子、遮阳伞、远处的海"),
    # B1
    ("B1", 21, "Cocinar en casa", "在家做饭", "厨房台面：砧板上切好的蔬菜（番茄、青椒、洋葱）、炉子上的一口锅、一瓶橄榄油、木勺"),
    ("B1", 22, "Adoptar un animal", "领养动物", "动物收容所的院子：几个狗舍、一只狗和一只猫、食盆、一棵树"),
    ("B1", 23, "Hacer deporte en el parque", "在公园里运动", "公园里的户外健身区：单杠、一张长椅、地上的水瓶和一双跑鞋、树"),
    ("B1", 24, "El arte de regalar", "送礼的艺术", "桌上几个系着丝带的礼物盒、一卷包装纸、一把剪刀、一张空白的卡片"),
    ("B1", 25, "Los festivales de verano", "夏天的音乐节", "黄昏的户外音乐节：草地上的舞台和灯光、头顶的灯串、远处的几顶帐篷"),
    ("B1", 26, "Viajar en tren nocturno", "坐夜车旅行", "卧铺车厢里：铺好的床铺、一盏小灯、小桌上一杯茶，车窗外是月光下的田野"),
    ("B1", 27, "Salir de tapas", "出去吃小吃", "酒吧的吧台上几小盘西班牙小吃（橄榄、土豆饼、面包和火腿），几杯水和果汁"),
    ("B1", 28, "El miedo a volar", "害怕坐飞机", "机场的大落地窗：窗外停着一架白色飞机（不写字、没有标志），窗前一排候机座椅和一个登机箱"),
    ("B1", 29, "Escribir un diario", "写日记", "书桌上一本打开的日记本（不写字）、一支钢笔、一朵干花、一支蜡烛、窗外的黄昏"),
    ("B1", 30, "Las recetas de la familia", "家传菜谱", "厨房桌上一本旧菜谱本（不写字）、一碗面粉、几个鸡蛋、木勺和一口小锅"),
    # B2
    ("B2", 21, "Los huertos urbanos", "城市菜园", "公寓楼之间的社区菜园：几个木框菜畦、一个浇水壶、几样园艺工具、远处的楼房"),
    ("B2", 22, "Comer productos de temporada", "吃应季的食物", "市场摊位上一箱箱应季蔬果（番茄、青椒、橙子、南瓜）、一块空白的小黑板"),
    ("B2", 23, "Los coches eléctricos", "电动汽车", "树下的充电桩旁停着一辆正在充电的小汽车（不写字、没有车标），远处的绿地"),
    ("B2", 24, "El estrés de los estudiantes", "学生的压力", "夜里的书桌：一摞摞书、亮着的台灯、一只没有数字的闹钟、一杯咖啡"),
    ("B2", 25, "La protección de los océanos", "保护海洋", "海底：珊瑚、几条彩色的小鱼、一只海龟、从水面照下来的阳光"),
    ("B2", 26, "Las ciudades y el calor", "城市与高温", "夏天的城市小街：行道树的树荫、商店的遮阳篷、一个小喷泉、热气蒸腾的远处楼房"),
    ("B2", 27, "Aprender jugando", "在游戏中学习", "教室的桌上：彩色积木、一盒拼图、一个地球仪、几支彩笔"),
    ("B2", 28, "La reforestación", "植树造林", "山坡上一排排刚种下的小树苗、一把铁锹、一个浇水壶，后面是成片的老树林"),
    ("B2", 29, "La arquitectura sostenible", "可持续建筑", "一栋木结构的房子：屋顶长满绿植、太阳能板，阳台上的植物，周围的树"),
    ("B2", 30, "El juego libre de la infancia", "童年的自由玩耍", "公园的儿童游乐场：秋千、滑梯、沙坑里的小桶和小铲、一个皮球、树"),
    # C1
    ("C1", 21, "La hospitalidad", "好客之道", "一扇打开的屋门：门里暖黄灯光的门厅、摆好碗碟等待客人的餐桌、门口的一盆花"),
    ("C1", 22, "El valor de lo efímero", "转瞬即逝之美", "海滩上一座沙堡，浪花正漫上来，旁边一只小桶，远处的落日"),
    ("C1", 23, "Leer en voz alta", "朗读", "温暖的角落：一把扶手椅、椅子上一本打开的书（不写字）、一盏落地灯、对面一把小椅子"),
    ("C1", 24, "El valor de la gratitud", "感恩的价值", "窗台上一张空白的卡片和一朵花、一杯茶，窗外是清晨的阳光"),
    ("C1", 25, "El oficio de enseñar", "教书这门手艺", "空教室：空白的黑板、讲桌上的几本书和一个苹果、一排课桌、窗外的光"),
    ("C1", 26, "La cocina como cultura", "作为文化的烹饪", "乡间的老厨房：陶锅、挂着的香草和大蒜、一条面包、一个橄榄油罐"),
    ("C1", 27, "Caminar para pensar", "边走边想", "秋天林间的一条小路：落叶、斜照的阳光、路边一张木长椅"),
    ("C1", 28, "La belleza de las matemáticas", "数学之美", "木桌上一只鹦鹉螺贝壳、一朵向日葵、一个圆规和一张画着几何图形的纸（没有数字）"),
    ("C1", 29, "El patrimonio inmaterial", "非物质文化遗产", "木桌上一把吉他、一副响板、一把打开的折扇、一条绣花披肩"),
    ("C1", 30, "La vejez como etapa plena", "充实的晚年", "花园里的长椅：椅子上一顶草帽和一本书、靠着一根手杖，周围的玫瑰和午后的阳光"),
]
VOICE = {"A1": "qwen3_M1F5_25_slow", "A2": "qwen3_M1F5_25_slow", "B1": "qwen3_M1F5_25", "B2": "qwen3_M1F5_25", "C1": "qwen3_M1F5_25"}
out = [{"id": f"daily_{lv.lower()}_{n:02d}", "level": lv, "no": n, "title_es": es, "title_zh": zh, "voice": VOICE[lv], "scene": sc}
       for lv, n, es, zh, sc in T]
here = Path(__file__).resolve().parent
assert len(out) == 50 and len({o['id'] for o in out}) == 50 and len({o['title_es'] for o in out}) == 50
assert all(sum(1 for o in out if o['level'] == lv) == 10 for lv in VOICE)
bad = [o['title_es'] for o in out if len(o['title_es']) > 30 or len(o['title_zh']) > 9]
assert not bad, bad
# 不和每日一读第一、二批、分级阅读重题
K = Path(os.environ.get('ES_KIT', here.parent.parent))
used = set()
for f in glob.glob(str(here.parent / 'batch*' / 'articles' / '*.json')) + glob.glob(str(here.parent / '批量*' / 'articles' / '*.json')) + glob.glob(str(K / '西班牙语' / '文章' / '*.json')):
    if Path(f).parent.parent == here:
        continue
    a = json.loads(Path(f).read_text('utf-8'))
    used.add((a.get('title_es') or a.get('title') or '').lower())
    used.add(a.get('title_zh', '#'))
dup = [o['title_es'] for o in out if o['title_es'].lower() in used or o['title_zh'] in used]
assert not dup, dup
print('已有题目', len(used) // 2, '个，没有重题')
(here / '选题表.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', 'utf-8')
md = ['# 每日一读第三批（50 篇）选题表', '',
      '各级接着第二批编号（21—30）。A1—A2 用 `qwen3_M1F5_25_slow`（0.8 倍速），B1—C1 用 `qwen3_M1F5_25`（原速）。'
      '标题避开了每日一读第一批、第二批和分级阅读第一批、第二批的题目。插图提示只写画面内容，画面上不出现文字。'
      '第三批的视频是 TikTok 竖屏 1080×1920。', '',
      '| 编号 | 级别 | 标题 | 中文 | 插图画面 |', '|---|---|---|---|---|']
md += [f"| {o['id']} | {o['level']} | {o['title_es']} | {o['title_zh']} | {o['scene']} |" for o in out]
(here / '选题表.md').write_text('\n'.join(md) + '\n', 'utf-8')
print(len(out), '篇')
