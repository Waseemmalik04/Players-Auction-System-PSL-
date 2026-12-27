import { useEffect, useState } from 'react'
import { Gavel, Home, Info, RotateCcw, Search, Trophy, Undo2, Users } from 'lucide-react'
import hero from './assets/images/psl-hero.jpg'
import logo from './assets/images/logo.svg'

const api = async (path, options) => {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...options })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.detail || 'Something went wrong')
  return data
}
const lakh = (n) => `Rs. ${n} lakh`

export default function App() {
  const [tab, setTab] = useState('dashboard')
  const [dash, setDash] = useState(null)
  const [players, setPlayers] = useState([])
  const [state, setState] = useState(null)
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [sort, setSort] = useState('base_desc')
  const [teamId, setTeamId] = useState('')
  const [amount, setAmount] = useState('')
  const [msg, setMsg] = useState('')
  const [form, setForm] = useState({ name: '', role: 'Batsman', category: 'Silver', base_price: 30 })

  const load = async () => {
    try {
      const [d, s] = await Promise.all([api('/api/dashboard'), api('/api/auction/state')])
      setDash(d); setState(s)
      if (!teamId && s.teams?.length) setTeamId(String(s.teams[0].id))
    } catch (e) { setMsg(e.message) }
  }
  const loadPlayers = async () => {
    const q = new URLSearchParams({ search, category, sort })
    setPlayers(await api(`/api/players?${q}`))
  }
  useEffect(() => { load() }, [])
  useEffect(() => { loadPlayers() }, [search, category, sort])

  const act = async (fn) => {
    setMsg('')
    try { const s = await fn(); if (s?.teams) setState(s); await load(); await loadPlayers() }
    catch (e) { setMsg(e.message) }
  }
  const bid = () => act(() => api('/api/auction/bid', {
    method: 'POST', body: JSON.stringify({ team_id: Number(teamId), amount: Number(amount) }),
  }))

  const tabs = [
    ['dashboard', Home, 'Dashboard'], ['players', Users, 'Players'],
    ['auction', Gavel, 'Auction'], ['about', Info, 'About'],
  ]

  return (
    <div className="app">
      <header className="topbar">
        <img src={logo} alt="logo" className="logo" />
        <div>
          <h1>PSL Players Auction System</h1>
          <p>Pakistan Super League &middot; Data Structures Project</p>
        </div>
        <button className="ghost" onClick={() => act(() => api('/api/reset', { method: 'POST' }))}>
          <RotateCcw size={16} /> Reset Demo
        </button>
      </header>

      <nav className="nav">
        {tabs.map(([id, Icon, label]) => (
          <button key={id} className={tab === id ? 'active' : ''} onClick={() => setTab(id)}>
            <Icon size={17} /> {label}
          </button>
        ))}
      </nav>

      {msg && <div className="alert">{msg}</div>}

      {tab === 'dashboard' && dash && (
        <main>
          <section className="hero" style={{ backgroundImage: `url(${hero})` }}>
            <div className="hero-text">
              <h2>Green Shirts. Golden Gavel.</h2>
              <p>{dash.total_players} players &middot; 6 PSL teams &middot; live bidding with Heap, Queue, Stack, Hash Table and BST.</p>
            </div>
          </section>
          <section className="stats">
            <div className="stat"><span>{dash.total_players}</span><label>Total Players</label></div>
            <div className="stat"><span>{dash.sold}</span><label>Sold</label></div>
            <div className="stat"><span>{dash.waiting}</span><label>Waiting in Queue</label></div>
            <div className="stat"><span>{dash.unsold}</span><label>Unsold</label></div>
            <div className="stat gold"><span>{lakh(dash.total_spent)}</span><label>Total Spent</label></div>
          </section>
          {dash.top_sale && (
            <section className="card highlight">
              <Trophy /> Top sale so far: <b>{dash.top_sale.name}</b> — {lakh(dash.top_sale.sold_price)}
            </section>
          )}
          <h3 className="section-title">Team Budgets &amp; Squads</h3>
          <section className="grid">
            {dash.teams.map((t) => (
              <div className="card team" key={t.id} style={{ borderTop: `5px solid ${t.color}` }}>
                <h4>{t.name} <span className="badge">{t.short}</span></h4>
                <p>Budget left: <b>{lakh(t.remaining)}</b> &middot; Spent: {lakh(t.spent)}</p>
                <div className="bar"><div style={{ width: `${(t.spent / t.budget) * 100}%`, background: t.color }} /></div>
                <ul>{t.squad.map((p) => <li key={p.id}>{p.name} — {lakh(p.sold_price)}</li>)}</ul>
                {t.squad.length === 0 && <p className="muted">No players bought yet.</p>}
              </div>
            ))}
          </section>
        </main>
      )}

      {tab === 'players' && (
        <main>
          <h3 className="section-title">Players Pool</h3>
          <div className="toolbar">
            <label className="search"><Search size={16} />
              <input placeholder="Search player (hash + binary search)..." value={search}
                onChange={(e) => setSearch(e.target.value)} />
            </label>
            <select value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">All Categories</option>
              {['Platinum', 'Diamond', 'Gold', 'Silver', 'Emerging'].map((c) => <option key={c}>{c}</option>)}
            </select>
            <select value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="base_desc">Base price: high to low</option>
              <option value="base_asc">Base price: low to high</option>
              <option value="name">Name A-Z</option>
            </select>
          </div>
          <section className="grid">
            {players.map((p) => (
              <div className="card player" key={p.id}>
                <h4>{p.name}</h4>
                <p>{p.role} &middot; <span className="badge gold-badge">{p.category}</span></p>
                <p>Base price: <b>{lakh(p.base_price)}</b></p>
                <p className={`status ${p.status}`}>
                  {p.status === 'sold' ? `SOLD — ${lakh(p.sold_price)}` : p.status.toUpperCase()}
                </p>
              </div>
            ))}
          </section>
          <section className="card">
            <h4>Add Player to Auction Queue</h4>
            <div className="toolbar">
              <input placeholder="Player name" value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })} />
              <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                {['Batsman', 'Fast Bowler', 'Spin Bowler', 'All-Rounder', 'Wicket Keeper'].map((r) => <option key={r}>{r}</option>)}
              </select>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {['Platinum', 'Diamond', 'Gold', 'Silver', 'Emerging'].map((c) => <option key={c}>{c}</option>)}
              </select>
              <input type="number" min="1" value={form.base_price}
                onChange={(e) => setForm({ ...form, base_price: Number(e.target.value) })} />
              <button className="primary" onClick={() => act(async () => {
                await api('/api/players', { method: 'POST', body: JSON.stringify(form) })
                setForm({ ...form, name: '' })
              })}>Add Player</button>
            </div>
          </section>
        </main>
      )}

      {tab === 'auction' && state && (
        <main>
          <h3 className="section-title">Live Auction Table</h3>
          {state.current ? (
            <>
              <section className="card auction-card">
                <p className="muted">Now on the table (front of the Queue) &middot; {state.queue_size} players in queue</p>
                <h2>{state.current.name}</h2>
                <p>{state.current.role} &middot; <span className="badge gold-badge">{state.current.category}</span>
                  &middot; Base price <b>{lakh(state.current.base_price)}</b></p>
                {state.highest_bid ? (
                  <p className="highest">Highest bid (Heap top): <b>{lakh(state.highest_bid.amount)}</b>
                    {' '}by <b style={{ color: state.highest_bid.team.color }}>{state.highest_bid.team.name}</b></p>
                ) : <p className="highest">No bids yet — opening bid starts at base price.</p>}
                <div className="toolbar">
                  <select value={teamId} onChange={(e) => setTeamId(e.target.value)}>
                    {state.teams.map((t) => (
                      <option key={t.id} value={t.id}>{t.name} (left {lakh(t.remaining)})</option>
                    ))}
                  </select>
                  <input type="number" placeholder="Bid amount (lakh)" value={amount}
                    onChange={(e) => setAmount(e.target.value)} />
                  <button className="primary" onClick={bid}><Gavel size={16} /> Place Bid</button>
                  <button className="gold-btn" onClick={() => act(() => api('/api/auction/sold', { method: 'POST' }))}>
                    SOLD!
                  </button>
                  <button className="ghost" onClick={() => act(() => api('/api/auction/unsold', { method: 'POST' }))}>
                    Unsold / Next
                  </button>
                  <button className="ghost" disabled={!state.can_undo}
                    onClick={() => act(() => api('/api/auction/undo', { method: 'POST' }))}>
                    <Undo2 size={16} /> Undo Bid (Stack)
                  </button>
                </div>
              </section>
              <div className="two-col">
                <section className="card">
                  <h4>Bid History (highest first)</h4>
                  {state.bids.length === 0 && <p className="muted">No bids for this player yet.</p>}
                  <ul>{state.bids.map((b) => (
                    <li key={b.id}><b style={{ color: b.team.color }}>{b.team.name}</b> — {lakh(b.amount)}</li>
                  ))}</ul>
                </section>
                <section className="card">
                  <h4>Up Next in Queue (FIFO)</h4>
                  <ol>{state.queue.map((p) => <li key={p.id}>{p.name} — base {lakh(p.base_price)}</li>)}</ol>
                  {state.queue.length === 0 && <p className="muted">Queue is empty after this player.</p>}
                </section>
              </div>
            </>
          ) : (
            <section className="card"><h4>Auction finished!</h4>
              <p>Every player has been sold or marked unsold. Check the Dashboard for squads,
                or press Reset Demo to run the auction again.</p></section>
          )}
        </main>
      )}

      {tab === 'about' && (
        <main>
          <h3 className="section-title">About This Project</h3>
          <section className="card about">
            <img src={logo} alt="logo" className="logo big" />
            <h2>PSL Players Auction System</h2>
            <p><b>Supervisor:</b> Muhammad Arshad</p>
            <p><b>Department:</b> Department of Computer Science</p>
            <p><b>University:</b> University of Layyah</p>
            <p><b>Subject:</b> Data Structures</p>
          </section>
          <section className="card">
            <h4>How Data Structures Are Implemented</h4>
            <ul className="dsa-list">
              <li><b>Max Heap</b> — all bids for the current player; the highest bid is always on top in O(1), insert O(log n).</li>
              <li><b>Queue (FIFO)</b> — players wait in auction order; the front of the queue is on the auction table.</li>
              <li><b>Stack (LIFO)</b> — bid history; Undo pops the most recent bid.</li>
              <li><b>Hash Table</b> — player lookup by name with djb2 hashing and separate chaining, average O(1).</li>
              <li><b>Binary Search Tree</b> — players keyed by base price; in-order traversal gives price-sorted order.</li>
              <li><b>Merge Sort</b> — sorting the players pool by price or name in O(n log n).</li>
              <li><b>Binary Search</b> — exact player search over the sorted name list in O(log n).</li>
              <li><b>Array / List</b> — team squads, bid history and dashboard statistics.</li>
            </ul>
            <p className="muted">Demo data: 24 players and 6 PSL teams with a demo budget of Rs. 500 lakh each.
              Prices are sample values for the semester project, not official PSL figures.</p>
          </section>
        </main>
      )}

      <footer>PSL Players Auction System &middot; Department of Computer Science, University of Layyah</footer>
    </div>
  )
}
