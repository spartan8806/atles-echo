import { useState } from 'react';
import { Search as SearchIcon, Sparkles } from 'lucide-react';
import { echoApi, SearchResult } from '../lib/api';

export default function Search() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const searchResults = await echoApi.search(query, 20, 0.3);
      setResults(searchResults);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const highlightText = (text: string, query: string) => {
    const parts = text.split(new RegExp(`(${query})`, 'gi'));
    return parts.map((part, i) => 
      part.toLowerCase() === query.toLowerCase() ? (
        <mark key={i} className="bg-echo-primary/30 text-white px-1 rounded">
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">Semantic Search</h1>
        <p className="text-gray-400">
          Search your entire knowledge base by meaning
        </p>
      </div>

      {/* Search Form */}
      <form onSubmit={handleSearch} className="mb-8">
        <div className="glass rounded-xl p-6">
          <div className="relative">
            <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="What are you looking for?"
              className="w-full pl-12 pr-4 py-4 bg-white/5 rounded-lg border border-white/10 focus:border-echo-primary focus:outline-none text-white placeholder-gray-500 text-lg"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="mt-4 w-full bg-gradient-to-r from-echo-primary to-echo-secondary text-white py-3 rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Searching...
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                Search
              </>
            )}
          </button>
        </div>
      </form>

      {/* Results */}
      {results.length > 0 && (
        <div>
          <div className="mb-4 text-gray-400">
            Found {results.length} results
          </div>
          <div className="space-y-4">
            {results.map((result) => (
              <div
                key={result.id}
                className="glass rounded-xl p-6 hover:bg-white/10 transition-colors"
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-1 bg-echo-primary/20 text-echo-primary text-xs rounded">
                      {result.source_type}
                    </span>
                    <span className="text-sm text-gray-500">
                      {result.source_path}
                    </span>
                  </div>
                  <div className="text-sm text-gray-400">
                    {(result.similarity * 100).toFixed(1)}% match
                  </div>
                </div>
                <p className="text-gray-200 leading-relaxed">
                  {query ? highlightText(result.content, query) : result.content}
                </p>
                <div className="mt-3 text-xs text-gray-500">
                  {new Date(result.created_at).toLocaleString()}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {!loading && results.length === 0 && query && (
        <div className="glass rounded-xl p-12 text-center">
          <SearchIcon className="w-16 h-16 text-gray-600 mx-auto mb-4" />
          <p className="text-gray-400">No results found for "{query}"</p>
          <p className="text-sm text-gray-500 mt-2">
            Try a different query or lower the similarity threshold
          </p>
        </div>
      )}
    </div>
  );
}

