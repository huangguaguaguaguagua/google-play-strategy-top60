#!/usr/bin/env python3
"""Publish the December 29 editorial, from the two independent chart snapshots."""

import base64
from collections import Counter
from datetime import datetime
import io
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from PIL import Image
from daily_update_20261229 import DATE, STAMP, PREV, BASELINE


NEWS = [
    ("IP / 联盟4X", "2026-12-02", "《权力的游戏：征服》进入英雄活动窗口", "官方排期显示，25–27日王座战结束后，28–30日接续 Heroes of the Great Game；1月1–3日另有 Dragon’s Delight。", "iOS 升25位到第23、Android 降15位到第55。两端相反，不能用同一活动直接解释两边榜位。", "Game of Thrones: Conquest 官方", "https://www.gotconquest.com/news/2026/12/02/december-preview-aegons-conquest-7/"),
    ("城建战术 / 回流", "2026-12-01", "Boom Beach 第95季 Warships 开启", "Supercell 官方日历：烟花巨蟹之后，第95季 Warships 于12月28日开启，持续至1月17日。", "iOS 回榜第49。战舰赛季和节日挑战紧邻，观察连续留榜才能区分赛季信号与短期截线波动。", "Supercell 官方", "https://supercell.com/en/games/boombeach/blog/blog/this-december-on-boom-beach-2026/"),
    ("合成塔防 / 跨年活动", "2026-12-28", "Kingdom Guard 开放新年水晶屋", "12月28日美国区版本说明列出12月28日至1月3日水晶屋，并提高两款既有城堡皮肤的战力加成。", "iOS 回榜第54，为可以跟踪的活动窗口；观察奖励与属性调整是否对应持续留榜，暂不能归因。", "Kingdom Guard 美国区 App Store", "https://apps.apple.com/us/app/kingdom-guard-tower-defense-td/id1570095804"),
    ("生存城建 / 休闲玩法", "2026-12-17", "Tiles Survive! 预告 Gem Pop，同时调整核能阶段", "美国区版本说明预告配对小游戏 Gem Pop，并调整核电站、核燃料教学和战报星级展示；未列 Gem Pop 开放日期。", "两端分别升至第26、第29。休闲入口与城建后期养成同时更新，不能从榜位区分哪个更重要。", "Tiles Survive! 美国区 App Store", "https://apps.apple.com/us/app/tiles-survive/id6738109752"),
    ("IP / 节日兑换", "2026-12-18", "Dragonfire 冬宴商店进入收尾", "官方冬宴排期为12月24–31日，搜集 Winter’s Charms 后可在限时市集兑换，库存每日刷新。", "iOS 从第33回升至第28、Android 从第41降至第44；与 Conquest 一样，本次两端方向相反。", "Game of Thrones: Dragonfire 官方", "https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("战棋 / 赛季", "2026-12-18", "Tacticus 第三季 Crusade 排期12月29日", "美国区版本历史确认第三季将在29日开始，主角为黑色圣堂 Chaplain Grimaldus；节日商店及角色活动已分别于25、27日先开。", "iOS 从第37降至第43；榜单截取与第三季开始同日，须用下一份有效榜验证，不能把降幅归给新赛季。", "Tacticus 美国区 App Store", "https://apps.apple.com/us/app/warhammer-40-000-tacticus/id1599937506"),
    ("城建4X / 活动结算", "2026-12-22", "Kingshot 冬日礼品商店将关闭", "Winter Wishes 任务窗口在28日结束，礼品商店兑换持续至29日23:59 UTC；两者不是同一截止点。", "Kingshot 双端仍第1。下一份榜可检验任务关闭后的榜首稳定度，再观察兑换截止后的走势。", "Century Games 官方", "https://www.centurygames.com/kingshot-event-preview/"),
    ("卡组策略 / 新单位", "2026-12-24", "Draft Showdown 继续验证化石召唤单位", "美国区版本说明预告27日上线 Discosaurus：在对局中收集头、躯干和尾部化石后完成召唤。", "昨日双端改善未继续同向；今天 Android 升至第46、iOS 从第27回至第31。", "Draft Showdown 美国区 App Store", "https://apps.apple.com/us/app/draft-showdown/id6743368869"),
    ("联盟经营 / 官方内容", "2026-12-28", "Lordrush 用联盟选择制作社区内容", "Century Games 官方社区帖围绕留在旧联盟还是加入第一联盟向玩家提问，没有公布新玩法或商业活动。", "产品在 Android 第8、iOS 第9。内容反映厂商在展示联盟关系，不能用来估计玩家留存或付费贡献。", "Century Games 官方", "https://www.centurygames.com/lordrush-what-would-you-do/"),
    ("新品 / 商店预订", "2026-12-29", "Mini Warriors: Conquest 美国区预订日期待复核", "美国区 Apple Lookup 当前给出2027年1月5日；较早缓存的商店预订页曾列12月28日。版本说明尚无正式上线记录。", "观察以放置成长和阵容克制为卖点的新品何时实际开放下载；未进入本次双榜，不记作已上线或已经延期定案。", "Apple 美国区 Lookup（核对日）", "https://itunes.apple.com/lookup?id=6781582878&country=us"),
]

NOTES = {
    "googlePlay": {
        "com.tap4fun.kissofwar.googleplay": "回到第59；同产品iOS从第50退到第58，两端都临截线。未找到解释Android回榜的明确活动证据。",
        "com.wondergames.warpath.gp": "由第59掉出；官方上架字段和旧在榜记录有冲突，不能把退出解读为新游首发衰减。",
        "com.wb.goog.got.conquest": "由第40退到第55，而iOS从第48升到第23。两店方向相反，英雄活动同期但原因未确认。",
        "com.YoStarEN.Arknights": "由第48升到第42，为本次Android留榜产品最大升幅；不能从单份快照归给特定卡池。",
        "com.im30.ROE.gp": "由第42升到第37；iOS版同日回到第53。两边独立销售主体和排名分别核验。",
        "com.funplus.ts.global": "由第29升到第26，iOS也升至第29；Gem Pop是已预告的新入口，实际开放时点未公布。",
        "com.QuestLab.DraftWar": "由第49升到第46，iOS却从第27退到第31；化石单位上线窗口不足以解释两端分化。",
        "com.wb.goog.hotd.socialstrategy": "由第41退到第44，iOS反向升至第28；冬宴仍开放，不宜写成双端活动峰值。",
        "com.wireless.defenseland": "由第54退到第58，同名iOS版却升至第34；Android这次有榜尾风险，不能归纳为塔防全端走弱。",
        "com.bw.ud.googleplay": "由第57升到第54；同名iOS从第30降到第42，跨端差距从27位缩至12位。",
    },
    "ios": {
        "672150402": "回榜第49。官方第95季战舰开启与榜位同窗，暂无法拆分节日活动和新赛季的作用。",
        "1411917616": "回榜第53，Android同日升至第37；23日iOS版本说明仅列性能与修复，没有可归因的大内容。",
        "1570095804": "回榜第54；水晶屋及皮肤属性调整均见28日公告。待比较1月3日前后的留榜情况。",
        "1479198816": "回榜第57，上一版本主要为修复和优化；仍在尾部，未发现可解释回榜的新增重大节点。",
        "1071976327": "自第52掉出；不能仅用产品名中的Dune联动断定IP效力下降。",
        "859204347": "昨日第58、今日掉出，暂未形成连续在榜；北美节庆城镇的运营仍在窗口内。",
        "6772922295": "由第59掉出，符合昨日提出的榜尾风险；同店上架仍在90天窗口，但今日已不满足在榜条件。",
        "6761033889": "第54→第60→掉榜，仍处首发验证。公开快照不能推断付费规模或未来回榜。",
        "1035712810": "从第48升至第23，是iOS最大升幅；英雄活动跨越这两份快照，但Android反向走弱。",
        "6738109752": "从第42升至第29，与Android同向；上架字段仍与更早同ID在榜记录冲突，不代表首发上涨。",
        "1642607669": "从第33回至第28，Android却继续下探；冬宴兑换未结束，先记作iOS反弹。",
        "6447612873": "从第30跌至第42，仍高于前一轮第57；昨日跳涨已部分回吐，不能断言活动峰值。",
        "852912420": "从第36退到第47；没有核实哪一项召唤或运营变化足以解释这次下行。",
        "1181774280": "回榜次日由第45退到第56；Book XI 是已核验版本节点，不等于已经建立持续回流。",
        "1599937506": "从第37退至第43；第三季 Crusade 排期与今日同日，后续快照比当前榜更有验证价值。",
        "6476261995": "从第54回到第48但Android仍榜外；昨日双端走弱的信号没有延续成同步下行。",
        "1662335371": "升到第34，Android跌到第58；这次塔防单品方向分化，先按平台观察。",
        "6743368869": "从第27退至第31但仍留榜，Android反升至第46；化石单位效果仍待验证。",
    },
}

COMPANY = {
    "com.tap4fun.kissofwar.googleplay": ("Tap4fun (Hong Kong) Limited / Tap4fun", "成都尼毕鲁科技（Tap4fun产品体系）", "已确认产品体系", "Google直连列香港店铺发行主体；Tap4fun官方产品目录明确收录Kiss of War。", "https://www.tap4fun.com/en"),
    "672150402": ("Supercell Oy / Tencent-led consortium", "Supercell（腾讯牵头财团控股）", "已确认", "Apple Lookup销售主体为Supercell Oy；腾讯牵头财团取得控制权，产品继续由Supercell运营。", "https://group.softbank/en/news/press/20160621"),
    "1411917616": ("Make Time More Interesting Network Limited / IM30", "Make Time More Interesting Network Limited（iOS销售主体）／北京龙创悦动（IM30产品体系）", "已核验销售主体和产品体系；法律关系未确认", "美国区Apple Lookup销售主体和开发者均为Make Time More Interesting Network Limited，并链接IM30官网。旧记录中的Long Tech Network Limited不再作为该iOS版当前销售主体；两法律主体具体关系未确认。", "https://itunes.apple.com/lookup?id=1411917616&country=us"),
    "1570095804": ("TAP4FUN (HONGKONG) LIMITED / Tap4fun", "成都尼毕鲁科技（Tap4fun产品体系）", "已确认产品体系", "Apple Lookup列香港销售主体；Tap4fun官网产品目录收录本作，不能仅以相似塔防标题合并别作。", "https://www.tap4fun.com/en"),
    "1479198816": ("River Game HK Limited / RiverGame", "北京江娱互动（RiverGame产品体系）", "已确认产品体系", "Apple Lookup列River Game HK Limited并链接RiverGame官网，官方产品资料收录本作；不将香港销售主体和Top Lords的GAME SPARK等同。", "https://www.rivergame.net/zh/about.html"),
    "1465860096": ("TAP4FUN (HONGKONG) LIMITED / Tap4fun", "成都尼毕鲁科技（Tap4fun产品体系）", "已确认产品体系", "美国区Apple店铺列香港销售主体；Tap4fun官方产品目录收录Kiss of War。只用本店卖家字段描述iOS发行。", "https://www.tap4fun.com/en"),
}

LIFECYCLE = {
    "1570095804": (2, "12月28日商店说明确认水晶屋排期和两款城堡外观属性调整；这是成熟期运营节点，尚无证据认定结构性转折。"),
    "672150402": (1, "Supercell日历将烟花巨蟹和第95季 Warships 分列，后者12月28日开始。回榜与排期同窗，不能确定何者主导。"),
    "1035712810": (0, "官方12月28–30日英雄活动紧接王座战；iOS大升、Android回落，不据同一节点作双端因果归因。"),
    "com.wb.goog.got.conquest": (0, "官方12月28–30日英雄活动紧接王座战；Android降至第55，与iOS反向。没有可验证的投放或服内收入拆分。"),
    "6738109752": (3, "12月17日美国App Store版本预告 Gem Pop，并更新核能扩建指引。小游戏未列确切生效时间，不与今天双端上升写成因果。"),
    "com.funplus.ts.global": (3, "同产品12月17日iOS版本说明预告Gem Pop及核能阶段优化，Android具体上线时点需以本店版本为准。"),
}

WATCH = {
    "1035712810": "观察英雄活动12月30日结束后是否仍在iOS前30；单次大幅上升不能作为联盟回流的证据。",
    "com.wb.goog.got.conquest": "复查英雄活动结束后的两份Android快照：若仍在第50名后且iOS守在前30，按渠道分化记录，不推断共同活动峰值。",
    "1570095804": "比较水晶屋1月3日关闭前后是否连续留榜；公开排名不足以拆出水晶屋与皮肤属性调整的贡献。",
    "672150402": "未来两份有效iOS快照若连续留在前50，再观察第95季结束和节日奖励退场是否对应不同变化。",
    "6738109752": "先等Gem Pop开放时间明确，再看它与核能阶段更新是否分别对应后续两店名次；当前优先验证前30留榜。",
    "com.funplus.ts.global": "未来两份Android榜先验前30留榜；没有本店Gem Pop开放记录前，不把iOS版本预告当作Android归因。",
}

TURNING = {
    "Last Human: Final Stand": "Google Play记录8月19日上架，10月19日有商品页更新；公开说明未确认之后有改变产品阶段的重大系统转折。",
    "Last Shelter: War Z": "Google美国区8月26日版本加入联盟玩法与Doomsday Transport；这是当时可核验的内容节点，不能解释12月榜位，未发现近期重大结构性转折。",
    "Sea War: Uboat Raid": "未发现可确认的近期重大转折。潜艇短局与基地长线是持续存在的两个产品层次；两端名次每期独立记录，不用作运营节点的因果证据。",
    "Infinity Kingdom": "官方12月8日预告3.0.2于12月11日上线，包含Warfront Breakthrough、队伍预设与活动调整；新模式和编队工具可核验，其后榜位贡献未证实。",
    "Draft Showdown": "12月24日版预告27日开放Discosaurus；需集齐头、躯干与尾巴化石才可召唤，给对局加入多步收集决策。两端表现分化，不能量化新单位贡献。",
    "RAID: Shadow Legends": "2019年首发用高规格角色美术和冠军收集区别于轻量卡牌，之后加入实时竞技场。8月19日至11月10日的Echoes of Oz联动已结束，不用于解释12月位移。",
    "The Battle Cats": "PONOS于11月26日开启PAC-MAN联动，提供限定角色及关卡，是长期运营中可核验的IP节点；未发现与当前榜次同步的产品转折。",
    "Puzzles & Chaos: Frozen Castle": "未发现可确认的近期重大转折。冰封奇幻包装区分同类产品，但不能凭相邻榜位判断三消入口或联盟运营发生变化。",
    "Summoners War": "12月10日开发者说明公布迷你游戏广场、内容减负与计划2027年1月生效的竞技场调整；公布不等于已实装，不能据此解释当前榜位。",
    "Rise of Castles: Fire and War": "美国iOS 12月23日版本仅列优化和修复。12月29日回到iOS第53、Android同产品第37；这不是已证实的版本拉升。",
    "Bloons TD 6": "10月6日57.0版加入Sniper Paragon S.P.I.D.E.R. Monkey、社区地图Ship Capture及平衡调整；属于成熟期内容扩充，不作为12月回榜的已知原因。",
    "Idle Heroes - Idle Games": "DHGames官方发展史记录2018年进入83个国家畅销TOP10、在37个国家登顶。2026年十周年仍用登录和回归机制，未发现近期结构性转折。",
    "Boom Beach: War Strategy Game": "特遣队行动把单人异步掠夺扩展到协作；Warships 在主基地外增加独立赛季科技树与配对。2026年夏季HQ29和驻防扩展是既有版本节点，不解释年底回榜。",
}

CLOSING = [
    ("判断", "权游两款产品都出现跨端分化", "Conquest 在英雄期 iOS 升至第23、Android 退至第55；Dragonfire 在冬宴期间 iOS 回到第28、Android 退至第44。不能把同向的iOS波动当作整个IP或两个活动在双端的效果。"),
    ("判断", "塔防与海战出现可跟踪的回榜，不能泛化", "Boom Beach 的赛季重开与回榜同窗；Kingdom Guard 回榜时水晶屋开放，但 Raid Rush 双端方向相反，Sea War 也回吐部分 iOS 涨幅。按具体活动和商店分开比较。"),
    ("判断", "头部稳定，iOS的中后段轮换更快", "Kingshot 和 Whiteout Survival 稳居两店前二。iOS 4进4出、同位6款，Android 1进1出、同位21款。Tiles Survive! 在两端同时进入前30，Gem Pop与核能说明提供后续验证线索，不等于已解释涨幅。"),
    ("关注", "12月30日至1月4日：对照两个权游活动的截止点", "分店比较 Conquest 30日英雄期结束、Dragonfire 31日冬宴结束后的排名；若仍不同向，不解释成同一个IP峰值。"),
    ("关注", "未来两份有效快照：看Boom Beach与复归塔防能否留榜", "Boom Beach 若连续位于前50，再对照战舰赛季；Kingdom Guard 对比1月3日水晶屋结束前后，同步检查 Raid Rush Android 是否再次跌到尾部。"),
    ("关注", "未来两份有效快照：区分双端增量与截线波动", "跟踪 Tiles Survive! 能否双端持续在前30，待版本明确后再讨论 Gem Pop；复查 Draft Showdown iOS 能否守住前35，以及 Android 能否持续在前50。"),
]


FIRST_SEEN = set()
DEVELOPMENT = {}
COMPANY_EXTRA = {}


def load(path):
    return json.loads(Path(path).read_text())


def save(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def verify_icon(uri):
    mime, encoded = uri.split(",", 1)
    assert mime == "data:image/webp;base64"
    with Image.open(io.BytesIO(base64.b64decode(encoded, validate=True))) as image:
        image.verify()


def summary_for(gs, ins):
    return (f"较12月28日，Google Play 1进1出、{gs['unchangedRanks']}款同位；iOS 4进4出、{ins['unchangedRanks']}款同位。"
            "Conquest iOS #48→#23、Android #40→#55；Tiles Survive! 双端升至前30；Kingshot与Whiteout Survival 双端稳居前二。"
            f"两店{BASELINE}精确基准均有效：Android新品{gs['newRelease90d']}、飙升{gs['surge90d']}；iOS新品{ins['newRelease90d']}、飙升{ins['surge90d']}。")


def build_platform(store, prefix, key, directory, manifest):
    games, old = (load(f"data/{prefix}games-{stamp}.json") for stamp in (STAMP, PREV))
    snapshot = load(f"data/history/{directory}/{DATE}.json")
    baseline_file = Path(f"data/history/{directory}/{BASELINE}.json")
    baseline_available = baseline_file.exists()
    baseline = load(baseline_file) if baseline_available else {"store":directory,"country":"US","rankings":[]}
    now, prev = ({str(g[key]): g for g in rows} for rows in (games, old))
    r90 = {str(g[key]): g["rank"] for g in baseline["rankings"]}
    assert len(now) == len(prev) == 60 and len(r90) == (60 if baseline_available else 0)
    assert list(now) == [str(g[key]) for g in snapshot["rankings"]]
    assert [g["rank"] for g in games] == list(range(1, 61))
    assert all(s["store"] == directory and s["country"] == "US" for s in (snapshot, baseline))
    assert snapshot["dataDate"] == DATE
    images = {}
    for part in load(manifest)["files"]:
        images.update(load(f"assets/{part}"))
    trends = load(f"data/{prefix}trends-{STAMP}.json")
    enrichment = load(f"data/{prefix}enrichment-{STAMP}.json")
    moved = {}
    for pid, g in now.items():
        rank, t = str(g["rank"]), trends[str(g["rank"])]
        for suffix in ("icon", "store"):
            verify_icon(images[f"{int(g['assetRank']):02d}_{suffix}"])
        fresh = BASELINE <= g["releaseDateIso"] <= DATE
        expected = "new" if fresh else "surge" if r90.get(pid, 0) - g["rank"] > 5 else "normal"
        if not fresh and not baseline_available and g["releaseDateIso"] < BASELINE:
            expected = "pending"
        comp = g["comparison90d"]
        assert comp["status"] == expected and comp["baselineDate"] == BASELINE and comp["evidence"]
        if fresh:
            assert comp["classificationBasis"] == "releaseDate" and comp["evidenceUrl"]
        for audit in ("sourceAudit", "lifecycleAudit"):
            assert t[audit]["reviewedAt"] == DATE and t[audit]["sources"]
        if pid in DEVELOPMENT:
            t["sections"]["development"] = DEVELOPMENT[pid]
        if g["gameName"] in TURNING:
            t["sections"]["turningPoints"] = TURNING[g["gameName"]]
            t["lifecycleAudit"].update(changeReason="将历史版本节点与当天排名拆开；移除沿用的相对日期和旧名次。")
        if pid in LIFECYCLE:
            i, note = LIFECYCLE[pid]
            title, url = NEWS[i][2], NEWS[i][-1]
            section = t["sections"]
            if note not in section["turningPoints"]:
                section["turningPoints"] += " " + note
            evidence = {"label": title, "url": url, "type": "primary"}
            audit = t["lifecycleAudit"]
            if evidence not in audit["sources"]:
                audit["sources"].append(evidence)
            audit.update(changeReason="复核产品当期运营节点；没有从相邻榜位推断活动效果。", evidenceNote=note)
        if pid in WATCH:
            t["sections"]["watch"] = WATCH[pid]
        t["summary"] = "\n".join(label + "：" + t["sections"][field] for label, field in (("趋势", "development"), ("关键转折", "turningPoints"), ("主力素材", "creative")))
        assert t["summary"].count("\n") == 2
        if pid not in prev:
            assert pid in COMPANY
        if pid in COMPANY:
            en, cn, confidence, basis, url = COMPANY[pid]
            lookup_url = f"https://itunes.apple.com/lookup?id={pid}&country=us" if prefix else g["storeUrl"]
            extra = ["https://www.im30.net/about.html"] if pid == "1411917616" else []
            extra.extend(COMPANY_EXTRA.get(pid, []))
            enrichment["productCompaniesByRank"][rank].update(en=en, cn=cn, confidence=confidence, basis=basis, source=url, reviewedAt=DATE, storePublisher=g["developer"], sources=list(dict.fromkeys([g["storeUrl"], lookup_url, url, *extra])))
        if pid in prev:
            moved[pid] = prev[pid]["rank"] - g["rank"]
    assert (now.keys() ^ prev.keys()) <= NOTES[store].keys()
    icons, cards = {}, []
    for pid, note in NOTES[store].items():
        cur, old_row = now.get(pid), prev.get(pid)
        if not old_row:
            kind, label = "entry", f"{'首次进榜' if pid in FIRST_SEEN else '回榜'} #{cur['rank']}"
        elif not cur:
            kind, label = "exit", f"从 #{old_row['rank']} 掉榜｜当前不在TOP60"
        else:
            change = moved[pid]
            assert change
            kind = "up" if change > 0 else "down"
            label = f"{'上升' if change>0 else '下降'} {abs(change)} 位至 #{cur['rank']}"
        g = cur or old_row
        icon = f"{store}:{pid}"
        icons[icon] = images[f"{int(g['assetRank']):02d}_icon"]
        verify_icon(icons[icon])
        cards.append(dict(store=store,productId=pid,gameName=g["gameName"],currentRank=cur and cur["rank"],previousRank=old_row and old_row["rank"],changeType=kind,changeLabel=label,analysis=note,iconKey=icon,assetRank=g["assetRank"]))
    assert {c["productId"] for c in cards if c["changeType"] == "entry"} == now.keys()-prev.keys()
    assert {c["productId"] for c in cards if c["changeType"] == "exit"} == prev.keys()-now.keys()
    for stem, payload in (("games",games),("enrichment",enrichment),("trends",trends)):
        save(f"data/{prefix}{stem}-{STAMP}.json", payload)
        save(f"data/{prefix}{stem}.json", payload)
    counts = Counter(g["comparison90d"]["status"] for g in games)
    status = dict(top60=60,newRelease90d=counts["new"],surge90d=counts["surge"],normal90d=counts["normal"],displayedRegular90d=counts["normal"]+counts["pending"],pending90d=counts["pending"],baselineAvailable=baseline_available,baselineDate=BASELINE,unchangedRanks=sum(v==0 for v in moved.values()))
    anchors = "榜单锚点：" + " · ".join(f"#{i} {games[i-1]['gameName']}" for i in (1,25,60))
    return snapshot, status, dict(anchors=anchors,products=cards), icons


def main():
    gh, gs, gc, gi = build_platform("googlePlay","","packageName","google-play","assets/manifest.json")
    ih, ins, ic, ii = build_platform("ios","ios-","appId","ios","assets/ios-manifest.json")
    audit = gh["crossCheck"]
    assert audit["sourceRole"] == "audit-only" and audit["overlapCount"] is not None
    assert gh["sourceMethod"].startswith("Google Play PlayStoreUi / vyAe2")
    apple_bj = datetime.fromisoformat(ih["updated"]).astimezone(ZoneInfo("Asia/Shanghai"))
    assert apple_bj.date().isoformat() == DATE
    gc.update(label="Google Play · Android",sourceTime=f"北京时间 {gh['capturedAt']} 直连抓取")
    ic.update(label="App Store · iPhone/iOS",sourceTime=f"Apple RSS updated={ih['updated']}（北京时间 {apple_bj.isoformat()}，源已更新）")
    revenue = load("data/sensortower-global-strategy-revenue-latest.json")
    versioned = f"data/sensortower-global-strategy-revenue-{revenue['period'].replace('-', '')}.json"
    assert revenue == load(versioned)
    items = list((gi | ii).items())
    bundles = []
    for i in range(0,len(items),5):
        path = f"assets/market-icons-{STAMP}-{i//5+1:02d}.json"
        save(path, dict(items[i:i+5]))
        bundles.append(path)
    news = [dict(zip(("category","date","title","summary","impact","source","url"), r),rank=i) for i,r in enumerate(NEWS,1)]
    closing = [dict(type=k,title=t,detail=d) for k,t,d in CLOSING]
    summary = summary_for(gs,ins)
    method = "编辑热度：综合时效、厂商/IP体量、双榜关联度和品类影响，不是第三方阅读量或舆情指数。"
    brief = dict(date=DATE,timezone="Asia/Shanghai",title=f"{DATE} 美国区策略手游双端市场日报",summary=summary,
        rankingSources={"googlePlay":f"data/games-{STAMP}.json","ios":f"data/ios-games-{STAMP}.json"},
        previousRankingSources={"googlePlay":f"data/games-{PREV}.json","ios":f"data/ios-games-{PREV}.json"},
        iconBundle=bundles[0],iconOverrideBundles=bundles[1:],rankingDynamics={"googlePlay":gc,"ios":ic},marketNews=news,
        newsMethod=method,closing=closing,globalStrategyRevenue={k:v for k,v in revenue.items() if k != "sourceTop10Archive"},
        status={"googlePlay":gs,"ios":ins},sources=[
            dict(label="Google Play PlayStoreUi",url=gh["sourceUrl"],sourceEndpoint=gh["sourceEndpoint"],sourceMethod=gh["sourceMethod"],capturedAt=gh["capturedAt"],dataDate=gh["dataDate"],crossCheck=audit),
            dict(label="Apple官方美国区iPhone策略畅销RSS",url=ih["sourceUrl"],updated=ih["updated"],sourceDateBeijing=ih["dataDate"],stale=False),
            dict(label="Sensor Tower全球收入榜中的策略产品",url=revenue["sourceUrl"],period=revenue["period"])],
        downloads={"markdown":f"reports/{DATE}.md","json":f"data/market-brief-{STAMP}.json"})
    save(brief["downloads"]["json"],brief)
    lines = [f"# {brief['title']}", "", summary, "", "## 1. 双榜当日异动产品", ""]
    for detail in (gc,ic):
        lines += [f"### {detail['label']}", "", detail["sourceTime"]+"。", detail["anchors"]+"。", ""]
        lines += [f"- **{c['gameName']}｜{c['changeLabel']}**：{c['analysis']}" for c in detail["products"]]+[""]
    lines += ["## 2. 策略手游市场热点", "", method, ""]
    for n in news:
        lines += [f"### {n['rank']}. [{n['title']}]({n['url']})", "", f"{n['category']}｜{n['date']}｜{n['source']}", "", f"{n['summary']} 市场含义：{n['impact']}", ""]
    lines += ["## 3. 综合判断与后续关注", ""]
    lines += [f"- **{row['type']}｜{row['title']}**：{row['detail']}" for row in closing]
    lines += ["","## Sensor Tower 全球收入榜中的策略产品","",f"[{revenue['periodLabel']}官方来源]({revenue['sourceUrl']})｜{revenue['strategyMatches']}款核心策略产品。",revenue["methodologyNote"],"",revenue["marketSummary"]["yearOverYearCalculationNote"],""]
    lines += [f"- 全球总榜 #{g['rank']}｜{g['gameName']}｜{g['publisher']}｜上月 #{g['previousPeriodRank']}｜{g['movementLabel']}｜{g['yoyRevenueLabel']}" for g in revenue["rankings"]]
    lines += ["",f"[全球策略子集 JSON](../{versioned}) · [双端日报 JSON](../{brief['downloads']['json']})",""]
    Path(brief["downloads"]["markdown"]).write_text("\n".join(lines))
    manifest = load("reports/manifest.json")
    entry = dict(date=DATE,title=brief["title"],summary=summary,**brief["downloads"])
    manifest.update(updated=DATE,reports=sorted([entry]+[r for r in manifest["reports"] if r["date"]!=DATE],key=lambda r:r["date"],reverse=True))
    assert len({r["date"] for r in manifest["reports"]})==len(manifest["reports"])
    save("reports/manifest.json",manifest)
    methods = iter((
        f"直接请求 Google Play 美国区 GAME_STRATEGY / topgrossing TOP60。北京时间抓取 {gh['capturedAt']}；AppBrain 仅作审计（源标注 {audit['sourceLastUpdated']}，重合{audit['overlapCount']}款、同位{audit['sameRankCount']}款、最大位差{audit['maxAbsRankDifference']}位）。",
        f"Apple 美国区 iPhone Games > Strategy 官方畅销 RSS：updated={ih['updated']}（北京时间 {apple_bj.isoformat()}），数据源已更新；上架时间使用美国区 Apple Lookup。",
    ))
    notes = iter(
        f"<strong>状态窗口：</strong>{BASELINE} → {DATE}。" + (
            f"本店精确同口径基准可用；新品{s['newRelease90d']}款、飙升{s['surge90d']}款。"
            if s["baselineAvailable"] else
            f"本店缺少精确基准；新品{s['newRelease90d']}款，旧作不判定飙升，页面按常规显示。"
        ) for s in (gs,ins)
    )
    app = Path("app-20260819d.js")
    previous_date = datetime.strptime(PREV,"%Y%m%d").date().isoformat()
    js = app.read_text().replace(PREV,STAMP).replace(previous_date,DATE)
    js = re.sub(r'(?m)^    baselineDate: "\d{4}-\d{2}-\d{2}",$', f'    baselineDate: "{BASELINE}",', js, count=2)
    for field,values in (("method",methods),("baselineCopy",notes)):
        js, n = re.subn(rf'(?m)^    {field}: ".*",$',lambda _: f'    {field}: {json.dumps(next(values),ensure_ascii=False)},',js,count=2)
        assert n==2
    app.write_text(js)
    index = Path("index.html")
    index.write_text(index.read_text().replace(PREV,STAMP))
    assert 8 <= len(news) <= 12 and len(items)==len(gc['products'])+len(ic['products'])
    print(summary, "cards:",len(gc["products"]),len(ic["products"]))


if __name__ == "__main__":
    main()
