import { useState, useCallback } from 'react';
import { useWebSocket } from './hooks/useWebSocket';
import { CanvasView } from './components/CanvasView';
import './App.css';

const EVENT_COLORS = {
    reroute:  '#fb923c',
    deadlock: '#f87171',
    safety:   '#a78bfa',
    goal:     '#4ade80',
    waiting:  '#facc15',
};

function App() {
    const { state, status, sendCommand } = useWebSocket('ws://127.0.0.1:8080/ws');
    const [paused, setPaused]     = useState(false);
    const [speed, setSpeed]       = useState(1.0);

    const metrics = state?.metrics || {};
    const events  = state?.events  || [];

    const togglePause = useCallback(() => {
        const next = !paused;
        setPaused(next);
        sendCommand({ action: next ? 'pause' : 'resume' });
    }, [paused, sendCommand]);

    const handleSpeed = useCallback((e) => {
        const val = parseFloat(e.target.value);
        setSpeed(val);
        sendCommand({ action: 'set_speed', value: val });
    }, [sendCommand]);

    return (
        <div className="app">

            {/* ── TOP BAR ── */}
            <header className="topbar">
                <div className="brand">
                    <span className="brand-name">LaneFlow <em>AMR</em></span>
                    <span className="brand-sub">Lane-Aware Multi-Robot Traffic Control</span>
                </div>

                <div className="controls">
                    <div className="speed-control">
                        <label>Speed</label>
                        <input
                            type="range"
                            min="0.25"
                            max="3"
                            step="0.25"
                            value={speed}
                            onChange={handleSpeed}
                        />
                        <span className="speed-val">{speed}x</span>
                    </div>

                    <button
                        className={`btn-pause ${paused ? 'paused' : ''}`}
                        onClick={togglePause}
                    >
                        {paused ? 'Resume' : 'Pause'}
                    </button>

                    <span className={`conn-badge ${status === 'Connected' ? 'on' : 'off'}`}>
                        <span className="dot" />
                        {status}
                    </span>
                </div>
            </header>

            {/* ── BODY ── */}
            <div className="body">

                {/* Left sidebar */}
                <aside className="sidebar">
                    {/* KPI strip */}
                    <div className="kpi-grid">
                        <div className="kpi">
                            <span className="kpi-label">Tasks Done</span>
                            <span className="kpi-value cyan">{metrics.total_tasks ?? 0}</span>
                        </div>
                        <div className="kpi">
                            <span className="kpi-label">Deadlocks</span>
                            <span className="kpi-value red">{metrics.deadlocks_resolved ?? 0}</span>
                        </div>
                        <div className="kpi">
                            <span className="kpi-label">Moving</span>
                            <span className="kpi-value green">{metrics.active ?? 0}</span>
                        </div>
                        <div className="kpi">
                            <span className="kpi-label">Waiting</span>
                            <span className="kpi-value yellow">{metrics.waiting ?? 0}</span>
                        </div>
                        <div className="kpi">
                            <span className="kpi-label">Throughput</span>
                            <span className="kpi-value cyan" style={{fontSize: '20px'}}>{metrics.throughput ?? 0} <small style={{fontSize: '10px', color: 'var(--muted)'}}>tasks/m</small></span>
                        </div>
                        <div className="kpi">
                            <span className="kpi-label">Avg. Delay</span>
                            <span className="kpi-value orange" style={{fontSize: '20px'}}>{metrics.avg_delay ?? 0} <small style={{fontSize: '10px', color: 'var(--muted)'}}>ticks</small></span>
                        </div>
                    </div>

                    {/* Robot fleet table */}
                    <section className="section">
                        <h3 className="section-title">Robot Fleet</h3>
                        <div className="fleet-table-wrap">
                            <table className="fleet-table">
                                <thead>
                                    <tr>
                                        <th>Robot</th>
                                        <th>State</th>
                                        <th>Goal</th>
                                        <th>Tasks</th>
                                        <th>Reroutes</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {(state?.robots || []).map(r => (
                                        <tr key={r.id}>
                                            <td className="robot-id-cell">
                                                <span className="badge-dot" style={{ background: r.color }} />
                                                {r.id}
                                            </td>
                                            <td>
                                                <span className={`state-chip ${r.state.toLowerCase()}`}>
                                                    {r.state}
                                                </span>
                                            </td>
                                            <td className="mono">{r.goal}</td>
                                            <td>{r.tasks}</td>
                                            <td>{r.reroutes}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </section>

                    {/* Heatmap legend */}
                    <section className="section" style={{ marginTop: 'auto' }}>
                        <h3 className="section-title">Heatmap</h3>
                        <div className="heatmap-bar" />
                        <div className="heatmap-labels">
                            <span>Low</span>
                            <span>High</span>
                        </div>
                        <div className="lane-type-list">
                            <div className="lt-row"><span className="lt-swatch intersection" />Intersection lane</div>
                            <div className="lt-row"><span className="lt-swatch normal" />Normal lane</div>
                        </div>
                    </section>
                </aside>

                {/* Canvas */}
                <main className="canvas-wrap">
                    {paused && (
                        <div className="paused-overlay">
                            <span>Simulation Paused</span>
                        </div>
                    )}
                    <CanvasView state={state} />
                </main>

                {/* Right: event log */}
                <aside className="event-panel">
                    <h3 className="section-title">Live Events</h3>
                    <div className="event-list">
                        {[...events].reverse().slice(0, 30).map((ev, i) => (
                            <div key={i} className="event-row" style={{ borderLeftColor: EVENT_COLORS[ev.type] || '#555' }}>
                                <div className="event-meta">
                                    <span className="event-robot" style={{ color: getRobotColor(state, ev.robot) }}>{ev.robot}</span>
                                    <span className="event-type" style={{ color: EVENT_COLORS[ev.type] || '#888' }}>{ev.type}</span>
                                    <span className="event-time">{ev.ts}</span>
                                </div>
                                <div className="event-msg">{ev.msg}</div>
                            </div>
                        ))}
                        {events.length === 0 && <div className="no-events">Awaiting events...</div>}
                    </div>

                    <section className="section" style={{ marginTop: 'auto' }}>
                        <h3 className="section-title">Robot Index</h3>
                        <div className="robot-index">
                            {(state?.robots || []).map(r => (
                                <div key={r.id} className="ri-row">
                                    <span className="badge-dot" style={{ background: r.color }} />
                                    <span className="ri-id">{r.id}</span>
                                    <span className="ri-event">{r.last_event || '—'}</span>
                                </div>
                            ))}
                        </div>
                    </section>
                </aside>
            </div>
        </div>
    );
}

function getRobotColor(state, robotId) {
    if (!state?.robots) return '#aaa';
    const r = state.robots.find(r => r.id === robotId);
    return r?.color || '#aaa';
}

export default App;
