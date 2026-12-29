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
        "推荐聚合物水泥基防水涂料（JS 防水浆料）或聚氨酯防水涂料。住宅卫生间最常用 JS 防水浆料，"
        "对基层粘结好、可直接贴砖；对耐水、耐变形要求高的部位可选聚氨酯防水涂料。",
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
        "地下室受外部水压和返潮双重作用，主体防水应做在结构外侧（外防外贴）。"
        "仅做室内迎水面时，用高强水泥基柔性防水涂料或环氧类防水涂料，施工前务必保证基层干燥。",
        ("地下室", "防水材料", "外防外贴", "返潮"),
    ),
    (
        6,
        "屋面用什么防水材料？",
        "可选聚氨酯防水涂料、改性沥青防水卷材或聚合物水泥基防水涂料。"
        "上人屋面建议在防水层上做耐磨保护层；平屋面注意排水坡度和天沟、雨水口的清洁与密封。",
        ("屋面", "防水材料", "改性沥青", "卷材", "保护层"),
    ),
    (
        7,
        "墙面（卫生间等湿区）用什么防水材料？",
        "室内湿区墙面首选 JS 防水浆料，粘结好、环保、可直接贴砖。"
        "外墙则建议用硅烷/硅氧烷浸渍型防水剂或外墙丙烯酸乳液防水涂料。",
        ("墙面", "湿区", "防水材料", "JS"),
    ),
    (
        8,
        "聚合物水泥基防水浆料需要涂刷几遍？",
        "一般 2～3 遍，每遍交叉涂刷（纵横方向交替）。上一遍表干不粘手（约 4～8 小时，视温湿度）"
        "后再涂下一遍，总涂膜厚度满足要求。",
        ("聚合物水泥基", "JS", "浆料", "涂刷", "几遍", "遍数", "交叉涂刷"),
    ),
    (
        9,
        "聚氨酯防水涂料需要涂刷几遍？",
        "一般 2～3 遍，同样交叉涂刷。每遍用量不宜过大，避免一次涂太厚导致起泡、固化不均、膜厚不均。",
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
        "堵住地漏，蓄水深度 10～20mm，蓄水时间不少于 24 小时（建议 48 小时），"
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
        "外墙用浸渍型防水剂（硅烷/硅氧烷）或外墙丙烯酸乳液防水涂料；"
        "外墙裂缝先用外墙柔性密封胶填缝处理，再整体涂刷防水涂料。",
        ("外墙", "防水材料", "裂缝", "密封胶"),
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
    ("卫生间地面/墙面", "JS 防水浆料（或聚氨酯）", "2～3 遍交叉涂刷，淋浴区墙面≥2.0m，管根附加层，闭水≥24h"),
    ("厨房地面", "JS 防水浆料", "墙根上翻≥300mm"),
    ("阳台", "聚氨酯 / 聚合物水泥基涂料", "做排水坡度，雨封阳台重点做"),
    ("地下室", "外防外贴；室内迎水面用柔性水泥基/环氧涂料", "先保证基层干燥"),
    ("屋面/露台", "聚氨酯 / 改性沥青卷材", "上人屋面加保护层"),
    ("外墙", "浸渍防水剂 / 丙烯酸乳液涂料", "先补缝再整体涂刷"),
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

