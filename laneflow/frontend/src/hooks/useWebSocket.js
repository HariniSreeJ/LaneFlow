import { useState, useEffect, useRef, useCallback } from 'react';

export const useWebSocket = (url) => {
    const [state, setState] = useState(null);
    const [status, setStatus] = useState('Connecting');
    const wsRef = useRef(null);

    useEffect(() => {
        let ws;
        let reconnectTimer;

        const connect = () => {
            ws = new WebSocket(url);
            wsRef.current = ws;

            ws.onopen = () => setStatus('Connected');

            ws.onmessage = (event) => {
                try {
                    setState(JSON.parse(event.data));
                } catch { /* ignore */ }
            };

            ws.onclose = () => {
                setStatus('Reconnecting');
                reconnectTimer = setTimeout(connect, 2000);
            };

            ws.onerror = () => setStatus('Error');
        };

        connect();
        return () => {
            clearTimeout(reconnectTimer);
            ws?.close();
        };
    }, [url]);

    const sendCommand = useCallback((cmd) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(cmd));
        }
    }, []);

    return { state, status, sendCommand };
};
