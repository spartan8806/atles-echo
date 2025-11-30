import { useQuery } from '@tanstack/react-query';
import { Database, Zap, FileText, TrendingUp, Monitor, Keyboard, Clipboard, AppWindow, FileEdit, FilePlus, Trash2, Brain, Coffee } from 'lucide-react';
import StatCard from '../components/StatCard';
import { echoApi } from '../lib/api';
import { useEffect, useState } from 'react';
import { echoWs, EchoEvent } from '../lib/websocket';
import { EchoNotificationContainer } from '../components/EchoNotification';

interface EchoRequest {
  id: string;
  type: 'action' | 'suggestion' | 'question';
  title: string;
  description: string;
  reasoning: string;
  action?: string;
  action_params?: any;
  timestamp: string;
}

export default function Dashboard() {
  const [recentEvents, setRecentEvents] = useState<EchoEvent[]>([]);
  const [echoRequests, setEchoRequests] = useState<EchoRequest[]>([]);

  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: () => {
      console.log('🔍 Fetching health...');
      return echoApi.getHealth();
    },
    refetchInterval: 5000,
  });

  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: () => {
      console.log('🔍 Fetching stats...');
      return echoApi.getStats();
    },
    refetchInterval: 10000,
  });

  useEffect(() => {
    console.log('🔧 Setting up WebSocket event handlers...');
    const handlers: Map<string, (data: any) => void> = new Map();

    const createHandler = (eventType: string) => {
      const handler = (data: any) => {
        console.log(`🎯 Event handler called for ${eventType}:`, data);
        setRecentEvents((prev) => [
          { type: eventType, data, timestamp: new Date().toISOString() },
          ...prev.slice(0, 19), // Keep last 20 events
        ]);
      };
      handlers.set(eventType, handler);
      return handler;
    };

    const handleEchoRequest = (data: any) => {
      console.log('ECHO Request received:', data);
      setEchoRequests((prev) => [data, ...prev]);
    };

    const eventTypes = [
      'file.modified',
      'file.created',
      'file.deleted',
      'knowledge.stored',
      'idle.detected',
      'screen.captured',
      'keystroke.captured',
      'clipboard.captured',
      'app.changed'
    ];

    eventTypes.forEach(eventType => {
      const handler = createHandler(eventType);
      echoWs.on(eventType, handler);
    });

    echoWs.on('chat.request', handleEchoRequest);

    return () => {
      eventTypes.forEach(eventType => {
        const handler = handlers.get(eventType);
        if (handler) {
          echoWs.off(eventType, handler);
        }
      });
      echoWs.off('chat.request', handleEchoRequest);
    };
  }, []);

  const handleEchoRespond = async (requestId: string, accepted: boolean, feedback?: string) => {
    try {
      await echoApi.respondToEchoRequest(requestId, accepted, feedback);
      // Remove from list
      setEchoRequests((prev) => prev.filter((r) => r.id !== requestId));
    } catch (error) {
      console.error('Failed to respond to ECHO request:', error);
    }
  };

  const formatUptime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  const getEventIcon = (eventType: string) => {
    switch (eventType) {
      case 'file.created':
        return <FilePlus className="w-4 h-4 text-green-400" />;
      case 'file.modified':
        return <FileEdit className="w-4 h-4 text-blue-400" />;
      case 'file.deleted':
        return <Trash2 className="w-4 h-4 text-red-400" />;
      case 'screen.captured':
        return <Monitor className="w-4 h-4 text-purple-400" />;
      case 'keystroke.captured':
        return <Keyboard className="w-4 h-4 text-yellow-400" />;
      case 'clipboard.captured':
        return <Clipboard className="w-4 h-4 text-cyan-400" />;
      case 'app.changed':
        return <AppWindow className="w-4 h-4 text-indigo-400" />;
      case 'knowledge.stored':
        return <Brain className="w-4 h-4 text-pink-400" />;
      case 'idle.detected':
        return <Coffee className="w-4 h-4 text-gray-400" />;
      default:
        return <div className="w-2 h-2 bg-echo-primary rounded-full" />;
    }
  };

  const formatEventText = (event: EchoEvent) => {
    const eventType = event.type || 'event';
    const data = event.data || {};

    switch (eventType) {
      case 'file.created':
        return {
          title: 'File Created',
          description: data.path || data.source_path || 'Unknown file',
          icon: getEventIcon(eventType)
        };
      case 'file.modified':
        return {
          title: 'File Modified',
          description: data.path || data.source_path || 'Unknown file',
          icon: getEventIcon(eventType)
        };
      case 'file.deleted':
        return {
          title: 'File Deleted',
          description: data.path || data.source_path || 'Unknown file',
          icon: getEventIcon(eventType)
        };
      case 'screen.captured':
        return {
          title: 'Screen Captured',
          description: `${data.app || 'Unknown app'} - ${data.text_length || 0} chars extracted`,
          icon: getEventIcon(eventType)
        };
      case 'keystroke.captured':
        return {
          title: 'Keystrokes Captured',
          description: `${data.app || 'Unknown app'} - ${data.length || 0} chars`,
          icon: getEventIcon(eventType)
        };
      case 'clipboard.captured':
        return {
          title: 'Clipboard Captured',
          description: `${data.is_code ? 'Code' : 'Text'} - ${data.length || 0} chars`,
          icon: getEventIcon(eventType)
        };
      case 'app.changed':
        return {
          title: 'App Changed',
          description: `${data.app || 'Unknown'} - ${data.window || ''}`,
          icon: getEventIcon(eventType)
        };
      case 'knowledge.stored':
        return {
          title: 'Knowledge Stored',
          description: data.source_path || data.id || 'New knowledge item',
          icon: getEventIcon(eventType)
        };
      case 'idle.detected':
        return {
          title: 'Idle Detected',
          description: `${data.idle_minutes || 0} minutes idle`,
          icon: getEventIcon(eventType)
        };
      default:
        return {
          title: 'Event',
          description: data.path || data.id || data.app || 'Unknown event',
          icon: getEventIcon(eventType)
        };
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">Dashboard</h1>
        <p className="text-gray-400">
          Monitor your semantic digital twin in real-time
        </p>
      </div>

      {/* ECHO Notifications */}
      <EchoNotificationContainer 
        requests={echoRequests}
        onRespond={handleEchoRespond}
      />

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="Total Embeddings"
          value={stats?.statistics.total_embeddings.toLocaleString() || '0'}
          icon={Database}
          trend={{ value: '+12%', positive: true }}
        />
        <StatCard
          title="Knowledge Items"
          value={stats?.statistics.total_knowledge_items.toLocaleString() || '0'}
          icon={FileText}
          trend={{ value: '+8%', positive: true }}
        />
        <StatCard
          title="Embeddings/sec"
          value={stats?.performance.embeddings_per_second.toFixed(0) || '0'}
          icon={Zap}
        />
        <StatCard
          title="Search Latency"
          value={`${stats?.statistics.avg_search_time_ms.toFixed(0) || '0'}ms`}
          icon={TrendingUp}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* System Health */}
        <div className="glass rounded-xl p-6">
          <h2 className="text-xl font-bold mb-4">System Health</h2>
          <div className="space-y-3">
            {health && (
              <>
                <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-gray-300">Status</span>
                  <span className="text-green-400 font-medium capitalize">
                    {health.status}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-gray-300">Uptime</span>
                  <span className="text-gray-100">
                    {formatUptime(health.uptime)}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-gray-300">Embedding Engine</span>
                  <span
                    className={
                      health.components.embedding_engine === 'healthy'
                        ? 'text-green-400'
                        : 'text-red-400'
                    }
                  >
                    {health.components.embedding_engine}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-gray-300">Vector DB</span>
                  <span
                    className={
                      health.components.vector_db === 'healthy'
                        ? 'text-green-400'
                        : 'text-red-400'
                    }
                  >
                    {health.components.vector_db}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                  <span className="text-gray-300">File Watchers</span>
                  <span
                    className={
                      health.components.watchers === 'healthy'
                        ? 'text-green-400'
                        : 'text-yellow-400'
                    }
                  >
                    {health.components.watchers}
                  </span>
                </div>
              </>
            )}
          </div>
        </div>

        {/* Recent Events */}
        <div className="glass rounded-xl p-6">
          <h2 className="text-xl font-bold mb-4">Recent Events</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {recentEvents.length === 0 ? (
              <p className="text-gray-500 text-sm text-center py-8">
                No events yet. Start working and ECHO will track it!
              </p>
            ) : (
              recentEvents.map((event, idx) => {
                const formatted = formatEventText(event);
                return (
                  <div
                    key={idx}
                    className="p-3 bg-white/5 rounded-lg flex items-start gap-3 hover:bg-white/10 transition-colors"
                  >
                    <div className="mt-1">
                      {formatted.icon}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium text-gray-200">
                        {formatted.title}
                      </div>
                      <div className="text-xs text-gray-400 truncate">
                        {formatted.description}
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {new Date(event.timestamp).toLocaleTimeString()}
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>
      </div>

      {/* Storage Stats */}
      {stats && (
        <div className="glass rounded-xl p-6 mt-6">
          <h2 className="text-xl font-bold mb-4">Storage</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-white/5 rounded-lg">
              <div className="text-2xl font-bold mb-1">
                {stats.statistics.database_size_mb.toFixed(1)} MB
              </div>
              <div className="text-sm text-gray-400">Database Size</div>
            </div>
            <div className="p-4 bg-white/5 rounded-lg">
              <div className="text-2xl font-bold mb-1">
                {stats.statistics.index_size_mb.toFixed(1)} MB
              </div>
              <div className="text-sm text-gray-400">Index Size</div>
            </div>
            <div className="p-4 bg-white/5 rounded-lg">
              <div className="text-2xl font-bold mb-1">
                {(
                  stats.statistics.database_size_mb +
                  stats.statistics.index_size_mb
                ).toFixed(1)}{' '}
                MB
              </div>
              <div className="text-sm text-gray-400">Total Used</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

