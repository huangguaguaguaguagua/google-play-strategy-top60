#!/usr/bin/env python3
"""December 30 market editorial; reuse chart/asset validation and archival rendering."""

import build_market_brief_20261229 as render
from daily_update_20261230 import DATE, STAMP, PREV, BASELINE

NEWS = [
    ("联盟4X / 跨服", "2026-12-28", "Top Heroes 改造跨服活动入口", "美国版版本记录显示，王国对决、公会军备竞赛和堡垒战不再要求重新登录，另增挑战战报和快速动态。", "Android升至第30、iOS回到第54。下一轮可验证两端能否继续留榜，不能用畅销名次推算活动参与率。", "Top Heroes 美国区 App Store", "https://apps.apple.com/us/app/top-heroes-kingdom-saga/id6450953550"),
    ("放置经营 / 养成扩充", "2026-12-21", "Forge Master 新增精灵与皮肤", "12月21日版本说明列出新精灵、新皮肤及稳定性修复，未公布它们的付费贡献。", "iOS从第45到第28，Android从第57到第54。两端同向但幅度不同，暂不认定为付费峰值。", "Forge Master 美国区 App Store", "https://apps.apple.com/us/app/id6746636289"),
    ("生存4X / 联盟经济", "2026-12-23", "Last War 生效联盟列车退款规则", "版本说明写明自12月25日起，送出贸易合同但未上车的玩家可在名单确定后获邮件返还；不会向列车长扣回。", "iOS回到第3，观察联盟经济规则稳定后能否维持前三，不把退款规则当作收入增长原因。", "Last War 美国区 App Store", "https://apps.apple.com/us/app/id6448786147"),
    ("塔防编队 / IP运营", "2026-12-22", "Watcher of Realms 美国版在联动期扩充装备突袭", "美国版版本记录将绿野仙踪和冬季活动与装备突袭第30关并列，并新增营地日常与周常。", "美国版下跌14位至第50；联动存在并不等同于连续涨榜，且不将美国版和其他地区的 appId 合并。", "Watcher of Realms – US 美国区 App Store", "https://apps.apple.com/us/app/watcher-of-realms-us/id6741674823"),
    ("卡组策略 / 对局机制", "2026-12-24", "Draft Showdown 的化石拼装单位进入观察窗", "12月24日版本说明预告27日上线 Discosaurus，在对局内拼装三段化石后召唤。", "Android继续升到第41，iOS从第31退到第39；该单位为已知节点，短期效果仍无法合并归因。", "Draft Showdown 美国区 App Store", "https://apps.apple.com/us/app/draft-showdown/id6743368869"),
    ("海上城建 / 商店素材", "2026-12-23", "Last Beacon 更新主界面与海上基地画面", "美国商店12月23日版注明改善主界面与基地视觉并修复问题，未列出新的付费玩法。", "iOS回到第56，Android小升至第29。画面调整是可核实的版本内容，并非已知涨榜原因。", "Last Beacon 美国区 App Store", "https://apps.apple.com/us/app/last-beacon-survival/id6761043541"),
    ("塔防 / 关卡运营", "2026-12-24", "Arknights 复刻 Act or Die", "官方公告列出12月26日至1月9日的复刻期：限时关卡、任务、活动兑换与干员奖励。", "Android从第42回落至第46；明确的活动结束窗口比单日名次更适合验证复刻后的承接。", "Arknights 官方", "https://www.arknights.global/news/5435"),
    ("塔防 / 编队调整", "2026-12-21", "Kingdom Clash 改进兵营归档与远程单位站位", "美国区版本说明列出士兵归档、Shai Khlaud 战斗再平衡，以及远程单位不再随机就位。", "iOS回升至第52属于尾部轮换，和同日 Kingdom Guard 掉榜相对照，不把塔防类整体解释为上涨。", "Kingdom Clash 美国区 App Store", "https://apps.apple.com/us/app/id1611722542"),
    ("城建4X / 兑换截止", "2026-12-22", "Kingshot 冬日礼品兑换抵达截止", "官方活动页列 Winter Wishes 与 Winter Gift Shop 的不同结束时间；礼品兑换于12月29日23:59 UTC截止。", "兑换结束落在北京时间30日早晨，Kingshot仍双端第1；还需下一榜观察结束后的完整周期。", "Century Games 官方", "https://www.centurygames.com/kingshot-event-preview/"),
    ("竞技经营 / 赛季兑换", "2026-11-30", "Clash Royale 当期 Merge Tactics 保留节日兑换", "赛季12官方说明恢复双特性部队、加入 Merge Tokens；姜饼国王和节日特效商店自12月20日至1月10日09:00 UTC开放。", "Android由第22到第19，属于多模式并行期的一次上行，不把它归因于皮肤或通行证。", "Supercell 官方", "https://supercell.com/en/games/clashroyale/blog/release-notes/merge-tactics-season-12/"),
]

NOTES = {
    "googlePlay": {
        "com.plarium.vikings": "回榜第59，成熟北欧SLG回到截线附近；未核实新版本足以解释回榜，下一份快照观察能否留榜。",
        "com.wireless.defenseland": "由第58掉出，iOS同作仍在榜；Android在尾部连续走弱，不能用另一店榜位推断回流。",
        "com.wb.goog.got.conquest": "第55反弹至第38，iOS却从第23到第25；较上一快照两端差距从32位收窄到13位。",
        "com.greenmushroom.boomblitz.gp": "升6位至第30，iOS回到第54。iOS版新增跨服直入，Android销量驱动及版本同步仍未证实。",
        "com.QuestLab.DraftWar": "第46升至第41，iOS却第31降到第39；同一化石单位公告不能解释两端相反方向。",
        "com.hariwn.legendofcivilizations": "第57升到第54，iOS同向但升幅更大；新精灵和皮肤见iOS版本记录，不能直接外推Android。",
        "com.YoStarEN.Arknights": "前一日升6位后本次回吐4位至第46；仍在官方复刻窗口内，不认定为复刻失效。",
        "com.ProjectMoon.LimbusCompany": "从第53退到第57，近几次反复靠近截线；无证据把本轮跌幅归于单一签到或卡池。",
        "com.justgame.jails": "由第31退到第35，iOS上一榜刚从第56升到第50；需要分店观察，而非把单日销量当作经营玩法退潮。",
        "com.games.foundation": "由第27升到第24，进入前25；分服节日活动窗口跨到1月初，榜位不提供分服贡献。",
        "com.supercell.clashroyale": "由第22升到第19；Merge Tactics年末兑换与普通对战并存，畅销榜无法切分两模式驱动。",
    },
    "ios": {
        "1611722542": "回到第52；版本涉及远程站位和兵营归档，不能把回榜直接归因于关卡调整。",
        "6450953550": "回到第54，Android同日升至第30；跨服活动入口更新可核对，未见参加和付费分项。",
        "6761043541": "回到第56，Android从第30微升到第29；可核实的海上基地视觉更新不等于回榜原因。",
        "1342290011": "回到第59。老产品榜尾轮换，不合并到另一个 iOS appId 的 Last Shelter: War Z。",
        "6755173751": "回到第60，最近商店版本仅列修复。压线信号，不能据此认定已形成稳定获量。",
        "1570095804": "昨日回榜第54后今天掉出，新年水晶屋尚在窗口；至少此快照没出现连续留榜，不代表整个活动表现。",
        "1181774280": "第45→第56→掉榜，说明本次回榜未延续；不把旧版本角色活动写成下跌原因。",
        "1274354704": "由第59掉出；前一榜已临截线，没有公开证据指向单一活动退场。",
        "1411917616": "回榜第53后退出，暂不能支持持续回流；本店主体修正与今日掉榜无因果关系。",
        "1153461915": "由第60掉出；第51→第60→退出是可见的榜尾路径，不等同于核心玩家流失。",
        "6746636289": "升17位至第28，为本店最大上升；版本新增精灵和皮肤但未披露商业数据，先记同向跨端信号。",
        "6741674823": "降14位至第50；绿野仙踪及装备突袭都有据，不能用活动上线解释此次方向。",
        "672150402": "回榜后由第49退至第58；第95季战舰刚开始，连续留在前50的假设尚未成立。",
        "6743368869": "从第31降到第39，和Android升至第41相反；不能称为两端版本峰值。",
        "1071744151": "从第39降到第45；没有证据把变化拆给城堡塔防入口或联盟活动。",
        "921022358": "由第21到第16；可见一次IP战术卡牌回升，未核实同日新增活动可以解释。",
        "6448786147": "从第6回到第3，12月25日联盟列车退款已在版本记录中，但并无证据把榜位增加归给该规则。",
        "6447612873": "从第42回到第38，Android也从第54到第52。距前几日iOS第30仍有距离，不视为完整回升。",
    },
}

COMPANY = {
    "com.plarium.vikings": ("Plarium LLC / Plarium Global Ltd. / MTG", "Plarium（普拉里姆，MTG旗下）", "已确认", "Google美国区商品页列Plarium发行；MTG公告明确完成对Plarium Global Ltd.的100%收购，产品持续由Plarium运营。", "https://www.mtg.com/press-releases/mtg-completes-the-acquisition-of-plarium-and-becomes-a-scaled-midcore-gaming-leader/"),
    "1611722542": ("AI GAMES FZ LLC / Azur Games", "AI Games（Azur Games发行体系）", "已确认产品体系", "Apple Lookup列法律销售主体AI GAMES FZ LLC；Azur官网产品资料可核对Kingdom Clash，勿与Kingdom Guard混同。", "https://azurgames.com/games/"),
    "6450953550": ("River Game HK Limited / RiverGame", "北京江娱互动（RiverGame产品体系）", "已确认产品体系", "美国Apple Lookup列River Game HK Limited；产品网站和RiverGame官方资料核对归属，不把本香港主体与其他发行实体混用。", "https://www.rivergame.net/zh/about.html"),
    "6761043541": ("YG Technology FZ-LLC", "YG Technology FZ-LLC（最终集团待核验）", "疑似关联；最终集团未核实", "Apple Lookup明确发行人和销售主体均为YG Technology FZ-LLC，链接官方产品站；没有充分公开证据将其判为Android店铺发行方的子公司。", "https://www.lastbeacon.net"),
    "1342290011": ("Make Time More Interesting Network Limited / IM30", "Make Time More Interesting Network Limited（iOS销售主体）／北京龙创悦动（IM30产品体系）", "已核验销售主体及产品体系", "Apple Lookup现列该销售主体，并链接IM30的ls.im30.com产品站；该链接支持产品体系，不证明集团间直接股权关系。", "https://ls.im30.com"),
    "6755173751": ("Blue Planet Joy Limited", "Blue Planet Joy（香港发行主体）", "已确认店铺主体；最终集团未核验", "Apple Lookup与官网核对主体，Google同产品发行名亦与品牌一致，未见可核验证据穿透到不同母公司。", "https://blueplanetjoy.com/"),
}

LIFECYCLE = {
    "6450953550": (0, "12月28日iOS版免重复登录进入三项跨服活动，并新增战报和快速动态；可核实的是交互改造，不是收入归因。"),
    "6746636289": (1, "12月21日iOS版增加精灵、皮肤，属于既有工坊养成以外的收集扩充；未披露哪类道具主导变现。"),
    "6448786147": (2, "12月25日起联盟列车落选乘客可退回赠送的合同，属于存量联盟交易规则调整；未披露付费影响。"),
    "6761043541": (5, "12月23日iOS版更新基地和主界面视觉，未列新核心玩法；单一官方商店证据不支持广告投放高置信结论。"),
    "com.YoStarEN.Arknights": (6, "12月26日至1月9日复刻 Act or Die，含限时关卡、任务与兑换，是本次可用的对照窗口。"),
    "1611722542": (7, "12月21日iOS版新增兵营归档，调整远程站位和特定战斗平衡；未发现足以认定结构性转折的证据。"),
}

TURNING = {
    "Top Heroes: Kingdom Saga": "Top Heroes 上线期采用Q版队伍探索与点击式成长，成熟期由领地、同盟和跨服战承接；未发现能单独解释当天涨榜的重大转折。",
    "Evo Defense": "12月24日iOS版记录为修复，没有揭示改变合成塔防循环的重大转折。当前第60只代表回到截线。",
    "Star Trek Fleet Command": "从可驾驶的经典舰船扩展到剧集角色、星系联盟与赛季；10月15日Division 12活动是可核验历史节点，不用于解释12月底位移。",
    "Game of Thrones: Conquest ™": "官方12月28–30日安排英雄活动，紧接王座战。两端最近两次位移先扩大差距再收窄，未确认哪个市场节点导致转折。",
}

WATCH = {
    "6450953550": "未来两份iOS快照需继续留在TOP60，Android维持前35，才提高对双端留榜的信心；榜位不能替代跨服活动数据。",
    "6746636289": "下一至两份快照检验是否维持iOS前35，并比对Android能否脱离第50以后；不以双端升幅推导精灵付费量。",
    "6761043541": "观察未来两份iOS快照能否脱离第55–60区域，区分回榜和新品稳定性。",
    "6755173751": "复查接下来两份有效iOS快照是否连续留榜；本轮没有公开新增投放量数据。",
    "1035712810": "比较12月30日活动结束后，iOS是否仍在前30、Android是否守在前45；不把单次反向位移等同于长期平台结构。",
}

CLOSING = [
    ("判断", "Top Heroes 双端改善，但联盟和塔防不是同方向", "Top Heroes iOS回榜且Android升到第30，iOS版刚简化跨服登录；Kingdom Clash回榜、Kingdom Guard掉出，不能以全品类回暖解释。"),
    ("判断", "新增养成与局内创新的榜面信号不同", "Forge Master 两端同升，iOS升17位，新精灵和皮肤是可核实节点；Draft Showdown 在化石单位窗口一升一降，两者均缺乏单项收入证据。"),
    ("判断", "头部稳定，iOS的回榜并非全部有效承接", "Kingshot与Whiteout双端仍前二，Kingshot兑换刚结束；iOS虽有5个新席位，Boom Beach在战舰赛季开始后退到第58，昨日水晶屋同期回榜的Kingdom Guard已经掉出。"),
    ("关注", "未来两份快照：核对Top Heroes跨端留榜", "若iOS连续在榜且Android保持前35，再提高判断置信度；未看到后台数据，不讨论跨服参与或变现归因。"),
    ("关注", "未来两份快照：观察Forge Master和Draft Showdown", "单独验证Forge Master iOS能否守前35、Android能否进前50，以及Draft Showdown两端是否都能维持在前40附近。"),
    ("关注", "12月31日至1月4日：跟踪节庆退场和榜尾", "看Kingshot礼品关闭后是否仍保持双榜第1；对照水晶屋1月3日结束前后Kingdom Guard是否回榜，并看Boom Beach是否跌破截线。"),
]


def summary_for(gs, ins):
    return (f"较12月29日，Android 1进1出、{gs['unchangedRanks']}款同位；iOS 5进5出、{ins['unchangedRanks']}款同位。"
            "Top Heroes Android #36→#30、iOS回榜#54；Forge Master同升至#54/#28；Draft Showdown则#46→#41与#31→#39反向。"
            f"两店{BASELINE}精确基准均可用：Android新品{gs['newRelease90d']}、飙升{gs['surge90d']}；iOS新品{ins['newRelease90d']}、飙升{ins['surge90d']}。")


if __name__ == "__main__":
    for name in ("DATE", "STAMP", "PREV", "BASELINE", "NEWS", "NOTES", "COMPANY", "LIFECYCLE", "TURNING", "WATCH", "CLOSING", "summary_for"):
        setattr(render, name, globals()[name])
    render.main()
