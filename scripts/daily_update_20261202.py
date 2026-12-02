#!/usr/bin/env python3
"""Build the Beijing 2026-12-02 dual-store snapshots from official sources."""

import daily_update_20261201 as prior
from daily_update_20260820 import data_uri
from daily_update_20261118 import exact_comparison


updater = prior.updater
editorial = prior.editorial
editorial.DATE = "2026-12-02"
editorial.STAMP = "20261202"
editorial.PREV = "20261201"
editorial.BASELINE = "2026-09-03"
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = "2026-12-02"
updater.STAMP = "20261202"
updater.PREVIOUS_STAMP = "20261201"
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = "2026-09-03"
updater.GOOGLE_DATES = ("20261201",) + updater.GOOGLE_DATES
updater.IOS_DATES = ("20261201",) + updater.IOS_DATES
updater.load = prior.updater.load


def exact_comparison_for(baseline_rank, rank, release_date, store_label):
    return exact_comparison(
        baseline_rank, rank, "2026-12-02", "2026-09-03", release_date, store_label
    )


def exact_status_text(game, store_label, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        text = f"按{basis}{game.get('releaseDateIso','')}计算，归类为近三个月新上榜。"
        if comp.get("releaseDateConflict"):
            text += "当前官方上架字段与更早历史在榜记录冲突；标签仅反映当前字段，不代表首次全球上线。"
        return text
    if comp["status"] == "surge":
        return f"精确90天基准#{comp['baselineRank']}，当前提升{comp['delta']}位，归类为近三个月飙升。"
    if comp.get("baselineRank") is not None:
        return f"精确90天基准#{comp['baselineRank']}，baselineRank-currentRank={comp['delta']}，按常规在榜展示。"
    return f"上架早于窗口且2026-09-03{store_label}同口径基准未在榜，不满足飙升条件，按常规在榜展示。"


editorial.comparison_for = exact_comparison_for
editorial.status_text = exact_status_text


# Morimens entered the tracked iOS TOP60 for the first time today.  Seed its
# product-specific editorial record after checking Apple Lookup, the official
# game site, Qookka's legal terms and the HKEX parent-company disclosure.
_source_records = editorial.source_records


def source_records_with_morimens(prefix, id_key):
    current, historical = _source_records(prefix, id_key)
    if prefix == "ios-":
        historical = dict(historical)
        historical["6447354150"] = ({
            "rank": 57,
            "appId": "6447354150",
            "packageName": "6447354150",
            "gameName": "Morimens",
            "developer": "Qookka Entertainment Limited",
            "totalInstalls": "",
            "recentInstalls30d": "",
            "dailyChange": "NEW",
            "storeUrl": "https://apps.apple.com/us/app/id6447354150",
            "iconUrl": "",
            "rankIconUrl": "",
            "screenshotUrl": "",
            "shortDescription": "Lovecraftian gaslamp-fantasy deck-building RPG with Awakener team decks, roguelite expeditions and strategic PvP.",
            "description": "在克苏鲁与煤气灯幻想世界中，以角色携带卡牌共同组成队伍牌库，通过路线选择、随机事件、理智压力和流派协同推进轻度Roguelite探索，并参与策略PvP。",
            "releaseDate": "2024-12-18",
            "releaseDateIso": "2024-12-18",
            "updatedDate": "2026-11-02",
            "genre": "克苏鲁卡牌 / Roguelite",
            "keywords": "克苏鲁；煤气灯幻想；角色牌组；Roguelite；回合策略；PvP",
            "note": "",
            "assetRank": 110,
            "comparison90d": {},
            "store": "ios",
        }, {
            "en": "Qookka Entertainment Limited / Qookka Games / Alibaba Group",
            "cn": "Qookka Games（阿里巴巴游戏体系）/ 阿里巴巴集团",
            "confidence": "已确认",
            "basis": "Apple美国区店铺发行名为Qookka Entertainment Limited；Qookka用户协议确认该主体即Qookka Games；港交所文件披露Qookka Entertainment Limited曾名Ejoy.com Limited并由Alibaba Group最终持有。",
            "source": "https://www1.hkexnews.hk/listedco/listconews/sehk/2021/1206/2021120600013.pdf#page=155",
        }, {
            "summary": "趋势：2024年移动端上线后，以克苏鲁煤气灯幻想、角色自带卡牌组队和轻度Roguelite路线探索形成差异化，长期处于小众卡牌运营阶段；关键转折：2026年11月30日V2.7.0与三周年活动开启，次日首次进入本项目iOS TOP60至#57，活动与进榜同窗但仅属待验证信号；主力素材：诡谲角色立绘、觉醒者队伍卡牌、迷雾探索、理智危机、技能演出与联动视觉。",
            "sections": {
                "development": "2024年移动端上线后，以克苏鲁煤气灯幻想、角色自带卡牌组队和轻度Roguelite路线探索形成差异化；后续以章节、觉醒者、牌组流派和PvP维持小众长线运营。",
                "rankPath": "本次首次进入本项目iOS美国策略畅销榜TOP60，位于#57；处于榜尾风险区。",
                "turningPoints": "官方于2026年11月30日上线V2.7.0，并开启三周年The Sleepless Oath活动；次日进入#57与活动同窗，但没有公开收入归因数据证明活动直接造成榜位变化。",
                "creative": "当前官方商店图与官网突出诡谲角色立绘、觉醒者队伍卡牌、迷雾探索、理智危机、技能演出与联动视觉。",
                "watch": "观察未来两个有效快照能否脱离#55以后榜尾，以及三周年活动后是否仍能留榜。",
            },
            "sourceAudit": {
                "reviewedAt": "2026-12-02", "status": "已复核", "confidence": "中",
                "basis": "核心玩法以Apple Lookup、官方站点与版本公告为主；主力素材仅由官方商店图和官网交叉判断，未标高可信度。",
                "changeReason": "首次进入榜单，完成产品玩法、当前素材和发行主体审查。",
                "evidenceNote": "V2.7.0/三周年活动与进榜仅为时间同窗，不写成确定因果。",
                "sources": [
                    {"label":"Apple App Store美国区商品页","url":"https://apps.apple.com/us/app/id6447354150","type":"primary"},
                    {"label":"Morimens官方站点","url":"https://www.morimens.com/","type":"primary"},
                    {"label":"Morimens V2.7.0官方公告","url":"https://store.steampowered.com/news/app/3052450","type":"primary"},
                ],
            },
            "lifecycleAudit": {
                "reviewedAt": "2026-12-02", "status": "已复核", "confidence": "中",
                "scope": "从移动端上架、核心牌组结构到V2.7.0与三周年节点；不推演未来。",
                "changeReason": "首次进榜建立生命周期基线。",
                "evidenceNote": "公开材料支持产品结构、上架时间与当前活动；缺少长期买量素材数据库交叉证据。",
                "sources": [
                    {"label":"Apple Lookup","url":"https://itunes.apple.com/lookup?id=6447354150&country=us","type":"primary"},
                    {"label":"Morimens官方站点","url":"https://www.morimens.com/","type":"primary"},
                    {"label":"三周年官方公告","url":"https://store.steampowered.com/news/app/3052450/view/699907769355993168","type":"primary"},
                ],
            },
        })
    return current, historical


editorial.source_records = source_records_with_morimens


def finalize_audits():
    for prefix in ("", "ios-"):
        trends_path = f"data/{prefix}trends-20261202.json"
        trends = updater.load(trends_path)
        for trend in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = trend.get(key, {})
                audit["reviewedAt"] = "2026-12-02"
                if key == "sourceAudit":
                    audit["changeReason"] = "按12月1日官方榜单、精确90天基准与商店元数据复核；单日位移仅作待验证信号。"
        updater.save(trends_path, trends)

        enrichment_path = f"data/{prefix}enrichment-20261202.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate="2026-09-03",
            currentDate="2026-12-02",
            baselineAvailable=True,
            pending=None,
        )
        updater.save(enrichment_path, enrichment)


def ensure_assets(games_path, manifest_path, filename):
    manifest = updater.load(manifest_path)
    assets = {}
    for bundle in manifest["files"]:
        assets.update(updater.load("assets/" + bundle))
    additions = {}
    for game in updater.load(games_path):
        for suffix, url, size in (
            ("icon", game.get("rankIconUrl") or game.get("iconUrl"), (256, 256)),
            ("store", game.get("screenshotUrl"), (720, 960)),
        ):
            key = f"{int(game['assetRank']):02d}_{suffix}"
            if key not in assets:
                additions[key] = data_uri(url, size)
    if additions:
        updater.save("assets/" + filename, additions)
        manifest["files"].append(filename)
    manifest["date"] = "2026-12-02"
    updater.save(manifest_path, manifest)


def refresh_entry_assets(games_path, previous_path, id_key, manifest_path, filename):
    previous_ids = {str(game[id_key]) for game in updater.load(previous_path)}
    additions = {}
    for game in updater.load(games_path):
        if str(game[id_key]) in previous_ids:
            continue
        rank = int(game["assetRank"])
        additions[f"{rank:02d}_icon"] = data_uri(game.get("rankIconUrl") or game.get("iconUrl"), (256, 256))
        additions[f"{rank:02d}_store"] = data_uri(game["screenshotUrl"], (720, 960))
    if additions:
        updater.save("assets/" + filename, additions)
        manifest = updater.load(manifest_path)
        if filename not in manifest["files"]:
            manifest["files"].append(filename)
        updater.save(manifest_path, manifest)


if __name__ == "__main__":
    updater.main()
    ensure_assets("data/games-20261202.json", "assets/manifest.json", "google-assets-refresh-20261202.json")
    ensure_assets("data/ios-games-20261202.json", "assets/ios-manifest.json", "ios-assets-refresh-20261202.json")
    refresh_entry_assets("data/games-20261202.json", "data/games-20261201.json", "packageName", "assets/manifest.json", "google-entry-assets-20261202.json")
    refresh_entry_assets("data/ios-games-20261202.json", "data/ios-games-20261201.json", "appId", "assets/ios-manifest.json", "ios-entry-assets-20261202.json")
    finalize_audits()
