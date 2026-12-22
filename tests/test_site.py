import datetime as dt


def test_current_season_starts_in_september():
    from pattullometrics.update import current_season
    assert current_season(dt.date(2026, 10, 18)) == 2026
    assert current_season(dt.date(2027, 4, 2)) == 2026
    assert current_season(dt.date(2027, 9, 1)) == 2027


def test_card_template_and_pages_ship():
    from pattullometrics import site
    from pattullometrics.cards import TEMPLATE
    assert "/*__DATA__*/null" in TEMPLATE.read_text(encoding="utf-8")
    for f in [site.INDEX_TEMPLATE, site.HOME_TEMPLATE, *(site.TEMPLATE.with_name(n) for n in
                                                        [*site.GOALIE_PAGES.values(), *site.TEAM_PAGES.values()])]:
        assert f.exists(), f
    assert len(site.code_hash()) == 64   # reads every module it depends on, here and in the stats packages


def test_rookies_follow_the_nhl_rule(monkeypatch):
    import pandas as pd
    from pattullometrics import site
    gp = {2023: {1: 30, 2: 10, 3: 5, 4: 3}, 2024: {2: 7, 4: 2}}
    monkeypatch.setattr(site, "_season_gp", lambda y, goalie: gp.get(y, {}))
    df = pd.DataFrame([
        {"player_id": 1, "birth_date": "2003-01-01", "first_season_for_game_type": 20232024},  # 30 games in 2023-24
        {"player_id": 2, "birth_date": "2003-01-01", "first_season_for_game_type": 20232024},  # 6+ in two seasons
        {"player_id": 3, "birth_date": "2003-01-01", "first_season_for_game_type": 20232024},  # a 5-game cameo: rookie
        {"player_id": 4, "birth_date": "1998-09-14", "first_season_for_game_type": 20232024},  # 27 on Sept 15: not
        {"player_id": 5, "birth_date": "2006-03-01", "first_season_for_game_type": 20252026},  # first season: rookie
        {"player_id": 6, "birth_date": "1999-09-16", "first_season_for_game_type": 20252026},  # turns 26 after Sept 15
    ])
    assert site._rookies(2025, False, df) == {3, 5, 6}

