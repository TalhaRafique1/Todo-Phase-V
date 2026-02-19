/**
 * WebSocket Hook
 * Manage real-time task synchronization via WebSocket
 */

import { useEffect, useRef, useCallback, useState } from 'react';
import { useAuth } from './useAuth';

interface WebSocketMessage {
  type: 'task_created' | 'task_updated' | 'task_deleted' | 'task_completed' | 'subscribe' | 'subscribe_all' | 'unsubscribe' | 'ping' | 'pong';
  data?: any;
  timestamp?: string;
  task_ids?: string[];
}

interface UseWebSocketOptions {
  enabled?: boolean;
  onTaskCreated?: (data: any) => void;
  onTaskUpdated?: (data: any) => void;
  onTaskDeleted?: (data: any) => void;
  onTaskCompleted?: (data: any) => void;
}

export const useWebSocket = ({
  enabled = true,
  onTaskCreated,
  onTaskUpdated,
  onTaskDeleted,
  onTaskCompleted
}: UseWebSocketOptions = {}) => {
  const { user, isAuthenticated } = useAuth();
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const connect = useCallback(() => {
    if (!isAuthenticated || !user || !enabled) return;

    const wsUrl = `${process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'}/api/${user.id}/ws/tasks?token=${localStorage.getItem('authToken')}`;
    
    try {
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setConnected(true);
        setError(null);
        
        // Subscribe to all tasks
        ws.send(JSON.stringify({ type: 'subscribe_all' }));
      };

      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          
          switch (message.type) {
            case 'task_created':
              onTaskCreated?.(message.data);
              break;
            case 'task_updated':
              onTaskUpdated?.(message.data);
              break;
            case 'task_deleted':
              onTaskDeleted?.(message.data);
              break;
            case 'task_completed':
              onTaskCompleted?.(message.data);
              break;
            case 'pong':
              // Keep-alive response
              break;
          }
        } catch (err) {
          console.error('Failed to parse WebSocket message:', err);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setConnected(false);
        
        // Attempt to reconnect after 5 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          if (isAuthenticated && enabled) {
            console.log('Attempting to reconnect...');
            connect();
          }
        }, 5000);
      };

      ws.onerror = (err) => {
        console.error('WebSocket error:', err);
        setError('WebSocket connection error');
        ws.close();
      };

      wsRef.current = ws;
    } catch (err) {
      console.error('Failed to create WebSocket:', err);
      setError('Failed to connect to real-time updates');
    }
  }, [user, isAuthenticated, enabled, onTaskCreated, onTaskUpdated, onTaskDeleted, onTaskCompleted]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    
    setConnected(false);
  }, []);

  const subscribeToTasks = useCallback((taskIds: string[]) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'subscribe', task_ids: taskIds }));
    }
  }, []);

  const unsubscribeFromTasks = useCallback((taskIds: string[]) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'unsubscribe', task_ids: taskIds }));
    }
  }, []);

  const ping = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'ping' }));
    }
  }, []);

  // Keep-alive ping every 30 seconds
  useEffect(() => {
    if (!connected) return;

    const interval = setInterval(() => {
      ping();
    }, 30000);

    return () => clearInterval(interval);
  }, [connected, ping]);

  // Connect on mount and when auth state changes
  useEffect(() => {
    connect();
    
    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  return {
    connected,
    error,
    subscribeToTasks,
    unsubscribeFromTasks
  };
};
