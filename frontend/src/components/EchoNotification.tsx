import { useState, useEffect } from 'react';
import { X, CheckCircle, XCircle, AlertCircle, Lightbulb, HelpCircle } from 'lucide-react';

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

interface EchoNotificationProps {
  request: EchoRequest;
  onRespond: (requestId: string, accepted: boolean, feedback?: string) => void;
  onDismiss: (requestId: string) => void;
}

export function EchoNotification({ request, onRespond, onDismiss }: EchoNotificationProps) {
  const [showDetails, setShowDetails] = useState(false);
  const [feedback, setFeedback] = useState('');

  const getIcon = () => {
    switch (request.type) {
      case 'action':
        return <CheckCircle className="w-6 h-6 text-blue-500" />;
      case 'suggestion':
        return <Lightbulb className="w-6 h-6 text-yellow-500" />;
      case 'question':
        return <HelpCircle className="w-6 h-6 text-purple-500" />;
      default:
        return <AlertCircle className="w-6 h-6 text-gray-500" />;
    }
  };

  const getBgColor = () => {
    switch (request.type) {
      case 'action':
        return 'bg-blue-900/30 border-blue-500';
      case 'suggestion':
        return 'bg-yellow-900/30 border-yellow-500';
      case 'question':
        return 'bg-purple-900/30 border-purple-500';
      default:
        return 'bg-gray-800/30 border-gray-600';
    }
  };

  return (
    <div className={`relative border-2 rounded-lg p-4 mb-3 shadow-md ${getBgColor()} animate-slide-in`}>
      {/* Dismiss button */}
      <button
        onClick={() => onDismiss(request.id)}
        className="absolute top-2 right-2 text-gray-400 hover:text-white"
      >
        <X className="w-4 h-4" />
      </button>

      {/* Header */}
      <div className="flex items-start gap-3 mb-2">
        {getIcon()}
        <div className="flex-1">
          <h3 className="font-semibold text-white">{request.title}</h3>
          <p className="text-sm text-gray-300 mt-1">{request.description}</p>
        </div>
      </div>

      {/* Show details toggle */}
      <button
        onClick={() => setShowDetails(!showDetails)}
        className="text-xs text-gray-400 hover:text-gray-200 underline mb-2"
      >
        {showDetails ? 'Hide' : 'Show'} reasoning
      </button>

      {/* Details */}
      {showDetails && (
        <div className="bg-gray-800 bg-opacity-50 rounded p-2 mb-3 text-sm text-gray-300">
          <strong>Why:</strong> {request.reasoning}
        </div>
      )}

      {/* Action buttons */}
      <div className="flex gap-2 mt-3">
        <button
          onClick={() => onRespond(request.id, true, feedback)}
          className="flex-1 bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
        >
          ✓ Yes, do it
        </button>
        <button
          onClick={() => onRespond(request.id, false, feedback)}
          className="flex-1 bg-gray-300 hover:bg-gray-400 text-gray-800 px-4 py-2 rounded-md text-sm font-medium transition-colors"
        >
          ✗ No, thanks
        </button>
      </div>

      {/* Optional feedback */}
      {showDetails && (
        <div className="mt-2">
          <input
            type="text"
            placeholder="Optional feedback..."
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            className="w-full px-2 py-1 text-sm border border-gray-600 rounded bg-gray-800 text-white placeholder-gray-500"
          />
        </div>
      )}

      {/* Timestamp */}
      <div className="text-xs text-gray-500 mt-2">
        {new Date(request.timestamp).toLocaleTimeString()}
      </div>
    </div>
  );
}

interface EchoNotificationContainerProps {
  requests: EchoRequest[];
  onRespond: (requestId: string, accepted: boolean, feedback?: string) => void;
}

export function EchoNotificationContainer({ requests, onRespond }: EchoNotificationContainerProps) {
  const [dismissedIds, setDismissedIds] = useState<Set<string>>(new Set());

  const handleDismiss = (requestId: string) => {
    setDismissedIds(prev => new Set([...prev, requestId]));
  };

  const visibleRequests = requests.filter(r => !dismissedIds.has(r.id));

  if (visibleRequests.length === 0) {
    return null;
  }

  return (
    <div className="fixed bottom-4 right-4 w-96 max-h-[80vh] overflow-y-auto z-50">
      <div className="bg-gray-900 rounded-lg shadow-2xl p-4 border-2 border-indigo-500">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b border-gray-700">
          <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
          <h2 className="font-bold text-white">ECHO Suggestions</h2>
          <span className="text-xs bg-indigo-500 text-white px-2 py-1 rounded-full">
            {visibleRequests.length}
          </span>
        </div>

        <div className="space-y-2">
          {visibleRequests.map(request => (
            <EchoNotification
              key={request.id}
              request={request}
              onRespond={onRespond}
              onDismiss={handleDismiss}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

