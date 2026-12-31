#!/usr/bin/env python3
"""December 31 editorial and publication, using the validated renderer."""

import build_market_brief_20261229 as render
from daily_update_20261231 import DATE, STAMP, PREV, BASELINE, LAST_THRONE

FIRST_SEEN = {LAST_THRONE}
PLAY_THRONE = "https://play.google.com/store/apps/details?id=com.wargame.lastking.gp&hl=en_US&gl=US"

NEWS = [
    ("阵容策略 / 竞技改版", "2026-12-30", "Summoners War 美国区更新世界竞技场", "12月30日美国App Store版本说明列出 World Arena 改版、体验和错误修复。未将社区转述的其他模式细节写成已确认上线。", "iOS由第46升至第22，是今日最大上升。更新与走势同期，需观察随后两榜，并非已知收入原因。", "Summoners War 美国区 App Store", "https://apps.apple.com/us/app/summoners-war/id852912420"),
    ("城建4X / 新品验证", "2026-12-25", "Last Throne 更新美国区商品页，首次进入本项目榜单", "Google美国区显示11月30日上架、12月25日更新；页面以中世纪重建和争夺王位为入口，未列可量化的投放或商业节点。", "Android首次可见第60，也是按本店上架字段识别出的90天内新品。截线出现一次不足以判定首发规模。", "Google Play 美国区商品页（商品页更新日）", PLAY_THRONE),
    ("买断卡组 / 移动端预订", "2026-12-30", "Hadean Tactics 开启移动端预订", "12月30日报道其开启预订；Apple美国区预订页显示预计2027年1月26日、标价7.99美元并标注预订／首发周优惠。玩法结合卡组构筑、实时自走棋和暂停规划。", "提供有别于免费IAP榜单的移动策略定价样本；它尚未上线，也不把预订当成畅销排名。", "Apple 美国区 App Store（预订页）", "https://apps.apple.com/us/app/hadean-tactics/id6840990106"),
    ("IP策略 / 活动换档", "2026-12-02", "Conquest 从英雄活动切换到元旦巨龙节点", "官方12月日历显示 Heroes of the Great Game 于12月30日结束，Dragon’s Delight 排在1月1日至3日；这是同一产品的两段活动。", "Android第38→37、iOS第25→30，差距收窄至7位。用换档前后的同店快照验证方向，不外推成IP整体涨跌。", "Game of Thrones: Conquest 官方", "https://www.gotconquest.com/news/2026/12/02/december-preview-aegons-conquest-7/"),
    ("海战4X / 节庆运营", "2026-12-17", "Sea of Conquest 冬日活动后回到 iOS 榜尾", "12月17日美国iOS版本记录列出 Winter Celebration Events；Google商品页另列12月30日结束的冬季礼品入口，不把Android时间直接套给iOS。", "iOS回到第59，只记录一次尾部再现。下一次是否仍在榜比回榜方向更能验证留存。", "Sea of Conquest 美国区 App Store", "https://apps.apple.com/us/app/id6463715971"),
    ("合成塔防 / 新年活动", "2026-12-28", "Kingdom Guard 水晶屋窗口内再次回榜", "美国区12月28日版本列出12月28日至1月3日的新年水晶屋，并调整两款城堡外观的战力加成。", "iOS过去三份依次第54、掉榜、第55；活动时间已核对，但还没有连续留榜证据。", "Kingdom Guard 美国区 App Store", "https://apps.apple.com/us/app/id1570095804"),
    ("授权IP / 首发承接", "2026-12-14", "Transformers: Eternal War 在修复版本后重回截线", "美国区iOS于11月11日上架；12月14日版仅列错误修复。官方商品描述使用原作角色和 Simon Furman 的原创剧情。", "iOS第60，仍在90天新品窗口。没有公布版本付费数据，不认定为IP联动峰值。", "Transformers: Eternal War 美国区 App Store", "https://apps.apple.com/us/app/id6772922295"),
    ("文明4X / 节庆外观", "2026-12-18", "Age of Empires Mobile 雪节外观窗口进入收尾", "官号于12月18日介绍 Aurora Heavens 城堡主题与 Froststag Trail 部队外观；整体窗口列至1月1日，累计充值子活动已先结束。", "iOS升2位至第46，Android仍榜外。分开观察抽选外观与活动关闭，不把不同的截至时间写成同一个峰值。", "Age of Empires Mobile 官方视频公告", "https://www.youtube.com/watch?v=5x97nZ8dX1g"),
    ("IP策略 / 冬季兑换", "2026-12-18", "Dragonfire 冬宴兑换窗口进入最后一天", "官方将冬宴市集列为12月24日至31日，玩家可用 Winter’s Charms 兑换钥匙、遗物等，库存每日重置。", "iOS由第31回第29，Android小升至第43。两店温和改善，尚不能认定为兑换驱动。", "Game of Thrones: Dragonfire 官方", "https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("卡组策略 / 对局机制", "2026-12-24", "Draft Showdown 化石拼装仍未带来双端同向榜位", "美国区版本记录预告12月27日加入 Discosaurus；需要在对局组合头、躯干和尾部化石。", "iOS连续三份从第31降到39再到47；Android同期第46→41→39。可核验的是机制更新，不能据此推导两个市场的付费效果。", "Draft Showdown 美国区 App Store", "https://apps.apple.com/us/app/draft-showdown/id6743368869"),
]

NOTES = {
    "googlePlay": {
        LAST_THRONE: "仓库官方历史首次收录，压线第60。11月30日上架，仍处首发验证；未找到能把本次进榜归给12月25日更新的证据。",
        "com.ProjectMoon.LimbusCompany": "第53→57→掉榜，两份连续相邻快照确认接近截线并退出；未发现能解释下行的单一运营节点。",
        "com.Sunborn.SnqxExilium.Glo": "升7位从第58到第51。上架字段仍与更早同包在榜记录冲突，这次上升不意味着重新开服。",
        "com.tap4fun.kissofwar.googleplay": "从第60升到第54，iOS反而由第55掉榜；回榜留存要按两个店铺分别追踪。",
        "com.sivona.stormshot.e": "从第32升到第27，进入前30；没有核实当前版本或素材带来的付费增量。",
        "com.YoStarEN.Arknights": "从第46落至第59，已临截线。Act or Die仍在复刻窗口，不能用活动在开来解释跌幅。",
        "com.farlightgames.samo.gp": "由第51退至第56；没有可公开核验的活动截止可以解释跌幅，先记尾部风险。",
        "com.hariwn.legendofcivilizations": "第54到第50，iOS也从第28到第25，是昨日同向回升的延续；两端绝对名次仍有25位差。",
        "com.QuestLab.DraftWar": "继第46→41后升到第39，但iOS已降至第47；化石机制同期，未找到让两端方向分化的直接证据。",
        "com.wb.goog.got.conquest": "由第38到第37，iOS同时退至第30，跨端差距从13位缩到7位。元旦巨龙活动提供新的验证窗口。",
    },
    "ios": {
        "1570095804": "回榜第55。水晶屋期间第54→掉榜→第55，表现仍接近截线，不认定为活动峰值。",
        "1153461915": "从榜外回第58。没有新的官方版本足以解释短时回榜，先看是否连续留榜。",
        "6463715971": "回榜第59；美国iOS可核对冬季活动版本，但未公布与回榜相连的付费数据。",
        "6772922295": "回到第60，11月11日上架仍在新品窗内；这次是回榜，不是首次上架，尚未脱离截线。",
        "1465860096": "从第55掉出，Android却从第60升到第54；同一套长线军事玩法未在两端反映为同向榜位。",
        "672150402": "第49→58→掉榜；第95季 Warships 开启后未连续留榜，不能用这些排名判定赛季总体表现。",
        "1342290011": "昨日第59后掉出，仅有一天留榜；不把另一个美国iOS appId 的 Last Shelter: War Z 算入本作。",
        "6755173751": "昨日第60后退出，属于压线轮换；未发现12月24日修复版以外的关键变化。",
        "852912420": "第46→22，升24位。App Store 12月30日版本列世界竞技场改版，收入与用户回流比例未公开。",
        "6746636289": "继第45→28后再升至第25，Android亦升至第50；新精灵与皮肤已核验，尚不能归因。",
        "6743368869": "第39→47，延续两份快照下行；Android反升至第39，不能把首发机制更新当成双端活动峰值。",
        "1035712810": "从第25降至第30，Android微升。英雄活动结束与巨龙活动开档之间的取样不代表长期走势。",
        "1662335371": "第32退到第37，Android继续榜外；目前两端都没有再次改善的证据。",
        "1354260888": "从第22退到第26。近期单日回落不足以推断联盟运营或真实会战素材疲劳。",
        "6742809194": "第36退到第40；没有可核验的新增版本节点可解释这次位移。",
        "6476261995": "从第48到第46，Android仍榜外；雪节外观窗口接近结束，先看iOS能否脱离中后段。",
        "1642607669": "第31回第29，Android小升第43；冬宴活动仍在尾段，这次两端小升不能量化兑换贡献。",
    },
}

COMPANY = {
    LAST_THRONE: ("Tuyoo Games (HK) Limited / Tuyoo", "Tuyoo Games 香港发行；疑似途游游戏体系", "香港发行主体已确认；最终集团疑似", "美国区Google商品页法律栏列Tuyoo Games (HK) Limited，客服为tuyooglobal.com域；途游官网说明总部在北京并有香港机构，未找到该具体实体的公开持股证明。", PLAY_THRONE),
    "1570095804": ("TAP4FUN (HONGKONG) LIMITED / Tap4fun", "成都尼毕鲁科技（Tap4fun产品体系）", "已确认产品体系", "Apple Lookup核对香港销售主体，Tap4fun官网列Kingdom Guard，区别于另一发行方的Kingdom Clash。", "https://www.tap4fun.com/en"),
    "1153461915": ("DHGames Limited / Chengdu Droidhang Network Technology Co., Ltd.", "成都卓杭网络科技股份有限公司（DHGames）", "已确认产品体系", "Lookup列DHGames Limited；DHGames官方产品目录和中文网站页脚分别核对产品与经营主体。", "https://www.dhgames.com/cn/index.html"),
    "6463715971": ("FunPlus International AG / FunPlus", "趣加游戏（FunPlus；FunPlus International AG发行）", "已确认产品体系", "Lookup确认销售主体是FunPlus International AG，FunPlus官网将该作列为官方产品。", "https://funplus.com/games/sea-of-conquest/"),
    "6772922295": ("Hoolai Game Limited / Hoolai Games / Ruyi Film Entertainment", "互爱互动（胡莱游戏）／儒意电影娱乐", "已核验 iOS 销售主体与集团披露", "Apple美国区销售主体是Hoolai Game Limited，儒意电影娱乐2026年半年报披露该公司为100%持股发行子公司；Android店铺使用Wanda Cinemas Games品牌，不以Android展示名覆盖iOS卖家。", "https://static.cninfo.com.cn/finalpage/2026-08-26/1225504733.PDF"),
}
COMPANY_EXTRA = {
    LAST_THRONE: ["https://en.tuyoo.com/about"],
    "6772922295": ["https://transformerseternalwar.com/", "https://play.google.com/store/apps/details?gl=US&hl=en-US&id=com.wanda.transformers.gg.am"],
}

TURNING = {
    "Summoners War": "2014年首发以魔灵收集与符文、属性克制建立长期成长；后加入公会战与实时竞技。12月30日版明确标注 World Arena 改版，是可核验节点，本次上行不等于已证实的改版收入贡献。",
    "Kiss of War: Dead Blood": "首发场景重在二战机械与女性军官，后续公开素材曾加入选择题等轻入口；成熟运营继续强化国家阵营与军团。未发现与这两日榜尾变化同步的重大转折。",
    "Watcher of Realms - US": "2025年美国区发行与客户端迁移承接原账号；暗黑奇幻、英雄布阵扩展到公会战、团本和联动。12月22日版列绿野仙踪与装备突袭30层，不据此解释后续单日位移。",
    "Last Beacon: Survival": "12月23日iOS版调整基地视觉和主界面；11月版已有雷达和联盟相关体验更新。未发现这些内容改变海上城建与舰队探索的核心结构。",
    "Transformers: Eternal War": "11月11日美国iOS上架，官方以原作角色、原创剧情和阵容成长进入移动放置策略。12月14日只列修复；仍处首发验证，未发现重大转折。",
    "Top Heroes: Kingdom Saga": "素材入口从Q版英雄和轻量探索扩展到IP和跨服内容；12月28日iOS版简化跨服登录并增加战报和动态，未发现这些更新构成该产品的结构性转折。",
}
DEVELOPMENT = {
    "6761043541": "2026年9月19日美国iOS上架，以漂浮庇护所、海上资源循环和灾害求生建立入口；再进入舰队探索、科技及联盟要塞。仍缺少公开数据拆分持续获客和服内长期付费。",
    "6450953550": "2024年上线后用Q版英雄、地图探索和短局编队降低门槛，再引入王国建设和跨服战承接。现处长线联盟运营，近期名次波动不足以判定回到首发扩量阶段。",
    "6772922295": "2026年11月11日在美国iOS上架：Simon Furman参与的原创剧情让汽车人与霸天虎联手，入口是熟悉角色与小队协同；后续由放置成长、阵容收集和方舟设施承接。仍处首发验证，尚无证据量化当前支撑来源。",
}
LIFECYCLE = {
    "852912420": (0, "12月30日Lookup版本说明确认 World Arena 改版；不把后续赛季信息或社区转述当成已实现内容。"),
    "6463715971": (4, "12月17日美国iOS版本列冬日活动，没有分店付费或投放数据；不将Android的活动日期当作iOS日期。"),
    "1570095804": (5, "12月28日至1月3日水晶屋活动及城堡皮肤调整为明确运营节点，尚不能从截线进出判定净效果。"),
    "6772922295": (6, "美国区Lookup核验11月11日上架，12月14日版只列修复。美国区iPhone上架和Android品牌独立保存。"),
}
WATCH = {
    "852912420": "未来两份iOS快照确认是否连续处前30，随后对照版本生效窗口；不按单日名次推算复活用户量。",
    "6772922295": "未来两份iOS快照检查能否留榜并从第60上移；未取得可支撑首发素材迁移的多期证据，不推演长期排名。",
    "1570095804": "比较1月3日水晶屋结束前后的两份有效iOS榜，看是否连续留榜，而非只判断某日的截线回归。",
}

CLOSING = [
    ("判断", "iOS最大跳升与竞技版本同期，但榜尾回榜并不稳", "Summoners War改版同期升24位至第22；水晶屋仍在运行，Kingdom Guard却走出第54→掉榜→第55，提示应区分榜中部跳升与截线轮换。"),
    ("判断", "Android新品取得首个席位，iOS新品仍在验证留榜", "Last Throne在官方上架后首入Android第60；Transformers在iOS第60是回榜而非首发。Hadean Tactics仍为买断预订，不能归入今日IAP榜单信号。"),
    ("判断", "Forge Master两店连续改善，Draft Showdown仍反向", "Forge Master已连续两份快照两端同升，iOS第25、Android第50；Draft Showdown化石单位窗口里Android升至第39、iOS退至第47。同一版本文案不能替代分店验证。"),
    ("关注", "未来两份快照：竞技场改版与榜尾轮换", "看Summoners War能否连续守住iOS前30，同时核对Last Throne、Transformers是否脱离第60；若再次掉出，先记截线轮换。"),
    ("关注", "1月1日至1月4日：对照权游两款的节点", "分别看Conquest巨龙活动开档、Dragonfire冬宴结束后的分店走势；比较两作同IP不同活动，不合并归因。"),
    ("关注", "未来两份快照：继续检验市场分化", "看Forge Master能否守iOS前30和Android前50；Draft Showdown如仍一升一降，继续按店记录，不以其中一端代表新机制成败。"),
]


def summary_for(gs, ins):
    return (f"较12月30日，Android 1进1出、{gs['unchangedRanks']}款同位；iOS 4进4出、{ins['unchangedRanks']}款同位。"
            "Kingshot与Whiteout Survival仍为双端前二；Last Throne首入Android第60，Summoners War升24位到iOS第22。"
            f"两店{BASELINE}精确基准齐全：Android新品{gs['newRelease90d']}、飙升{gs['surge90d']}；iOS新品{ins['newRelease90d']}、飙升{ins['surge90d']}。")


if __name__ == "__main__":
    for name in ("DATE", "STAMP", "PREV", "BASELINE", "NEWS", "NOTES", "FIRST_SEEN", "COMPANY", "COMPANY_EXTRA", "LIFECYCLE", "TURNING", "DEVELOPMENT", "WATCH", "CLOSING", "summary_for"):
        setattr(render, name, globals()[name])
    render.main()
