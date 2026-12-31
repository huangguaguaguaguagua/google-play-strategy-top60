#!/usr/bin/env python3
"""Capture the December 31 official US charts."""
import daily_update_20261228 as pipeline

DATE, STAMP, PREV, BASELINE = "2026-12-31", "20261231", "20261230", "2026-10-02"
LAST_THRONE = "com.wargame.lastking.gp"
original_records = pipeline.records


def records_with_last_throne(prefix, key):
    current, history = original_records(prefix, key)
    if prefix or LAST_THRONE in current or LAST_THRONE in history:
        return current, history
    store = pipeline.play_metadata(LAST_THRONE)
    assert store["released"] and store["screenshot"] != store["icon"]
    game = dict(
        packageName=LAST_THRONE, assetRank=86, gameName="Last Throne", store="googlePlay",
        storeUrl=store["url"], developer=store["developer"], releaseDate=store["released"],
        releaseDateIso=store["released"], iconUrl=store["icon"], rankIconUrl=store["icon"],
        screenshotUrl=store["screenshot"], genre="中世纪SLG / 城建 / 联盟4X",
        keywords="中世纪；王国重建；城建；兵种；征服；联盟；王位",
        shortDescription="从重建失落的中世纪王国入手，发展城堡、军队和联盟竞争。",
        description="美国区商店以从领主到国王的 progression 切入，用城堡重建、领土竞争和联盟军队推进。", note="",
        totalInstalls=store["downloads"], recentInstalls30d="", updatedDate=store["updated"],
    )
    company = dict(en="Tuyoo Games (HK) Limited / Tuyoo", cn="Tuyoo Games 香港发行；疑似途游游戏体系",
                   confidence="香港发行主体已核实；最终集团疑似", source=store["url"],
                   basis="Google美国区发布者法律栏列香港实体，并使用tuyooglobal.com产品客服域；不足以确证该实体的直接股权。")
    details = pipeline.trend(
        "", f"Google美国区商品页记录{store['released']}上架。可见的首发期入口是重建中世纪王国、由孤身领主争夺王位；城建与军队接续到联盟征服。仍处首发验证。",
        "这是仓库同口径历史中的首次可见样本。",
        "12月25日商店显示更新，未找到能解释首次进榜的重大转折；首发获客渠道与付费来源没有公开分项。",
        "当前官方商店素材突出中世纪城堡、王国重建和战斗军团。尚无可交叉核验的历史广告样本，不能断言已从一类素材迁移到另一类。",
        "未来两份Android有效快照先检查能否继续留榜并脱离第60；不以一份榜外推增长。", store["url"],
    )
    details["sourceAudit"].update(confidence="中", basis="只有Google美国区商品页公开图与描述；没有独立广告样本。", evidenceNote="不推断投放规模。")
    details["lifecycleAudit"].update(confidence="中", evidenceNote="上架与商品页更新可核验，未发现可确认的重大转折。")
    history[LAST_THRONE] = (game, company, details)
    return current, history

if __name__ == "__main__":
    for module in (pipeline, pipeline.ed):
        module.DATE, module.STAMP, module.PREV, module.BASELINE = DATE, STAMP, PREV, BASELINE
    pipeline.records = records_with_last_throne
    pipeline.main()
