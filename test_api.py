import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import database
database.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")
database.init_db()
from routes.api import auction_state, dashboard, mark_sold, place_bid, players, undo_bid, Bid

def test_seed_and_dashboard():
    d = dashboard()
    assert d["total_players"] == 24
    assert len(d["teams"]) == 6
    assert d["waiting"] == 24

def test_bid_sold_flow():
    state = auction_state()
    assert state["current"]["name"] == "Babar Azam"  # front of queue
    place_bid(Bid(team_id=1, amount=200))
    place_bid(Bid(team_id=2, amount=220))
    state = auction_state()
    assert state["highest_bid"]["amount"] == 220  # heap top
    undo_bid()  # stack pop removes 220
    assert auction_state()["highest_bid"]["amount"] == 200
    place_bid(Bid(team_id=2, amount=230))
    mark_sold()
    d = dashboard()
    assert d["sold"] == 1 and d["top_sale"]["sold_price"] == 230

def test_search():
    assert players(search="Babar Azam")[0]["name"] == "Babar Azam"
    assert len(players(category="Platinum")) == 5
