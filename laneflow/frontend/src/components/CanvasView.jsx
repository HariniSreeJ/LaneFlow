import React, { useRef, useEffect } from 'react';

// Grid bounds from backend environment.py
// 5 rows x 6 cols, X_OFFSET=50, Y_OFFSET=50, X_SCALE=120, Y_SCALE=100
const GRID_MIN_X = 50 - 30;
const GRID_MAX_X = 50 + 5 * 120 + 30;   // 680
const GRID_MIN_Y = 50 - 30;
const GRID_MAX_Y = 50 + 4 * 100 + 30;   // 480

export const CanvasView = ({ state }) => {
    const wrapRef  = useRef(null);
    const canvasRef = useRef(null);

    // Map a backend coordinate to canvas pixels, respecting current canvas size
    const project = (bx, by, cw, ch) => {
        const scaleX = cw / (GRID_MAX_X - GRID_MIN_X);
        const scaleY = ch / (GRID_MAX_Y - GRID_MIN_Y);
        return {
            x: (bx - GRID_MIN_X) * scaleX,
            y: (by - GRID_MIN_Y) * scaleY,
        };
    };

    useEffect(() => {
        const canvas  = canvasRef.current;
        const wrapper = wrapRef.current;
        if (!canvas || !wrapper) return;

        // Resize canvas to fill wrapper
        const { width, height } = wrapper.getBoundingClientRect();
        canvas.width  = Math.floor(width);
        canvas.height = Math.floor(height);

        const ctx = canvas.getContext('2d');
        const W = canvas.width;
        const H = canvas.height;

        const px = (bx, by) => project(bx, by, W, H);

        ctx.clearRect(0, 0, W, H);
        ctx.fillStyle = '#0b0d18';
        ctx.fillRect(0, 0, W, H);

        // Subtle dot grid
        ctx.fillStyle = 'rgba(255,255,255,0.03)';
        for (let x = 0; x < W; x += 40) {
            for (let y = 0; y < H; y += 40) {
                ctx.beginPath();
                ctx.arc(x, y, 1, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        if (!state) return;

        // --- PLANNED ROUTES ---
        if (state.robots) {
            state.robots.forEach(robot => {
                const route = robot.route;
                if (!route || route.length < 2) return;
                ctx.save();
                ctx.setLineDash([4, 7]);
                ctx.strokeStyle = robot.color + '40';
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                const p0 = px(route[0].x, route[0].y);
                ctx.moveTo(p0.x, p0.y);
                for (let i = 1; i < route.length; i++) {
                    const pi = px(route[i].x, route[i].y);
                    ctx.lineTo(pi.x, pi.y);
                }
                ctx.stroke();
                ctx.restore();

                // Goal diamond
                if (route.length > 1) {
                    const g = px(route[route.length - 1].x, route[route.length - 1].y);
                    ctx.save();
                    ctx.fillStyle   = robot.color + '90';
                    ctx.strokeStyle = robot.color;
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(g.x, g.y - 7);
                    ctx.lineTo(g.x + 5, g.y);
                    ctx.lineTo(g.x, g.y + 7);
                    ctx.lineTo(g.x - 5, g.y);
                    ctx.closePath();
                    ctx.fill();
                    ctx.stroke();
                    ctx.restore();
                }
            });
        }

        // --- LANES ---
        if (state.lanes) {
            state.lanes.forEach(lane => {
                const heat = state.heatmap ? (state.heatmap[lane.id] || 0) : 0;
                const s = px(lane.source.x, lane.source.y);
                const t = px(lane.target.x, lane.target.y);

                ctx.beginPath();
                ctx.moveTo(s.x, s.y);
                ctx.lineTo(t.x, t.y);
                ctx.setLineDash([]);

                if (heat > 0.01) {
                    const g = Math.floor(200 * (1 - heat));
                    ctx.strokeStyle = `rgba(255,${g},30,${0.5 + heat * 0.4})`;
                    ctx.lineWidth = 2 + heat * 3.5;
                } else if (lane.is_intersection) {
                    ctx.strokeStyle = 'rgba(248,113,113,0.35)';
                    ctx.lineWidth = 2;
                } else {
                    ctx.strokeStyle = 'rgba(255,255,255,0.12)';
                    ctx.lineWidth = 1.5;
                }
                ctx.stroke();
            });
        }

        // --- WAYPOINT NODES ---
        if (state.lanes) {
            const drawn = new Set();
            state.lanes.forEach(lane => {
                [lane.source, lane.target].forEach(n => {
                    const key = `${n.x},${n.y}`;
                    if (drawn.has(key)) return;
                    drawn.add(key);
                    const p = px(n.x, n.y);
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, lane.is_intersection ? 4.5 : 3, 0, Math.PI * 2);
                    ctx.fillStyle = lane.is_intersection
                        ? 'rgba(248,113,113,0.55)'
                        : 'rgba(255,255,255,0.22)';
                    ctx.fill();
                });
            });
        }

        // --- ROBOTS ---
        if (state.robots) {
            state.robots.forEach(robot => {
                const { x: bx, y: by, id, color, state: st, speed } = robot;
                const { x, y } = px(bx, by);

                // Glow
                if (st === 'MOVING') {
                    const grad = ctx.createRadialGradient(x, y, 4, x, y, 20);
                    grad.addColorStop(0, color + '28');
                    grad.addColorStop(1, 'transparent');
                    ctx.fillStyle = grad;
                    ctx.beginPath();
                    ctx.arc(x, y, 20, 0, Math.PI * 2);
                    ctx.fill();
                }

                // Body
                const bodyColor = st === 'WAITING'  ? '#facc15'
                                : st === 'FINISHED' ? '#4ade80'
                                : color;
                ctx.beginPath();
                ctx.arc(x, y, 9, 0, Math.PI * 2);
                ctx.fillStyle = bodyColor;
                ctx.fill();
                ctx.lineWidth = 1.5;
                ctx.strokeStyle = 'rgba(255,255,255,0.25)';
                ctx.stroke();

                // Inner dot
                ctx.beginPath();
                ctx.arc(x, y, 3, 0, Math.PI * 2);
                ctx.fillStyle = 'rgba(255,255,255,0.55)';
                ctx.fill();

                // ID label
                ctx.font = 'bold 11px Inter, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillStyle = '#e2e8f0';
                ctx.fillText(id, x, y - 15);

                // Speed (small, below robot)
                if (st === 'MOVING') {
                    ctx.font = '9px Inter, monospace';
                    ctx.fillStyle = color + '99';
                    ctx.fillText(`${speed}`, x, y + 23);
                }
            });
        }

        ctx.textAlign = 'left';
        ctx.setLineDash([]);
    }, [state]);

    // Re-draw when window resizes too
    useEffect(() => {
        const obs = new ResizeObserver(() => {
            if (canvasRef.current && wrapRef.current) {
                const { width, height } = wrapRef.current.getBoundingClientRect();
                canvasRef.current.width  = Math.floor(width);
                canvasRef.current.height = Math.floor(height);
            }
        });
        if (wrapRef.current) obs.observe(wrapRef.current);
        return () => obs.disconnect();
    }, []);

    return (
        <div ref={wrapRef} style={{ width: '100%', height: '100%', position: 'relative' }}>
            <canvas
                ref={canvasRef}
                style={{ display: 'block', width: '100%', height: '100%', borderRadius: '4px' }}
            />
        </div>
    );
};
