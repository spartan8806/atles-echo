import { useState, useEffect } from 'react';
import api from '../lib/api';

interface KnowledgeItem {
  id: string;
  content: string;
  source_type: string;
  source_path: string;
  created_at: string;
  metadata?: any;
}

const SOURCE_TYPES = [
  { value: '', label: 'All Types' },
  { value: 'screen', label: '🖥️ Screen Captures' },
  { value: 'clipboard', label: '📋 Clipboard' },
  { value: 'keystroke', label: '⌨️ Keystrokes' },
  { value: 'file', label: '📄 Files' },
  { value: 'app_usage', label: '💻 App Usage' },
];

export default function Browse() {
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedType, setSelectedType] = useState('');
  const [selectedItem, setSelectedItem] = useState<KnowledgeItem | null>(null);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const limit = 20;

  useEffect(() => {
    loadItems();
  }, [selectedType, offset]);

  const loadItems = async () => {
    setLoading(true);
    try {
      const params: any = { limit, offset };
      if (selectedType) params.source_type = selectedType;
      
      const response = await api.get('/knowledge/items', { params });
      setItems(response.data.items);
      setTotal(response.data.total);
    } catch (error) {
      console.error('Failed to load knowledge items:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString();
  };

  const truncate = (str: string, len: number) => {
    return str.length > len ? str.substring(0, len) + '...' : str;
  };

  const getSourceIcon = (type: string) => {
    const source = SOURCE_TYPES.find(s => s.value === type);
    return source ? source.label.split(' ')[0] : '📦';
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Knowledge Browser</h1>
        <p className="text-gray-400">Explore {total.toLocaleString()} captured knowledge items</p>
      </div>

      {/* Filters */}
      <div className="bg-gray-800 rounded-lg p-4 mb-6">
        <div className="flex items-center gap-4">
          <label className="text-gray-300 font-medium">Filter by Type:</label>
          <select
            value={selectedType}
            onChange={(e) => {
              setSelectedType(e.target.value);
              setOffset(0);
            }}
            className="bg-gray-700 text-white rounded px-4 py-2 border border-gray-600 focus:border-indigo-500 focus:outline-none"
          >
            {SOURCE_TYPES.map(type => (
              <option key={type.value} value={type.value}>{type.label}</option>
            ))}
          </select>
          <span className="text-gray-400 ml-auto">
            Showing {offset + 1}-{Math.min(offset + items.length, total)} of {total}
          </span>
        </div>
      </div>

      {/* Items Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Items List */}
        <div className="space-y-3">
          {loading ? (
            <div className="text-center py-12 text-gray-400">Loading...</div>
          ) : items.length === 0 ? (
            <div className="text-center py-12 text-gray-400">No items found</div>
          ) : (
            items.map(item => (
              <div
                key={item.id}
                onClick={() => setSelectedItem(item)}
                className={`bg-gray-800 rounded-lg p-4 cursor-pointer transition-all hover:bg-gray-750 ${
                  selectedItem?.id === item.id ? 'ring-2 ring-indigo-500' : ''
                }`}
              >
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{getSourceIcon(item.source_type)}</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-medium text-indigo-400 uppercase">
                        {item.source_type}
                      </span>
                      <span className="text-xs text-gray-500">
                        {formatDate(item.created_at)}
                      </span>
                    </div>
                    <p className="text-gray-300 text-sm break-words">
                      {truncate(item.content, 150)}
                    </p>
                    {item.source_path !== item.source_type && (
                      <p className="text-xs text-gray-500 mt-1 truncate">
                        📍 {item.source_path}
                      </p>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}

          {/* Pagination */}
          {!loading && total > limit && (
            <div className="flex justify-center gap-2 pt-4">
              <button
                onClick={() => setOffset(Math.max(0, offset - limit))}
                disabled={offset === 0}
                className="px-4 py-2 bg-gray-700 text-white rounded disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-600"
              >
                Previous
              </button>
              <span className="px-4 py-2 text-gray-400">
                Page {Math.floor(offset / limit) + 1} of {Math.ceil(total / limit)}
              </span>
              <button
                onClick={() => setOffset(offset + limit)}
                disabled={offset + limit >= total}
                className="px-4 py-2 bg-gray-700 text-white rounded disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-600"
              >
                Next
              </button>
            </div>
          )}
        </div>

        {/* Detail View */}
        <div className="lg:sticky lg:top-4 h-fit">
          {selectedItem ? (
            <div className="bg-gray-800 rounded-lg p-6">
              <div className="flex items-center gap-3 mb-4">
                <span className="text-3xl">{getSourceIcon(selectedItem.source_type)}</span>
                <div>
                  <h2 className="text-xl font-bold text-white">
                    {selectedItem.source_type}
                  </h2>
                  <p className="text-sm text-gray-400">{formatDate(selectedItem.created_at)}</p>
                </div>
              </div>
              
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-400">ID</label>
                  <p className="text-white font-mono text-xs bg-gray-900 p-2 rounded mt-1">
                    {selectedItem.id}
                  </p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-400">Source Path</label>
                  <p className="text-white text-sm bg-gray-900 p-2 rounded mt-1 break-all">
                    {selectedItem.source_path}
                  </p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-400">Content</label>
                  <p className="text-white text-sm bg-gray-900 p-3 rounded mt-1 max-h-64 overflow-y-auto whitespace-pre-wrap">
                    {selectedItem.content}
                  </p>
                </div>

                {selectedItem.metadata && (
                  <div>
                    <label className="text-sm font-medium text-gray-400">Metadata</label>
                    <pre className="text-white text-xs bg-gray-900 p-3 rounded mt-1 overflow-x-auto">
                      {JSON.stringify(JSON.parse(selectedItem.metadata), null, 2)}
                    </pre>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-gray-800 rounded-lg p-12 text-center text-gray-400">
              <p className="text-lg mb-2">Select an item to view details</p>
              <p className="text-sm">Click on any knowledge item in the list</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

