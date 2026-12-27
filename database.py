import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "auction.db")

TEAMS = [
    ("Lahore Qalandars", "LQ", "#0b7a3e", 500),   # budget in lakh PKR (demo)
    ("Karachi Kings", "KK", "#1d4ed8", 500),
    ("Islamabad United", "IU", "#dc2626", 500),
    ("Peshawar Zalmi", "PZ", "#eab308", 500),
    ("Quetta Gladiators", "QG", "#7c3aed", 500),
    ("Multan Sultans", "MS", "#0f766e", 500),
]

# name, role, category, base price (lakh PKR, demo data)
PLAYERS = [
    ("Babar Azam", "Batsman", "Platinum", 200),
    ("Shaheen Shah Afridi", "Fast Bowler", "Platinum", 180),
    ("Mohammad Rizwan", "Wicket Keeper", "Platinum", 170),
    ("Shadab Khan", "All-Rounder", "Platinum", 150),
    ("Fakhar Zaman", "Batsman", "Platinum", 140),
    ("Naseem Shah", "Fast Bowler", "Diamond", 120),
    ("Haris Rauf", "Fast Bowler", "Diamond", 110),
    ("Saim Ayub", "Batsman", "Diamond", 100),
    ("Imad Wasim", "All-Rounder", "Diamond", 90),
    ("Azam Khan", "Wicket Keeper", "Diamond", 85),
    ("Iftikhar Ahmed", "All-Rounder", "Gold", 75),
    ("Usama Mir", "Spin Bowler", "Gold", 70),
    ("Abdullah Shafique", "Batsman", "Gold", 65),
    ("Mohammad Amir", "Fast Bowler", "Gold", 80),
    ("Abrar Ahmed", "Spin Bowler", "Gold", 60),
    ("Sahibzada Farhan", "Batsman", "Silver", 45),
    ("Khushdil Shah", "All-Rounder", "Silver", 40),
    ("Zaman Khan", "Fast Bowler", "Silver", 42),
    ("Haseebullah Khan", "Wicket Keeper", "Silver", 35),
    ("Aamer Jamal", "All-Rounder", "Silver", 38),
    ("Usman Khan", "Batsman", "Silver", 50),
    ("Shahnawaz Dahani", "Fast Bowler", "Emerging", 25),
    ("Ihsanullah", "Fast Bowler", "Emerging", 28),
    ("Ali Raza", "Fast Bowler", "Emerging", 20),
]


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS teams(
            id INTEGER PRIMARY KEY, name TEXT, short TEXT, color TEXT, budget INTEGER);
        CREATE TABLE IF NOT EXISTS players(
            id INTEGER PRIMARY KEY, name TEXT, role TEXT, category TEXT,
            base_price INTEGER, status TEXT DEFAULT 'waiting',
            team_id INTEGER, sold_price INTEGER, queue_order INTEGER);
        CREATE TABLE IF NOT EXISTS bids(
            id INTEGER PRIMARY KEY, player_id INTEGER, team_id INTEGER, amount INTEGER);
        """
    )
    if conn.execute("SELECT COUNT(*) c FROM teams").fetchone()["c"] == 0:
        seed(conn)
    conn.commit()
    conn.close()


def seed(conn):
    conn.executemany("INSERT INTO teams(name,short,color,budget) VALUES(?,?,?,?)", TEAMS)
    for i, (name, role, cat, price) in enumerate(PLAYERS):
        conn.execute(
            "INSERT INTO players(name,role,category,base_price,queue_order) VALUES(?,?,?,?,?)",
            (name, role, cat, price, i),
        )


def reset_db():
    conn = connect()
    conn.executescript("DELETE FROM bids; DELETE FROM players; DELETE FROM teams;")
    seed(conn)
    conn.commit()
    conn.close()
