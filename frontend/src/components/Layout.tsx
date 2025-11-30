import { Link, useLocation } from 'react-router-dom';
import { Brain, Search, Settings, Activity, Database } from 'lucide-react';

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-64 glass border-r border-white/10 p-6">
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <Brain className="w-8 h-8 text-echo-primary" />
            <h1 className="text-2xl font-bold gradient-text">ECHO</h1>
          </div>
          <p className="text-sm text-gray-400">Your Semantic Digital Twin</p>
        </div>

        <nav className="space-y-2">
          <Link
            to="/"
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/')
                ? 'bg-echo-primary text-white'
                : 'text-gray-300 hover:bg-white/5'
            }`}
          >
            <Activity className="w-5 h-5" />
            <span>Dashboard</span>
          </Link>

          <Link
            to="/search"
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/search')
                ? 'bg-echo-primary text-white'
                : 'text-gray-300 hover:bg-white/5'
            }`}
          >
            <Search className="w-5 h-5" />
            <span>Search</span>
          </Link>

          <Link
            to="/browse"
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/browse')
                ? 'bg-echo-primary text-white'
                : 'text-gray-300 hover:bg-white/5'
            }`}
          >
            <Database className="w-5 h-5" />
            <span>Browse</span>
          </Link>

          <Link
            to="/settings"
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/settings')
                ? 'bg-echo-primary text-white'
                : 'text-gray-300 hover:bg-white/5'
            }`}
          >
            <Settings className="w-5 h-5" />
            <span>Settings</span>
          </Link>
        </nav>

        <div className="mt-8 p-4 glass rounded-lg">
          <div className="text-xs text-gray-400 mb-1">Status</div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-sm text-green-400">Active</span>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 p-8">{children}</main>
    </div>
  );
}

