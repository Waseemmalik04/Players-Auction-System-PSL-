from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database import connect, reset_db
from dsa_engine import BST, HashTable, MaxHeap, Queue, Stack, binary_search, merge_sort

router = APIRouter(prefix="/api")


def rows(cur):
    return [dict(r) for r in cur.fetchall()]


def all_players(conn):
    return rows(conn.execute("SELECT * FROM players ORDER BY queue_order"))


def team_map(conn):
    return {t["id"]: t for t in rows(conn.execute("SELECT * FROM teams"))}


def spent_by_team(conn):
    spent = {}
    for r in conn.execute(
        "SELECT team_id, COALESCE(SUM(sold_price),0) s FROM players WHERE status='sold' GROUP BY team_id"
    ):
        spent[r["team_id"]] = r["s"]
    return spent


def auction_queue(players):
    """Queue (FIFO): waiting players in auction order; front = on the table."""
    q = Queue()
    for p in players:
        if p["status"] == "waiting":
            q.enqueue(p)
    return q


def bid_heap(conn, player_id):
    """Max-heap of bids for a player: top = current highest bid."""
    heap = MaxHeap()
    for b in conn.execute("SELECT * FROM bids WHERE player_id=?", (player_id,)):
        heap.push(b["amount"], b["team_id"])
    return heap


def history_stack(conn):
    """Stack (LIFO) of all bids: top = most recent action, used for undo."""
    stack = Stack()
    for b in conn.execute("SELECT * FROM bids ORDER BY id"):
        stack.push(dict(b))
    return stack


@router.get("/dashboard")
def dashboard():
    conn = connect()
    players = all_players(conn)
    teams = team_map(conn)
    spent = spent_by_team(conn)
    sold = [p for p in players if p["status"] == "sold"]
    # BST by base price -> cheapest / most expensive base price, in-order list
    bst = BST()
    for p in players:
        bst.insert(p["base_price"], p)
    ordered = bst.inorder()
    top_sale = max(sold, key=lambda p: p["sold_price"], default=None)
    return {
        "total_players": len(players),
        "sold": len(sold),
        "waiting": sum(1 for p in players if p["status"] == "waiting"),
        "unsold": sum(1 for p in players if p["status"] == "unsold"),
        "total_spent": sum(p["sold_price"] or 0 for p in sold),
        "highest_base": ordered[-1] if ordered else None,
        "top_sale": top_sale,
        "teams": [
            {**t, "spent": spent.get(t["id"], 0),
             "remaining": t["budget"] - spent.get(t["id"], 0),
             "squad": [p for p in sold if p["team_id"] == t["id"]]}
            for t in teams.values()
        ],
        "recent_sales": merge_sort(sold, key=lambda p: -(p["sold_price"] or 0))[:5],
    }


@router.get("/players")
def players(search: str = "", category: str = "", sort: str = "base_desc"):
    conn = connect()
    players = all_players(conn)
    # Hash table lookup demo: exact-name search goes through the hash table
    table = HashTable()
    for p in players:
        table.put(p["name"].lower(), p)
    if search:
        exact = table.get(search.strip().lower())
        if exact:
            players = [exact]
        else:
            # binary search on sorted names for a prefix-free exact check,
            # then fall back to substring filter for partial typing
            names = merge_sort([p["name"] for p in players])
            idx = binary_search(names, search.strip())
            if idx >= 0:
                players = [p for p in players if p["name"] == names[idx]]
            else:
                players = [p for p in players if search.lower() in p["name"].lower()]
    if category:
        players = [p for p in players if p["category"] == category]
    keys = {
        "base_desc": lambda p: -p["base_price"],
        "base_asc": lambda p: p["base_price"],
        "name": lambda p: p["name"].lower(),
    }
    return merge_sort(players, key=keys.get(sort, keys["base_desc"]))


class NewPlayer(BaseModel):
    name: str
    role: str
    category: str
    base_price: int


@router.post("/players")
def add_player(body: NewPlayer):
    conn = connect()
    order = conn.execute("SELECT COALESCE(MAX(queue_order),-1)+1 o FROM players").fetchone()["o"]
    cur = conn.execute(
        "INSERT INTO players(name,role,category,base_price,queue_order) VALUES(?,?,?,?,?)",
        (body.name, body.role, body.category, body.base_price, order),
    )
    conn.commit()
    return {"id": cur.lastrowid}


@router.get("/auction/state")
def auction_state():
    conn = connect()
    players = all_players(conn)
    teams = team_map(conn)
    spent = spent_by_team(conn)
    q = auction_queue(players)
    current = q.peek()
    highest = None
    bids = []
    if current:
        heap = bid_heap(conn, current["id"])
        top = heap.peek()
        if top:
            highest = {"amount": top[0], "team": teams[top[1]]}
        bids = rows(conn.execute(
            "SELECT * FROM bids WHERE player_id=? ORDER BY amount DESC", (current["id"],)))
        for b in bids:
            b["team"] = teams[b["team_id"]]
    stack = history_stack(conn)
    return {
        "current": current,
        "highest_bid": highest,
        "bids": bids,
        "queue": q.to_list()[1:6],
        "queue_size": q.size,
        "can_undo": len(stack) > 0,
        "teams": [
            {**t, "remaining": t["budget"] - spent.get(t["id"], 0)} for t in teams.values()
        ],
    }


class Bid(BaseModel):
    team_id: int
    amount: int


@router.post("/auction/bid")
def place_bid(body: Bid):
    conn = connect()
    players = all_players(conn)
    current = auction_queue(players).peek()
    if not current:
        raise HTTPException(400, "No player is on the auction table.")
    heap = bid_heap(conn, current["id"])
    top = heap.peek()
    minimum = (top[0] + 5) if top else current["base_price"]
    if body.amount < minimum:
        raise HTTPException(400, f"Bid must be at least {minimum} lakh.")
    teams = team_map(conn)
    if body.team_id not in teams:
        raise HTTPException(400, "Unknown team.")
    remaining = teams[body.team_id]["budget"] - spent_by_team(conn).get(body.team_id, 0)
    if body.amount > remaining:
        raise HTTPException(400, "Team does not have enough budget left.")
    conn.execute("INSERT INTO bids(player_id,team_id,amount) VALUES(?,?,?)",
                 (current["id"], body.team_id, body.amount))
    conn.commit()
    return auction_state()


@router.post("/auction/sold")
def mark_sold():
    conn = connect()
    current = auction_queue(all_players(conn)).peek()
    if not current:
        raise HTTPException(400, "No player is on the auction table.")
    top = bid_heap(conn, current["id"]).peek()
    if not top:
        raise HTTPException(400, "No bids yet. Place a bid first or mark unsold.")
    conn.execute("UPDATE players SET status='sold', sold_price=?, team_id=? WHERE id=?",
                 (top[0], top[1], current["id"]))
    conn.commit()
    return auction_state()


@router.post("/auction/unsold")
def mark_unsold():
    conn = connect()
    current = auction_queue(all_players(conn)).peek()
    if not current:
        raise HTTPException(400, "No player is on the auction table.")
    conn.execute("UPDATE players SET status='unsold' WHERE id=?", (current["id"],))
    conn.commit()
    return auction_state()


@router.post("/auction/undo")
def undo_bid():
    """Stack pop: remove the most recent bid."""
    conn = connect()
    last = history_stack(conn).pop()
    if not last:
        raise HTTPException(400, "Nothing to undo.")
    conn.execute("DELETE FROM bids WHERE id=?", (last["id"],))
    conn.commit()
    return auction_state()


@router.post("/reset")
def reset():
    reset_db()
    return {"ok": True}
