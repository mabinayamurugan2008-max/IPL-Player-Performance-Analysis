import pandas as pd

d = pd.read_csv("deliveries.csv")
m = pd.read_csv("matches.csv")[["id", "season"]]
d = d[d["inning"] <= 2].merge(m, left_on="match_id", right_on="id")  # skips super overs
keys = ["season", "player"]

# Batting
d["faced"] = d["extras_type"] != "wides"
bat = d.rename(columns={"batter": "player"}).groupby(keys).agg(
    runs=("batsman_runs", "sum"), balls=("faced", "sum"))
outs = d[d["player_dismissed"].notna() & (d["dismissal_kind"] != "retired hurt")]
outs = outs.rename(columns={"player_dismissed": "player"}).groupby(keys).size()
bat["outs"] = outs.reindex(bat.index, fill_value=0)
bat["strike_rate"] = (bat["runs"] / bat["balls"] * 100).round(2)
bat["average"] = (bat["runs"] / bat["outs"].where(bat["outs"] > 0)).round(2)

# Bowling
d["legal"] = ~d["extras_type"].isin(["wides", "noballs"])
not_charged = d["extras_type"].isin(["byes", "legbyes", "penalty"])
d["conceded"] = d["total_runs"].where(~not_charged, d["batsman_runs"])
d["wicket"] = d["dismissal_kind"].isin(
    ["bowled", "caught", "lbw", "stumped", "caught and bowled", "hit wicket"])
bowl = d.rename(columns={"bowler": "player"}).groupby(keys).agg(
    balls=("legal", "sum"), runs=("conceded", "sum"), wickets=("wicket", "sum"))
bowl["economy"] = (bowl["runs"] / bowl["balls"] * 6).round(2)

bat.to_csv("batting.csv")
bowl.to_csv("bowling.csv")
print("Done!")