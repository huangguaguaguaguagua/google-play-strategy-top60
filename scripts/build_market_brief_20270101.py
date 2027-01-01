#!/usr/bin/env python3
"""January 1 editorial. Validate ranks, local artwork, sources and historical display."""
import build_market_brief_20261229 as render
from daily_update_20270101 import DATE, STAMP, PREV, BASELINE

NEWS = [
    ("生存4X / 日常玩法", "2026-12-28", "Whiteout Survival 调整剧场任务与礼物展示", "美国区12月28日版本增加 Wander Theater 每日限时探索任务，调整传奇礼物排序及 Snowbusters 积分规则。活动日常与主玩法可以分开观察。", "Whiteout 本次重登iOS第1，Android仍第2；版本内容可核验，但不能把榜首对调归因于单项任务。", "Whiteout Survival 美国区 App Store", "https://apps.apple.com/us/app/id6443575749"),
    ("IP战棋 / 路线图", "2026-12-23", "万代南梦宫公布 G Generation ETERNAL 年末路线图", "厂商日文公告介绍制压战等内容，并预告年末任务与免费选留抽卡；日文版公告不直接用来推定美国服奖励和生效时刻。", "美国iOS回榜第20，规模高于同日多款榜尾回归；后续要用美国服公告与连续榜位验证。", "万代南梦宫娱乐新闻稿", "https://prtimes.com/main/html/rd/p/000002450.000051316.html"),
    ("战术RPG / 剧情与外观", "2026-12-30", "BrownDust2 发布 Pulse Liberty 新剧情", "官方公告确认12月30日UTC更新加入潘多拉城剧情，商店说明还列 Rafina 外观、Rust & Resonance 与新年小活动。", "iOS回到第36。剧情、外观及庆典同期开启，不能只选一个节点作为涨榜原因。", "BrownDust2 官方", "https://www.browndust2.com/en-us/news/view?id=01MB3948WWZXYPA5RV3N8SFNA4"),
    ("卡牌 / 新年回流", "2026-12-31", "Master Duel 新年登录奖励与卡包", "YGOrganization报道游戏内的新年奖励与卡包，包含登录券和特殊版本 Mirror Force；公布的登录窗口至1月27日12:59 JST。", "美国iOS回榜第32。赠品和付费卡包需分开看，不能用登录福利直接推导收入。", "YGOrganization（游戏内公告报道）", "https://ygorganization.com/master-duel-new-years-update"),
    ("IP龙战 / 节庆兑换", "2026-12-18", "Dragonfire 冬宴进入官方排期末端", "官方把冬宴和奖励兑换窗口列为12月24日至31日，列出 Winter’s Charms 与市集道具。", "iOS由第29升至第17，Android却由第43降至第46；活动窗口只能用于对照，不能认定是两店共同付费峰值。", "Game of Thrones: Dragonfire 官方", "https://news.gotdragonfire.com/great-winter-feast-holiday-special-events/"),
    ("末日4X / 联盟工具", "2026-12-30", "Last Shelter: War Z 加入联盟待办和科技辅助", "美国iOS 26.1205.001版本增加联盟待办、日程通知、科技捐献推荐以及资源满时的自动研究。", "iOS回榜第57；这些变化面向联盟协同，不是单独获量入口，也不能拿另一款 Last Shelter: Survival 的走势解释。", "Last Shelter: War Z 美国区 App Store", "https://apps.apple.com/us/app/id6760406772"),
    ("DC IP / 战术联盟", "2026-12-30", "DC: Dark Legion 调整战术活动疲劳规则", "美国版更新优化 Forge Breach 离线参与名单并增加在线状态，Maneuvers 移除连胜疲劳机制。", "iOS回榜第56。规则调整和榜尾回归同期，仍需观察活动后是否继续在榜。", "DC: Dark Legion 美国区 App Store", "https://apps.apple.com/us/app/id6479020757"),
    ("授权IP / 城建长线", "2026-12-21", "Lords Mobile 通过沙丘联动提供外观和狩猎", "美国区版本记录列 Dune: Part 3 奖励、Sandsea Challenge 狩猎和节日城堡外观；活动的各项生效时间以游戏内为准。", "iOS回到第59、Android由第30降到第33。IP同在，但单日跨端榜位并未同步。", "Lords Mobile 美国区 App Store", "https://apps.apple.com/us/app/id1071976327"),
    ("放置策略 / 年末版本", "2026-12-31", "Dragon Traveler 更新后录得 iOS 上行", "12月31日美国区版本记录只公开新增内容、优化和修复，未列出足以独立确认的付费活动分项。", "iOS从第42升到第27，先把版本与榜位的同时发生记录下来，不归给未经证实的单个卡池。", "Dragon Traveler 美国区 App Store", "https://apps.apple.com/us/app/id6751086804"),
    ("IP联盟4X / 元旦换档", "2026-12-02", "Conquest 元旦转入巨龙活动窗口", "官方日历列12月30日英雄活动结束，Dragon’s Delight 排至1月1日至3日；不是 Dragonfire 的冬宴活动。", "Android升至第34、iOS降至第37；与 Dragonfire 的方向刚好相反。适合分别检验端别和产品差异。", "Game of Thrones: Conquest 官方", "https://www.gotconquest.com/news/2026/12/02/december-preview-aegons-conquest-7/"),
]

NOTES = {
    "googlePlay": {
        "com.more.dayzsurvival.gp": "回榜第59。iOS今日回归的是独立appId的 War Z，而非本作；两条记录按产品和商店分开。",
        "com.wargame.lastking.gp": "第60首入后的下一份即退出。仍属于首发验证期，未出现连续留榜，不能把短样本判成首发失败。",
        "com.Sunborn.SnqxExilium.Glo": "从第51升至第44，iOS回至第58。两店销售主体和上架字段各自核对，不将Android字段冲突推给iOS。",
        "com.riotgames.league.wildrift": "第53退至第60，Android当次最大降幅，处在截线；未核实能解释位移的单一公开节点。",
        "com.sivona.stormshot.e": "从第27退至第31，回吐上一次的部分升幅；暂不认为已出现长期方向反转。",
        "com.wb.goog.got.conquest": "由第37到第34，iOS由第30降至第37；元旦巨龙活动同期，两店变化不可合并归因。",
        "com.wb.goog.hotd.socialstrategy": "从第43退至第46，iOS却上升12位；冬宴档期无法单独解释两个商店。",
        "com.greenmushroom.boomblitz.gp": "从第31升至第28，iOS从第57退出；跨服入口更新是iOS核实节点，不可用来解释Android上行。",
        "com.igg.android.lordsmobile": "从第30退至第33，iOS反而尾部回榜；沙丘活动有据，双端增长并不同步。",
    },
    "ios": {
        "6692615881": "回到第20，高于当日其余回榜产品；日文官方路线图可作对照，不将日本服新年权益当成美国排名原因。",
        "1554247785": "回榜第32，新年奖励与卡包节点由行业媒体报道，付费和赠送入口应分开追踪。",
        "6450099588": "回到第36，Pulse Liberty 剧情与周年、元旦活动可核验，缺少证据拆分贡献。",
        "6479020757": "回到第56；更新涉及团体战与连胜疲劳，不能把回榜确认为版本峰值。",
        "6760406772": "回到第57；联盟待办与研究改版见美国区商店说明，不与 Android 当天回榜的 Last Shelter: Survival 合并。",
        "6502505286": "回到第58，同时Android涨7位；品牌同源不等于发行实体或上架日相同。",
        "1071976327": "回到第59，Android却降至第33。沙丘活动期只观察是否形成连续留榜。",
        "1611722542": "由第53掉出，前一次回升未能持续；近版的编队优化不足以解释短时退出。",
        "1570095804": "从第55掉出，水晶屋仍在时间窗内；持续进出比一次回榜更能说明截线不稳。",
        "1118115766": "从第56退出；付费塔防和免费内购相邻轮换并不代表端内购买结构变化。",
        "6450953550": "从第57掉出，Android却从第31升第28。昨日尚在榜尾，跨服更新未出现可确认的双端同步反应。",
        "1153461915": "从第58掉出，回榜只维持一份快照，没有新的官方节点可归因。",
        "6463715971": "由第59退出；冬季档的回榜未转为连续可见，不能用美国单店判断全市场海战需求。",
        "6772922295": "第60回榜后的下一次又掉出；仍处产品验证，不能从两份截线判断IP或首发质量。",
        "6443575749": "第2升至第1，和 Kingshot 对调；Android第2不变。榜位领先不是已知收入差额。",
        "6739554056": "第1退到第2，Android仍第一；同集团两个前排产品相互换位，不等于两个市场份额同步改变。",
        "6751086804": "从第42升到第27，是iOS留榜产品中最大升幅；12月31日版只披露常规新增与优化，不归给指定卡池。",
        "1642607669": "从第29升到第17，Android由第43退到第46。冬宴期的榜位分化需在活动结束后的取样核对。",
        "6447612873": "从第36落到第55；Android仍第49。未取得能解释iOS单端跌幅的可靠活动证据。",
        "6476261995": "从第46退至第60，Android仍榜外；活动结束附近的截线位置先作为待验证信号。",
        "1354260888": "从第26退到第38；单日位移不能支持文明玩法、真实会战或核心联盟疲软的判断。",
        "1035712810": "从第30跌到第37，Android由第37到第34；和同IP另一作 Dragonfire 的端别方向相反。",
        "1592081003": "由第39退至第46；没有核实与这次位移同步的单项卡牌或收藏节点。",
    },
}

COMPANY = {
    "com.more.dayzsurvival.gp": ("Make Time More Interesting Network Limited / IM30", "Make Time More Interesting Network Limited（Android店铺）／北京龙创悦动（IM30产品体系）", "店铺与产品体系已核验", "Google美国区发布者为Make Time More Interesting Network Limited，IM30官网收录产品；不与独立的War Z销售主体合并。", "https://www.im30.net/index.html"),
    "6692615881": ("Bandai Namco Entertainment Inc. / Bandai Namco Holdings", "万代南梦宫娱乐（万代南梦宫集团）", "已确认", "Apple Lookup与官方全球站确认美国发行是Bandai Namco Entertainment Inc.；不能将日本服运营公告当成美国销售主体。", "https://gget.ggame.jp/en/"),
    "1554247785": ("Konami Digital Entertainment Co., Ltd. / Konami Group", "科乐美数码娱乐（科乐美集团）", "已确认", "Apple Lookup列法律销售主体Konami Digital Entertainment Co., Ltd.，Lookup给出的科乐美官方产品页确认发行及运营。", "https://www.konami.com/yugioh/masterduel/"),
    "6450099588": ("NEOWIZ Corporation / GAMFS N", "NEOWIZ（发行）／GAMFS N（开发）", "已确认发行与开发分工", "美国区Lookup列法律销售主体NEOWIZ Corporation，产品站版权页同时署名NEOWIZ与GAMFS N；不将两者写成同一法律主体。", "https://www.browndust2.com/en-us/"),
    "6479020757": ("FunPlus International AG / FunPlus", "趣加游戏（发行；华纳兄弟互动娱乐代表DC授权）", "已确认", "Apple Lookup和FunPlus官方发行公告交叉核验：FunPlus International AG为美国区销售主体，DC是授权IP，不等于发行归华纳。", "https://funplus.com/dc-dark-legion-global-launch-lead-the-league/"),
    "6760406772": ("LAST ORIGIN STUDIO LIMITED", "LAST ORIGIN STUDIO LIMITED（店铺销售主体；最终集团待核实）", "集团关联疑似", "Apple Lookup与产品隐私政策确认LAST ORIGIN STUDIO LIMITED为直接提供方。产品名与域名有系列关联线索，但证据不足以确认归IM30；保留独立appId。", "https://www.lastshelter.net/privacy.html"),
    "6502505286": ("Sunborn Network Technology Co., Ltd. / MICA Team", "上海散爆网络（iOS销售主体）／云母组产品体系", "已确认产品体系", "Apple Lookup销售主体为Sunborn Network Technology Co., Ltd.；产品公开隐私政策列相关数据控制主体，但不以Android的Darkwinter覆盖iOS发行。", "https://gf2exilium.sunborngame.com/privacy_notice"),
    "1071976327": ("IGG SINGAPORE PTE. LTD. / IGG Inc.", "IGG 集团（新加坡店铺销售主体）", "已确认", "美国区Lookup列IGG SINGAPORE PTE. LTD.，IGG官方资料核对产品体系，Dune为授权联动不改变发行主体。", "https://investor.igg.com/about.php?lang=3"),
}
LIFECYCLE = {
    "6443575749": (0, "12月28日版新增剧场日常目标并改变部分奖励展示；用户返回和付费贡献未公开。"),
    "6692615881": (1, "12月23日万代公告有制压战等日文版节点，仅作路线图旁证，不能代替美国服版本。"),
    "6450099588": (2, "12月30日 Pulse Liberty 新剧情、Rafina 外观和多活动同期出现；没有可拆分的付费数据。"),
    "6760406772": (5, "12月30日美国iOS版新增联盟待办、提醒与科技辅助；暂无证据将第57名直接归因于协同改版。"),
    "6479020757": (6, "12月30日版改变 Forge Breach 名单展示与 Maneuvers 连胜疲劳；是具体战术活动修订。"),
    "1071976327": (7, "12月21日美国iOS版列 Dune: Part 3、Sandsea Challenge 和节日外观；不假定Android活动日期相同。"),
    "6751086804": (8, "12月31日美国版仅笼统披露活动和功能更新，无法确认何项内容对应名次。"),
}
TURNING = {
    "Last Shelter: War Z": "两款相似标题按各店产品ID核对；该iOS包目前以联盟通知、研究与兵力调度为明确更新内容，不把系列归属推定为股权，也未发现可确认的结构性转折。",
    "Lords Mobile: Dune Survival": "长期从城堡与联盟战扩展到巨兽、英雄和授权IP活动。沙丘版本可核对外观与狩猎节点，不据此解释同日分店变化。",
}
WATCH = {
    "6443575749": "未来两份iOS榜观察是否守住首位，同时核对Android是否仍为第二；不要将名次先后理解为收入差值。",
    "1642607669": "冬宴结束后的两份快照分别核对iOS能否守前20和Android能否回到前45；分开记录，不做活动因果外推。",
    "6751086804": "用接下来两份iOS快照检查前30是否留住，再比对是否有明确具体版本节点。",
    "6692615881": "观察未来两份美国iOS榜能否保持前30；只用美国版公告核对美国活动。",
}
CLOSING = [
    ("判断", "iOS榜首换位，下游轮换也强于Android", "Whiteout登到iOS第一、Android仍第二；日常任务和礼物展示改动是可核验内容，不是归因。iOS换七个席位，Android换一个，不能用一端代表全市场。"),
    ("判断", "IP与战术回榜集中在iOS，但深度不同", "高达第20、Master Duel第32、BrownDust2第36；三者分别对应厂商路线图、媒体报道的登录卡包以及剧情更新。DC与GFL2则只回到后五名，不归纳成相同强度的IP上行。"),
    ("判断", "权游两款的活动替换提供对照，不是共同驱动", "Dragonfire冬宴尾段，iOS升至第17而Android退至第46；Conquest进入巨龙排期，Android升到第34、iOS退至第37。相同IP在两个产品与两店上都没有统一方向。"),
    ("关注", "未来两份有效榜：验证iOS头部和回榜承接", "看Whiteout与Kingshot是否连续占据前二，以及高达能否维持前30、Master Duel和BrownDust2能否守前40。"),
    ("关注", "1月1日至4日：按活动分别核对权游产品", "观察Dragonfire冬宴关闭后能否守iOS前20；比较Conquest在巨龙档期两店间距，不能把活动开始与榜位同步视为因果。"),
    ("关注", "下一至两份快照：检查截线与新品", "Android看Last Throne是否回榜、Wild Rift能否离开第60；iOS看Age of Empires能否留榜，再独立跟踪War Z和Last Shelter: Survival。"),
]


def summary_for(gs, ins):
    return (f"较12月31日，Android 1进1出、{gs['unchangedRanks']}款同位；iOS 7进7出、{ins['unchangedRanks']}款同位。"
            "Whiteout Survival升至iOS第1，Kingshot保持Android第1；Dragonfire与Conquest表现跨端反向。"
            f"两店均缺{BASELINE}精确基准；Android及iOS均有1款按本店上架日期确认的近90天新品，各59款旧作待判定飙升、页面按常规展示。")


if __name__ == "__main__":
    for name in ("DATE","STAMP","PREV","BASELINE","NEWS","NOTES","COMPANY","LIFECYCLE","TURNING","WATCH","CLOSING","summary_for"):
        setattr(render, name, globals()[name])
    render.main()
