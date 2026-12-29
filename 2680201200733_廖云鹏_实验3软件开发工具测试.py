# -*- coding: utf-8 -*-
"""
《软件开发技术基础》实验 3  软件开发工具与测试基础
小型人工智能基础问答系统（家庭防水工程知识库）

学号：2680201200733    姓名：廖云鹏

运行方式
--------
    python 2680201200733_廖云鹏_实验3软件开发工具测试.py             启动可视化界面
    python 2680201200733_廖云鹏_实验3软件开发工具测试.py --console   命令行演示并打印全部结果
    python 2680201200733_廖云鹏_实验3软件开发工具测试.py --test      运行单元测试

设计要点
--------
1. 知识库以「问题」为键、「答案」为值存入字典；
2. 每道题提取核心关键词，全部关键词汇总进一个集合（自动去重）；
3. 按关键词建立倒排索引（关键词 -> 问题编号列表），即「按关键词分类」，
   用于缩小候选范围、优化查询效率；
4. 问答匹配：把用户问题提取出的关键词转成集合，与各候选问题的核心关键词集合
   求交集，交集元素最多的问题即为匹配度最高的问题；
5. 所有提问记录按顺序存入列表，输入「退出」结束会话。

本程序只使用 Python 标准库，不依赖任何第三方包。
"""

import sys
import time
import unittest

# ====================================================================
#  一、知识库原始数据
#  每条记录：(编号, 问题, 答案, 核心关键词元组)
#  说明：关键词既包含概念词（如「卫生间」「聚氨酯」），也包含用户常说的
#        口语触发词（如「多高」「几遍」「多久」），以便做子串匹配。
# ====================================================================

KNOWLEDGE_ITEMS = [
    (
        1,
        "新房子卫生间地面用什么防水材料？",
        "推荐聚氨酯防水涂料（无溶剂）、聚合物水泥基防水涂料或聚合物砂浆。"
        "住宅卫生间地面最常用聚合物水泥基防水涂料，对基层粘结好、可直接贴砖；"
        "对耐水、耐变形要求高的部位可选聚氨酯防水涂料（无溶剂）。",
        ("新房", "卫生间", "地面", "防水材料", "JS", "聚氨酯", "聚合物水泥基"),
    ),
    (
        2,
        "老房子卫生间维修，地面用什么防水材料？",
        "能砸开地砖的，先修补基层，再做 JS 浆料或聚氨酯防水，恢复贴砖，这是最稳妥的方案。"
        "不想砸砖的，可涂刷免砸砖表面防水剂（多为聚氨酯类），但效果有限、寿命较短，属临时补救，"
        "仍建议找到漏水源点从根本上处理。",
        ("老房子", "卫生间", "维修", "地面", "防水材料", "砸砖", "免砸砖"),
    ),
    (
        3,
        "厨房地面用什么防水材料？",
        "与卫生间相同，用 JS 防水浆料或聚氨酯防水涂料；墙地交接处墙面上翻涂刷不少于 300mm，"
        "水槽、灶台周边建议上翻至操作台高度。",
        ("厨房", "地面", "防水材料", "上翻"),
    ),
    (
        4,
        "阳台地面用什么防水材料？",
        "雨封（半封闭、会淋雨）阳台建议用聚氨酯防水涂料或聚合物水泥基防水涂料，并做向地漏的排水坡度。"
        "全封闭阳台若只是偶尔拖地，用 JS 浆料做地面及墙根即可；若作洗衣区使用，则按卫生间标准满做。",
        ("阳台", "地面", "防水材料", "排水坡度"),
    ),
    (
        5,
        "地下室用什么防水材料？",
        "地下室受外部水压和返潮双重作用，建议采用卷材与涂料相结合的方案："
        "主体防水做在结构外侧（外防外贴），以卷材为主防水层，涂料用于细部加强与室内迎水面。"
        "施工前务必保证基层干燥。",
        ("地下室", "防水材料", "外防外贴", "返潮", "卷材"),
    ),
    (
        6,
        "屋面用什么防水材料？",
        "屋面按面积大小选型：面积较小时用涂料（如聚氨酯防水涂料、聚合物水泥基防水涂料）"
        "施工更方便、整体性好；面积较大时采用卷材与涂料相结合的方案，以卷材为主防水层、"
        "涂料做细部加强。上人屋面建议在防水层上做耐磨保护层；"
        "平屋面注意排水坡度和天沟、雨水口的清洁与密封。",
        ("屋面", "防水材料", "改性沥青", "卷材", "保护层", "面积"),
    ),
    (
        7,
        "墙面（卫生间等湿区）用什么防水材料？",
        "室内湿区墙面建议用聚合物浆料、聚合物水泥基防水涂料或聚合物砂浆，"
        "粘结好、环保、可直接贴砖。外墙同样建议用聚合物浆料、聚合物水泥基防水涂料或聚合物砂浆。",
        ("墙面", "湿区", "防水材料", "聚合物浆料", "聚合物砂浆"),
    ),
    (
        8,
        "聚合物水泥基防水浆料需要涂刷几遍？",
        "一般 2～3 遍，每遍交叉涂刷（纵横方向交替）。上一遍表干不粘手（约 4～8 小时，视温湿度）"
        "后再涂下一遍，总涂膜厚度满足要求，一般为 1.5mm 厚。",
        ("聚合物水泥基", "JS", "浆料", "涂刷", "几遍", "遍数", "交叉涂刷"),
    ),
    (
        9,
        "聚氨酯防水涂料需要涂刷几遍？",
        "一般 2～3 遍，同样交叉涂刷，一般为 1.5mm 厚。每遍用量不宜过大，避免一次涂太厚导致起泡、固化不均、膜厚不均。",
        ("聚氨酯", "涂料", "涂刷", "几遍", "遍数"),
    ),
    (
        10,
        "室内用丙纶防水卷材做防水好吗？",
        "室内（卫生间等）不建议作为主防水层。丙纶卷材靠水泥浆粘结，搭接缝多、阴阳角和管根密封弱，"
        "与后期贴砖层粘结差，易空鼓脱层。室内湿区用聚合物水泥基或聚氨酯涂料更可靠；"
        "丙纶卷材更适合屋面、地下室等大面积基层防水。",
        ("丙纶", "卷材", "室内", "好不好"),
    ),
    (
        11,
        "做防水前基层要处理到什么程度？",
        "清除浮灰、油污、松散物；阴阳角做成圆弧；坑洞、砂眼用水泥砂浆找平；"
        "基层要坚固、基本干燥（水泥基浆料可润湿但不得有明水；聚氨酯类要求基层干燥）。",
        ("基层", "处理", "干燥", "找平", "浮灰"),
    ),
    (
        12,
        "卫生间墙面防水做多高？",
        "按 GB 55038-2025，卫生间淋浴区墙面防水层高度不应小于 2.00m，且不低于淋浴喷淋口高度，"
        "剩余墙面和顶棚应做防潮层；非淋浴区墙面建议不低于 300mm。"
        "厨房、阳台墙面不低于 300mm，易溅水处建议做到 1.2m 以上。",
        ("卫生间", "墙面", "高度", "多高", "做多高", "淋浴区"),
    ),
    (
        13,
        "地漏、管根、阴阳角这些细部怎么做？",
        "先用水泥基渗透结晶或聚氨酯密封胶、环氧腻子对管根、阴角预封，再附加增强层"
        "（无纺布或再加涂一遍涂料），最后整体涂刷防水层，防止应力集中开裂漏点。",
        ("地漏", "管根", "阴阳角", "细部", "附加层", "增强层"),
    ),
    (
        14,
        "防水层做完多久可以贴砖？",
        "防水层完全固化（最后一遍后一般不少于 48 小时，以产品说明为准）→ 先闭水试验 → "
        "合格后再做保护层并贴砖。贴砖须用瓷砖胶，不宜直接用水泥砂浆干贴。",
        ("贴砖", "多久", "时间", "固化", "防水层"),
    ),
    (
        15,
        "闭水试验怎么做？做多久？",
        "堵住地漏，蓄水深度 20mm 以上，一般为 200mm 左右。蓄水时间不少于 24 小时（建议 48 小时），"
        "观察楼下天花板及相邻墙面无渗漏、无潮湿即为合格。",
        ("闭水试验", "多久", "时间", "蓄水", "合格"),
    ),
    (
        16,
        "防水层做多厚合适？",
        "卫生间地面完成厚度一般 1.5～2mm，墙面不低于 1.5mm，屋面不低于 2mm"
        "（以产品说明为准，通常 2～3 遍即可达标）。",
        ("防水层", "厚度", "多厚"),
    ),
    (
        17,
        "JS 防水浆料和聚氨酯各有什么特点？怎么选？",
        "JS 浆料环保、粘结力强、可直接贴砖，适合室内湿区；聚氨酯成膜弹性好、耐水耐变形，"
        "适合屋面、阳台等易变形部位，但基层需干燥、气味相对大些。"
        "家用常见搭配：卫生间用 JS 浆料，屋面/阳台用聚氨酯。",
        ("JS", "聚氨酯", "特点", "对比", "怎么选", "区别"),
    ),
    (
        18,
        "水泥基防水浆料可以和瓷砖胶混着刷吗？",
        "不建议。防水浆料是液粉按固定配比拌合的体系，随意掺入瓷砖胶会破坏配比，"
        "导致成膜质量下降、失去防水效果。贴砖就用标准瓷砖胶。",
        ("水泥基", "瓷砖胶", "混用", "混着刷", "浆料"),
    ),
    (
        19,
        "聚氨酯涂料能直接刷在老瓷砖上吗？",
        "可以作为表面补救涂刷，但需保证瓷砖和缝隙干净、干燥，管根缝口先密封。"
        "该做法无后续保护层、寿命通常短于砸砖重做，适合不愿破坏成品房的情况。",
        ("聚氨酯", "瓷砖", "老瓷砖", "直接刷", "刷在"),
    ),
    (
        20,
        "外墙用什么防水材料？",
        "外墙建议用聚合物浆料、聚合物水泥基防水涂料或聚合物砂浆；"
        "外墙裂缝先用外墙柔性密封胶填缝处理，再整体涂刷防水涂料。",
        ("外墙", "防水材料", "裂缝", "密封胶", "聚合物浆料", "聚合物砂浆"),
    ),
    (
        21,
        "露台、上人屋面用什么防水材料？",
        "露台可选聚氨酯防水涂料或改性沥青防水卷材，其上做法金刚砂/砂浆耐磨保护层。"
        "绿化屋面须用耐根穿刺防水卷材并设排水保护层。",
        ("露台", "上人屋面", "防水材料", "耐根穿刺"),
    ),
    (
        22,
        "窗框、窗台漏水怎么处理？",
        "窗框周边先打防水密封胶，外侧涂刷外墙防水涂料；窗台做向外排水坡度，防止雨水倒灌。",
        ("窗框", "窗台", "漏水", "处理"),
    ),
    (
        23,
        "卫生间做完防水还渗水怎么办？",
        "先定位漏水源点（是地面、墙面还是管根/缝隙），再针对性局部处理："
        "先密封管根或缝口，再重新做防水并复做闭水试验。盲目多刷一遍往往解决不了问题。",
        ("卫生间", "渗水", "漏水", "怎么办", "漏水源点"),
    ),
    (
        24,
        "老房子地砖缝渗水怎么处理？",
        "缝口轻微渗水可打表面防水剂并重新勾缝；若为结构性贯穿渗漏，"
        "需砸开地砖、修补基层、重做防水并恢复铺装。",
        ("老房子", "地砖缝", "砖缝", "渗水", "勾缝"),
    ),
    (
        25,
        "卫生间防水层能用多久？",
        "按 GB 55038-2025《住宅项目规范》表 2.2.6（与 GB 55030-2022《建筑与市政工程防水通用规范》一致）："
        "屋面防水工程设计工作年限不应低于 20 年，室内防水工程不应低于 25 年，"
        "地下防水工程不应低于建筑结构设计工作年限（50 年）。"
        "施工时不破坏防水层、发现问题及时闭水检测并局部修复，可有效保障设计使用年限内正常使用。",
        ("卫生间", "寿命", "多久", "年限", "使用年限", "防水层"),
    ),
    (
        26,
        "冬天（低温）能做防水吗？",
        "不建议。多数防水涂料要求施工温度 5℃ 以上，温度过低成膜不全、防水性能大幅下降。"
        "确需施工时选低温型产品并保持室温。",
        ("冬天", "低温", "施工温度", "气温"),
    ),
    (
        27,
        "干湿分离的卫生间，干区要不要做防水？",
        "干区墙面不必满高，但地面建议做一定范围的防水（尤其干湿区地面同高时），防止地面水渗透。"
        "湿区（淋浴区）按满墙防水标准施工。",
        ("干湿分离", "干区", "卫生间", "要不要"),
    ),
    (
        28,
        "洗衣机位、地漏区域用什么防水材料？",
        "与卫生间一致，用 JS 浆料或聚氨酯；地漏管根处做密封+附加增强层，防止沿管根渗漏。",
        ("洗衣机", "地漏", "防水材料", "洗衣区"),
    ),
    (
        29,
        "怎么判断防水层做得好不好？",
        "外观上：涂层均匀无漏刷、阴阳角圆弧封闭、管根密实、厚度达标。"
        "最终验收标准仍是闭水试验合格——无渗漏、无潮湿。",
        ("判断", "质量", "验收", "做得好不好", "好不好"),
    ),
    (
        30,
        "选购防水材料要注意什么？",
        "一看执行标准（聚合物水泥基防水涂料 JC/T 894、聚氨酯防水涂料 GB/T 19250 等）；"
        "二看品牌与检测报告，不选无标识的三无产品；三看环保性，室内优先选水性环保产品；"
        "四按施工面积和单遍涂布量计算用量，适当预留损耗。",
        ("选购", "防水材料", "注意", "环保", "执行标准", "品牌"),
    ),
]

# 附：常用材料速查表（部位 / 推荐材料 / 关键做法），仅用于界面展示
MATERIAL_TABLE = [
    ("卫生间地面", "聚氨酯防水涂料（无溶剂）、聚合物水泥基防水涂料、聚合物砂浆",
     "2～3 遍交叉涂刷，管根附加层，闭水≥24h"),
    ("卫生间墙面", "聚合物浆料、聚合物水泥基防水涂料、聚合物砂浆",
     "淋浴区≥2.0m，非淋浴区≥300mm"),
    ("厨房地面", "JS 防水浆料", "墙根上翻≥300mm"),
    ("阳台", "聚氨酯 / 聚合物水泥基涂料", "做排水坡度，雨封阳台重点做"),
    ("地下室", "卷材与涂料结合的方案", "先保证基层干燥"),
    ("屋面/露台", "面积小用涂料；面积大用卷材与涂料结合",
     "按面积选型，上人屋面加保护层"),
    ("外墙", "聚合物浆料、聚合物水泥基防水涂料、聚合物砂浆", "先补缝再整体涂刷"),
    ("窗框窗台", "密封胶 + 外墙防水涂料", "窗台做外坡"),
]

# 同义词表：把用户的口语说法映射到知识库里的规范关键词
SYNONYMS = {
    "厕所": "卫生间",
    "洗手间": "卫生间",
    "卫浴": "卫生间",
    "淋浴间": "淋浴区",
    "防水涂料": "防水材料",
    "防水浆料": "浆料",
    "js浆料": "JS",
    "js防水浆料": "JS",
    "js涂料": "JS",
    "屋顶": "屋面",
    "房顶": "屋面",
    "顶楼": "屋面",
    "渗漏": "渗水",
    "多长时间": "多久",
    "多少遍": "几遍",
    "几道": "几遍",
    "多少年": "年限",
    "几年": "年限",
    "多高": "多高",
    "价位": "选购",
    "买": "选购",
}

# 结束会话的指令
EXIT_WORDS = ("退出", "结束", "quit", "exit", "q")

# 未匹配到任何问题时的统一回复
NO_ANSWER = "抱歉，未找到相关答案，请尝试其他问题"

# 归一化时要去掉的标点与空白
_PUNCT = set(" \t\r\n，。？！、；：""''（）()《》【】[],.?!;:'\"-—…·/\\")

# ====================================================================
#  二、知识库类：字典 + 关键词集合 + 倒排索引 + 匹配算法
# ====================================================================

class KnowledgeBase:
    """家庭防水工程知识库。

    内部维护三样东西：
        qa_dict        字典：问题 -> 答案
        q_keywords     字典：问题 -> 该问题的核心关键词集合
        keyword_index  字典：关键词 -> 含该关键词的问题编号列表（按关键词分类）
    另有一个 all_keywords 集合，汇总全部核心关键词，天然去重。
    """

    def __init__(self, items):
        self.items = list(items)
        self.qa_dict = {}          # 问题 -> 答案
        self.q_keywords = {}       # 问题 -> 关键词集合
        self.id_to_question = {}   # 编号 -> 问题
        self.all_keywords = set()  # 全部核心关键词（集合，自动去重）
        self.keyword_index = {}    # 关键词 -> [问题编号, ...]

        for qid, question, answer, keywords in self.items:
            self.qa_dict[question] = answer
            kw_set = set(keywords)
            self.q_keywords[question] = kw_set
            self.id_to_question[qid] = question
            self.all_keywords |= kw_set
            for kw in kw_set:
                self.keyword_index.setdefault(kw, []).append(qid)

        for kw in self.keyword_index:
            self.keyword_index[kw].sort()

        # 关键词按长度从长到短排序，便于展示与匹配
        self.sorted_keywords = sorted(self.all_keywords, key=lambda s: (-len(s), s))

    # ---------- 文本归一化 ----------
    @staticmethod
    def normalize(text):
        """转小写并去掉标点与空白，只保留中英文和数字。"""
        return "".join(ch for ch in text.lower() if ch not in _PUNCT)

    # ---------- 提取用户问题中的关键词 ----------
    def extract_keywords(self, text):
        """把用户问题转成关键词集合。

        做法：归一化后做子串判断——知识库里的每个关键词只要出现在用户问题中，
        就认为命中；同义词表里的口语说法则先映射成规范关键词再加入。
        """
        norm = self.normalize(text)
        found = set()
        for kw in self.sorted_keywords:
            if kw.lower() in norm:
                found.add(kw)
        for alias, canonical in SYNONYMS.items():
            if alias in norm and canonical in self.all_keywords:
                found.add(canonical)
        return found

    # ---------- 核心：关键词交集匹配 ----------
    def match(self, text):
        """返回匹配结果字典。

        步骤：
          1. 提取用户问题的关键词集合 user_kw；
          2. 用倒排索引取出候选问题（只可能是与 user_kw 有公共关键词的问题）；
          3. 对每个候选问题求交集 user_kw ∩ q_keywords；
          4. 交集元素最多的问题即匹配度最高的问题；
             若交集个数相同，按「交集占该问题关键词数的比例」再比，仍相同取编号小者；
          5. 没有任何交集则判定为未匹配。
        """
        user_kw = self.extract_keywords(text)

        candidate_ids = set()
        for kw in user_kw:
            candidate_ids.update(self.keyword_index.get(kw, []))

        scored = []
        for qid in sorted(candidate_ids):
            question = self.id_to_question[qid]
            inter = user_kw & self.q_keywords[question]
            score = len(inter)
            if score == 0:
                continue
            ratio = score / len(self.q_keywords[question])
            scored.append({
                "id": qid,
                "question": question,
                "score": score,
                "ratio": ratio,
                "hits": sorted(inter, key=lambda s: (-len(s), s)),
            })

        if not scored:
            return {
                "matched": False,
                "user_keywords": sorted(user_kw, key=lambda s: (-len(s), s)),
                "candidates": [],
                "best": None,
                "answer": NO_ANSWER,
            }

        scored.sort(key=lambda d: (-d["score"], -d["ratio"], d["id"]))
        best = scored[0]
        return {
            "matched": True,
            "user_keywords": sorted(user_kw, key=lambda s: (-len(s), s)),
            "candidates": scored,
            "best": best,
            "answer": self.qa_dict[best["question"]],
        }

    # ---------- 统计信息 ----------
    def stats(self):
        return {
            "问题数": len(self.qa_dict),
            "关键词总数": len(self.all_keywords),
            "分类索引条目数": len(self.keyword_index),
            "平均每题关键词数": round(
                sum(len(v) for v in self.q_keywords.values()) / len(self.q_keywords), 2
            ),
        }

# ====================================================================
#  三、会话类：保存提问记录列表
# ====================================================================

class QASession:
    """一次问答会话。所有提问按顺序存入 records 列表。"""

    def __init__(self, kb):
        self.kb = kb
        self.records = []   # 提问记录列表
        self.finished = False

    def ask(self, text):
        """处理一次提问，返回结果字典。"""
        text = (text or "").strip()
        if not text:
            return {"type": "empty"}
        if text.lower() in EXIT_WORDS:
            self.finished = True
            return {"type": "exit", "count": len(self.records)}

        result = self.kb.match(text)
        record = {
            "index": len(self.records) + 1,
            "time": time.strftime("%H:%M:%S"),
            "question": text,
            "user_keywords": result["user_keywords"],
            "matched": result["matched"],
            "matched_id": result["best"]["id"] if result["matched"] else None,
            "matched_question": result["best"]["question"] if result["matched"] else None,
            "score": result["best"]["score"] if result["matched"] else 0,
            "hits": result["best"]["hits"] if result["matched"] else [],
            "answer": result["answer"],
        }
        self.records.append(record)
        return {"type": "answer", "record": record, "result": result}


# ====================================================================
#  四、命令行演示（--console）
# ====================================================================

DEMO_QUESTIONS = [
    "卫生间地面用什么防水材料？",
    "卫生间墙面防水做多高？",
    "聚氨酯要涂刷几遍？",
    "闭水试验要做多久？",
    "JS浆料和聚氨酯有什么区别？",
    "冬天能做防水吗？",
    "今天天气怎么样？",
]


def console_demo():
    kb = KnowledgeBase(KNOWLEDGE_ITEMS)

    print("=" * 68)
    print("家庭防水工程智能问答系统  命令行演示")
    print("=" * 68)

    print("\n【一】知识库（字典：问题 -> 答案）")
    print("-" * 68)
    print("知识库统计：", kb.stats())
    for qid, question, _answer, _kw in kb.items[:5]:
        print("  %2d. %s" % (qid, question))
    print("  ... 共 %d 个问题" % len(kb.qa_dict))

    print("\n【二】核心关键词集合（去重后共 %d 个）" % len(kb.all_keywords))
    print("-" * 68)
    line = ""
    for kw in sorted(kb.all_keywords):
        if len(line) + len(kw) + 2 > 62:
            print("  " + line.rstrip("、"))
            line = ""
        line += kw + "、"
    if line:
        print("  " + line.rstrip("、"))

    print("\n【三】按关键词分类（倒排索引：关键词 -> 问题编号）")
    print("-" * 68)
    for kw in ["卫生间", "防水材料", "聚氨酯", "JS", "多久", "几遍", "多高"]:
        ids = kb.keyword_index.get(kw, [])
        print("  %-6s -> 问题编号 %s（共 %d 题）" % (kw, ids, len(ids)))

    print("\n【四】问答匹配演示")
    print("-" * 68)
    session = QASession(kb)
    for q in DEMO_QUESTIONS:
        out = session.ask(q)
        rec = out["record"]
        print("\n  提问 %d：%s" % (rec["index"], rec["question"]))
        print("    提取关键词：%s" % ("、".join(rec["user_keywords"]) or "（无）"))
        if rec["matched"]:
            print("    匹配问题：%s" % rec["matched_question"])
            print("    交集元素（%d 个）：%s" % (rec["score"], "、".join(rec["hits"])))
            print("    答案：%s" % rec["answer"])
        else:
            print("    匹配结果：未匹配到相关问题")
            print("    答案：%s" % rec["answer"])

    print("\n【五】提问记录列表（共 %d 条）" % len(session.records))
    print("-" * 68)
    for rec in session.records:
        print("  %2d. [%s] %s" % (rec["index"], rec["time"], rec["question"]))

    out = session.ask("退出")
    print("\n  输入「退出」-> 会话结束，本次共提问 %d 次" % out["count"])

    print("\n" + "=" * 68)
    print("命令行演示结束")
    print("=" * 68)

# ====================================================================
#  五、单元测试（--test）
# ====================================================================

class TestKnowledgeBase(unittest.TestCase):
    """针对知识库与匹配算法的单元测试。"""

    @classmethod
    def setUpClass(cls):
        cls.kb = KnowledgeBase(KNOWLEDGE_ITEMS)

    def test_question_count(self):
        """题目要求 15～20 个以上问题，本知识库共 30 个。"""
        self.assertGreaterEqual(len(self.kb.qa_dict), 15)
        self.assertEqual(len(self.kb.qa_dict), 30)

    def test_dict_structure(self):
        """知识库是以问题为键、答案为值的字典。"""
        self.assertIsInstance(self.kb.qa_dict, dict)
        for q, a in self.kb.qa_dict.items():
            self.assertTrue(isinstance(q, str) and q)
            self.assertTrue(isinstance(a, str) and a)

    def test_keywords_is_set_and_dedup(self):
        """核心关键词存进集合，重复的只保留一个。"""
        self.assertIsInstance(self.kb.all_keywords, set)
        # 各题关键词出现总次数（含重复）应不少于去重后的集合大小
        total = sum(len(item[3]) for item in KNOWLEDGE_ITEMS)
        self.assertLessEqual(len(self.kb.all_keywords), total)
        self.assertEqual(len(self.kb.all_keywords), len(set(self.kb.all_keywords)))
        # 确实存在被多个问题共用的关键词，说明去重是有效的
        self.assertLess(len(self.kb.all_keywords), total)

    def test_index_covers_all_questions(self):
        """每个问题都能在倒排索引里被找到。"""
        for qid in self.kb.id_to_question:
            hit = any(qid in ids for ids in self.kb.keyword_index.values())
            self.assertTrue(hit, "问题 %d 未进入任何分类索引" % qid)

    def test_extract_keywords(self):
        kw = self.kb.extract_keywords("卫生间地面用什么防水材料？")
        self.assertIn("卫生间", kw)
        self.assertIn("地面", kw)
        self.assertIn("防水材料", kw)

    def test_synonym(self):
        """口语说法「厕所」应被映射成规范关键词「卫生间」。"""
        kw = self.kb.extract_keywords("厕所墙面要做多高")
        self.assertIn("卫生间", kw)

    def test_synonym_years(self):
        """口语说法「多少年」「几年」应被映射成规范关键词「年限」，
        并能正确命中第 25 题「卫生间防水层能用多久？」。"""
        kw = self.kb.extract_keywords("防水层能用多少年")
        self.assertIn("年限", kw)
        self.assertIn("几年", SYNONYMS)
        r = self.kb.match("防水层能用多少年")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 25)

    def test_match_exact(self):
        r = self.kb.match("卫生间地面用什么防水材料？")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 1)

    def test_match_height(self):
        r = self.kb.match("卫生间墙面防水做多高")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 12)

    def test_match_times(self):
        r = self.kb.match("聚氨酯要涂刷几遍")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 9)

    def test_match_compare(self):
        r = self.kb.match("JS浆料和聚氨酯有什么区别")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 17)

    def test_match_low_temperature(self):
        r = self.kb.match("冬天能做防水吗")
        self.assertTrue(r["matched"])
        self.assertEqual(r["best"]["id"], 26)

    def test_no_match(self):
        r = self.kb.match("今天天气怎么样")
        self.assertFalse(r["matched"])
        self.assertEqual(r["answer"], NO_ANSWER)

    def test_best_has_max_intersection(self):
        """匹配度最高的问题，其交集元素个数必须不少于任何候选问题。"""
        r = self.kb.match("卫生间地面用什么防水材料")
        best_score = r["best"]["score"]
        for c in r["candidates"]:
            self.assertLessEqual(c["score"], best_score)

    def test_normalize(self):
        self.assertEqual(KnowledgeBase.normalize("卫生间，地面？"), "卫生间地面")


class TestQASession(unittest.TestCase):
    """针对会话与提问记录的单元测试。"""

    def setUp(self):
        self.session = QASession(KnowledgeBase(KNOWLEDGE_ITEMS))

    def test_records_is_list(self):
        self.assertIsInstance(self.session.records, list)
        self.assertEqual(len(self.session.records), 0)

    def test_records_grow(self):
        self.session.ask("卫生间地面用什么防水材料？")
        self.session.ask("闭水试验要做多久？")
        self.assertEqual(len(self.session.records), 2)
        self.assertEqual(self.session.records[0]["index"], 1)
        self.assertEqual(self.session.records[1]["index"], 2)

    def test_empty_input(self):
        out = self.session.ask("   ")
        self.assertEqual(out["type"], "empty")
        self.assertEqual(len(self.session.records), 0)

    def test_exit_word(self):
        self.session.ask("卫生间地面用什么防水材料？")
        out = self.session.ask("退出")
        self.assertEqual(out["type"], "exit")
        self.assertTrue(self.session.finished)
        self.assertEqual(out["count"], 1)
        self.assertEqual(len(self.session.records), 1)


def run_tests():
    print("=" * 68)
    print("运行单元测试")
    print("=" * 68)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestKnowledgeBase))
    suite.addTests(loader.loadTestsFromTestCase(TestQASession))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1

# ====================================================================
#  六、可视化交互界面
# ====================================================================

def launch_gui(driver=None):
    """启动可视化界面。

    driver 为可选回调，传入已创建好的窗口对象，便于自动化演示与截图；
    正常使用时保持默认 None 即可。
    """
    import tkinter as tk
    from tkinter import ttk, messagebox

    FONT = ("微软雅黑", 10)
    FONT_BOLD = ("微软雅黑", 10, "bold")
    FONT_TITLE = ("微软雅黑", 14, "bold")

    class App(tk.Tk):
        """主窗口：五个标签页。"""

        def __init__(self):
            super().__init__()
            self.kb = KnowledgeBase(KNOWLEDGE_ITEMS)
            self.session = QASession(self.kb)

            self.title("家庭防水工程智能问答系统  ——《软件开发技术基础》实验 3")
            self.geometry("1180x760")
            self.minsize(980, 640)
            self.configure(bg="#f2f4f7")

            self._build_header()
            self._build_notebook()
            self._build_status()
            self._fill_knowledge_tab()
            self._fill_keyword_tab()
            self._fill_index_tab()

        # ---------------- 顶部标题 ----------------
        def _build_header(self):
            head = tk.Frame(self, bg="#1f4e79", height=62)
            head.pack(fill="x")
            tk.Label(head, text="家庭防水工程智能问答系统", bg="#1f4e79", fg="white",
                     font=FONT_TITLE).pack(side="left", padx=18)
            st = self.kb.stats()
            tk.Label(head,
                     text="知识库 %d 题 ｜ 关键词 %d 个 ｜ 分类索引 %d 条"
                          % (st["问题数"], st["关键词总数"], st["分类索引条目数"]),
                     bg="#1f4e79", fg="#dbe7f3", font=FONT).pack(side="right", padx=18)

        # ---------------- 标签页 ----------------
        def _build_notebook(self):
            style = ttk.Style(self)
            try:
                style.theme_use("clam")
            except tk.TclError:
                pass
            style.configure("TNotebook.Tab", font=FONT, padding=(14, 6))

            self.nb = ttk.Notebook(self)
            self.nb.pack(fill="both", expand=True, padx=10, pady=(8, 4))

            self.tab_qa = tk.Frame(self.nb, bg="white")
            self.tab_kb = tk.Frame(self.nb, bg="white")
            self.tab_kw = tk.Frame(self.nb, bg="white")
            self.tab_idx = tk.Frame(self.nb, bg="white")
            self.tab_mat = tk.Frame(self.nb, bg="white")
            self.tab_rec = tk.Frame(self.nb, bg="white")

            self.nb.add(self.tab_qa, text="  智能问答  ")
            self.nb.add(self.tab_kb, text="  知识库  ")
            self.nb.add(self.tab_kw, text="  关键词集合  ")
            self.nb.add(self.tab_idx, text="  关键词分类  ")
            self.nb.add(self.tab_mat, text="  材料速查表  ")
            self.nb.add(self.tab_rec, text="  提问记录  ")

            self._build_qa_tab()
            self._build_kb_tab()
            self._build_kw_tab()
            self._build_idx_tab()
            self._build_mat_tab()
            self._build_rec_tab()

        # ---------------- 1. 智能问答 ----------------
        def _build_qa_tab(self):
            f = self.tab_qa

            tip = tk.Label(f, text="请输入您想了解的家庭防水问题，输入「退出」结束本次会话。",
                           bg="white", fg="#555555", font=FONT, anchor="w")
            tip.pack(fill="x", padx=14, pady=(12, 6))

            body = tk.Frame(f, bg="white")
            body.pack(fill="both", expand=True, padx=14)

            # 左：对话区
            left = tk.Frame(body, bg="white")
            left.pack(side="left", fill="both", expand=True)
            tk.Label(left, text="对话区", bg="white", font=FONT_BOLD,
                     fg="#1f4e79", anchor="w").pack(fill="x")
            self.chat = tk.Text(left, font=FONT, wrap="char", bg="#fbfcfd",
                                relief="solid", bd=1, padx=10, pady=8)
            self.chat.pack(fill="both", expand=True, pady=(4, 0))
            self.chat.tag_configure("q", foreground="#1f4e79", font=FONT_BOLD)
            self.chat.tag_configure("a", foreground="#222222")
            self.chat.tag_configure("miss", foreground="#c0392b")
            self.chat.tag_configure("sys", foreground="#888888")
            self.chat.configure(state="disabled")

            # 右：匹配过程
            right = tk.Frame(body, bg="white", width=340)
            right.pack(side="right", fill="y", padx=(12, 0))
            right.pack_propagate(False)
            tk.Label(right, text="匹配过程（关键词交集）", bg="white", font=FONT_BOLD,
                     fg="#1f4e79", anchor="w").pack(fill="x")
            self.detail = tk.Text(right, font=FONT, wrap="char", bg="#fbfcfd",
                                  relief="solid", bd=1, padx=10, pady=8, width=40)
            self.detail.pack(fill="both", expand=True, pady=(4, 0))
            self.detail.configure(state="disabled")

            # 底部输入
            bar = tk.Frame(f, bg="white")
            bar.pack(fill="x", padx=14, pady=12)
            tk.Label(bar, text="您的问题：", bg="white", font=FONT).pack(side="left")
            self.entry = ttk.Entry(bar, font=FONT)
            self.entry.pack(side="left", fill="x", expand=True, padx=(6, 8))
            self.entry.bind("<Return>", lambda _e: self._on_ask())
            self.btn_ask = ttk.Button(bar, text="提问", command=self._on_ask)
            self.btn_ask.pack(side="left")
            ttk.Button(bar, text="清空对话", command=self._clear_chat).pack(side="left", padx=6)
            ttk.Button(bar, text="结束会话", command=self._on_finish).pack(side="left")

            # 常用问题快捷按钮
            quick = tk.Frame(f, bg="white")
            quick.pack(fill="x", padx=14, pady=(0, 12))
            tk.Label(quick, text="示例问题：", bg="white", fg="#666666",
                     font=FONT).pack(side="left")
            for q in DEMO_QUESTIONS[:6]:
                ttk.Button(quick, text=q, command=lambda s=q: self._fill_and_ask(s)
                           ).pack(side="left", padx=3)

            self._append_chat("sys", "系统：您好！我是家庭防水工程问答助手，"
                                     "知识库共收录 %d 个常见问题。请在下方输入您的问题。\n"
                                     % len(self.kb.qa_dict))

        # ---------------- 2. 知识库 ----------------
        def _build_kb_tab(self):
            f = self.tab_kb
            tk.Label(f, text="知识库以字典存储：问题为键，答案为值。点击某一行查看完整答案。",
                     bg="white", fg="#555555", font=FONT, anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 6))

            cols = ("id", "question", "keywords")
            self.kb_tree = ttk.Treeview(f, columns=cols, show="headings", height=14)
            self.kb_tree.heading("id", text="编号")
            self.kb_tree.heading("question", text="问题")
            self.kb_tree.heading("keywords", text="核心关键词")
            self.kb_tree.column("id", width=60, anchor="center")
            self.kb_tree.column("question", width=380, anchor="w")
            self.kb_tree.column("keywords", width=520, anchor="w")
            self.kb_tree.pack(fill="both", expand=True, padx=14)
            self.kb_tree.bind("<<TreeviewSelect>>", self._on_kb_select)

            tk.Label(f, text="答案：", bg="white", font=FONT_BOLD, fg="#1f4e79",
                     anchor="w").pack(fill="x", padx=14, pady=(10, 2))
            self.kb_answer = tk.Text(f, font=FONT, wrap="char", height=5,
                                     bg="#fbfcfd", relief="solid", bd=1, padx=10, pady=6)
            self.kb_answer.pack(fill="x", padx=14, pady=(0, 12))
            self.kb_answer.configure(state="disabled")

        def _fill_knowledge_tab(self):
            for qid, question, _answer, keywords in self.kb.items:
                self.kb_tree.insert("", "end", iid=str(qid), values=(
                    qid, question, "、".join(keywords)))

        def _on_kb_select(self, _event=None):
            sel = self.kb_tree.selection()
            if not sel:
                return
            qid = int(sel[0])
            question = self.kb.id_to_question[qid]
            self.kb_answer.configure(state="normal")
            self.kb_answer.delete("1.0", "end")
            self.kb_answer.insert("1.0", self.kb.qa_dict[question])
            self.kb_answer.configure(state="disabled")

        # ---------------- 3. 关键词集合 ----------------
        def _build_kw_tab(self):
            f = self.tab_kw
            tk.Label(f, text="全部问题的核心关键词汇总进一个集合（set），重复的关键词自动去重。",
                     bg="white", fg="#555555", font=FONT, anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 6))
            self.kw_text = tk.Text(f, font=FONT, wrap="char", bg="#fbfcfd",
                                   relief="solid", bd=1, padx=12, pady=10)
            self.kw_text.pack(fill="both", expand=True, padx=14, pady=(0, 12))
            self.kw_text.configure(state="disabled")

        def _fill_keyword_tab(self):
            st = self.kb.stats()
            self.kw_text.configure(state="normal")
            self.kw_text.delete("1.0", "end")
            self.kw_text.insert("end", "关键词总数：%d 个（去重后）    " % st["关键词总数"])
            self.kw_text.insert("end", "平均每题关键词数：%s 个\n" % st["平均每题关键词数"])
            self.kw_text.insert("end", "-" * 62 + "\n")
            # 每行排 4 个关键词，编号连续；中文按 2 个字符宽度补齐，保证列对齐
            def _width(s):
                return sum(2 if ord(c) > 127 else 1 for c in s)

            kws = sorted(self.kb.all_keywords)
            per_row = 4
            col_w = 20
            for i in range(0, len(kws), per_row):
                cells = []
                for j, kw in enumerate(kws[i:i + per_row], i + 1):
                    label = "%d.%s" % (j, kw)
                    cells.append(label + " " * max(1, col_w - _width(label)))
                self.kw_text.insert("end", "".join(cells).rstrip() + "\n")
            self.kw_text.configure(state="disabled")

        # ---------------- 4. 关键词分类 ----------------
        def _build_idx_tab(self):
            f = self.tab_idx
            tk.Label(f, text="按关键词建立倒排索引：关键词 -> 含该关键词的问题编号，"
                             "用于缩小候选范围、优化查询效率。",
                     bg="white", fg="#555555", font=FONT, anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 6))

            body = tk.Frame(f, bg="white")
            body.pack(fill="both", expand=True, padx=14, pady=(0, 12))

            left = tk.Frame(body, bg="white")
            left.pack(side="left", fill="y")
            self.idx_tree = ttk.Treeview(left, columns=("kw", "n"), show="headings", height=18)
            self.idx_tree.heading("kw", text="关键词")
            self.idx_tree.heading("n", text="问题数")
            self.idx_tree.column("kw", width=180, anchor="w")
            self.idx_tree.column("n", width=70, anchor="center")
            self.idx_tree.pack(fill="y", expand=True)
            self.idx_tree.bind("<<TreeviewSelect>>", self._on_idx_select)

            right = tk.Frame(body, bg="white")
            right.pack(side="left", fill="both", expand=True, padx=(12, 0))
            tk.Label(right, text="该关键词下的问题：", bg="white", font=FONT_BOLD,
                     fg="#1f4e79", anchor="w").pack(fill="x")
            self.idx_text = tk.Text(right, font=FONT, wrap="char", bg="#fbfcfd",
                                    relief="solid", bd=1, padx=10, pady=8)
            self.idx_text.pack(fill="both", expand=True, pady=(4, 0))
            self.idx_text.configure(state="disabled")

        def _fill_index_tab(self):
            for kw in sorted(self.kb.keyword_index):
                ids = self.kb.keyword_index[kw]
                self.idx_tree.insert("", "end", iid=kw, values=(kw, len(ids)))

        def _on_idx_select(self, _event=None):
            sel = self.idx_tree.selection()
            if not sel:
                return
            kw = sel[0]
            ids = self.kb.keyword_index.get(kw, [])
            self.idx_text.configure(state="normal")
            self.idx_text.delete("1.0", "end")
            self.idx_text.insert("end", "关键词「%s」共关联 %d 个问题：\n\n" % (kw, len(ids)))
            for qid in ids:
                self.idx_text.insert("end", "  %2d. %s\n" % (qid, self.kb.id_to_question[qid]))
            self.idx_text.configure(state="disabled")

        # ---------------- 5. 材料速查表 ----------------
        def _build_mat_tab(self):
            f = self.tab_mat
            tk.Label(f, text="附：常用防水材料速查表（通用施工常识，"
                             "具体以产品说明书及现行标准为准）。",
                     bg="white", fg="#555555", font=FONT, anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 6))
            cols = ("part", "material", "method")
            tree = ttk.Treeview(f, columns=cols, show="headings", height=10)
            tree.heading("part", text="部位")
            tree.heading("material", text="推荐材料")
            tree.heading("method", text="关键做法")
            tree.column("part", width=140, anchor="w")
            tree.column("material", width=440, anchor="w")
            tree.column("method", width=420, anchor="w")
            tree.pack(fill="both", expand=True, padx=14, pady=(0, 12))
            for row in MATERIAL_TABLE:
                tree.insert("", "end", values=row)

        # ---------------- 6. 提问记录 ----------------
        def _build_rec_tab(self):
            f = self.tab_rec
            tk.Label(f, text="本次会话的全部提问按顺序存入列表。",
                     bg="white", fg="#555555", font=FONT, anchor="w"
                     ).pack(fill="x", padx=14, pady=(12, 6))
            cols = ("index", "time", "question", "result")
            self.rec_tree = ttk.Treeview(f, columns=cols, show="headings", height=14)
            self.rec_tree.heading("index", text="序号")
            self.rec_tree.heading("time", text="时间")
            self.rec_tree.heading("question", text="提问内容")
            self.rec_tree.heading("result", text="匹配结果")
            self.rec_tree.column("index", width=60, anchor="center")
            self.rec_tree.column("time", width=90, anchor="center")
            self.rec_tree.column("question", width=520, anchor="w")
            self.rec_tree.column("result", width=330, anchor="w")
            self.rec_tree.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        # ---------------- 状态栏 ----------------
        def _build_status(self):
            self.status = tk.Label(self, text="就绪", bg="#e8ebf0", fg="#333333",
                                   font=FONT, anchor="w", padx=14, pady=4)
            self.status.pack(fill="x", side="bottom")

        # ---------------- 公共方法 ----------------
        def _append_chat(self, tag, text):
            self.chat.configure(state="normal")
            self.chat.insert("end", text, tag)
            self.chat.see("end")
            self.chat.configure(state="disabled")

        def _set_detail(self, text):
            self.detail.configure(state="normal")
            self.detail.delete("1.0", "end")
            self.detail.insert("1.0", text)
            self.detail.configure(state="disabled")

        def _fill_and_ask(self, q):
            self.entry.delete(0, "end")
            self.entry.insert(0, q)
            self._on_ask()

        def _clear_chat(self):
            self.chat.configure(state="normal")
            self.chat.delete("1.0", "end")
            self.chat.configure(state="disabled")
            self._set_detail("")
            self.status.configure(text="对话已清空")

        def _on_ask(self):
            if self.session.finished:
                messagebox.showinfo("提示", "本次会话已结束，请点击「重新开始」。")
                return
            text = self.entry.get().strip()
            out = self.session.ask(text)

            if out["type"] == "empty":
                self.status.configure(text="请输入问题内容")
                return

            if out["type"] == "exit":
                self._append_chat("sys", "\n系统：您输入了「退出」，本次会话结束，"
                                         "共提问 %d 次。\n" % out["count"])
                self.entry.delete(0, "end")
                self.entry.configure(state="disabled")
                self.btn_ask.configure(state="disabled")
                self.status.configure(text="会话已结束，共提问 %d 次" % out["count"])
                return

            rec = out["record"]
            result = out["result"]

            self._append_chat("q", "\n问：%s\n" % rec["question"])
            if rec["matched"]:
                self._append_chat("a", "答：%s\n" % rec["answer"])
            else:
                self._append_chat("miss", "答：%s\n" % rec["answer"])
            self._append_chat("sys", "    —— 匹配问题 %s，交集 %d 个\n"
                                     % (rec["matched_id"] or "无", rec["score"]))

            # 匹配过程
            lines = []
            lines.append("用户问题：\n  %s\n" % rec["question"])
            lines.append("提取到的关键词集合（%d 个）：\n  %s\n"
                         % (len(rec["user_keywords"]),
                            "、".join(rec["user_keywords"]) or "（无）"))
            lines.append("候选问题（由倒排索引得到）：\n")
            if result["candidates"]:
                for i, c in enumerate(result["candidates"][:5], 1):
                    lines.append("  %d. [%d] %s\n      交集 %d 个：%s\n"
                                 % (i, c["id"], c["question"], c["score"],
                                    "、".join(c["hits"])))
            else:
                lines.append("  （无候选问题）\n")
            lines.append("\n匹配结论：\n")
            if rec["matched"]:
                lines.append("  交集元素最多的是第 %d 题，匹配度最高。\n" % rec["matched_id"])
            else:
                lines.append("  没有任何问题与用户关键词产生交集，判定为未匹配。\n")
            self._set_detail("".join(lines))

            self.rec_tree.insert("", "end", values=(
                rec["index"], rec["time"], rec["question"],
                ("匹配第 %d 题，交集 %d 个" % (rec["matched_id"], rec["score"]))
                if rec["matched"] else "未匹配"))

            self.entry.delete(0, "end")
            self.status.configure(text="已提问 %d 次" % len(self.session.records))

        def _on_finish(self):
            if self.session.finished:
                return
            self._on_ask_exit()

        def _on_ask_exit(self):
            self.session.ask("退出")
            self._append_chat("sys", "\n系统：本次会话结束，共提问 %d 次。\n"
                                     % len(self.session.records))
            self.entry.configure(state="disabled")
            self.btn_ask.configure(state="disabled")
            self.status.configure(text="会话已结束，共提问 %d 次" % len(self.session.records))

    app = App()
    if driver is not None:
        app.after(300, lambda: driver(app))
    app.mainloop()


# ====================================================================
#  七、程序入口
# ====================================================================

def main():
    """程序入口：带 --console 走命令行演示，--test 运行单元测试，否则启动界面。"""
    if "--console" in sys.argv:
        console_demo()
    elif "--test" in sys.argv:
        sys.exit(run_tests())
    else:
        launch_gui()


if __name__ == "__main__":
    main()
