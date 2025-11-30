import { Settings as SettingsIcon, Folder, Globe, Shield } from 'lucide-react';

export default function Settings() {
  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">Settings</h1>
        <p className="text-gray-400">Configure your ECHO instance</p>
      </div>

      <div className="space-y-6">
        {/* File Watching */}
        <div className="glass rounded-xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <Folder className="w-6 h-6 text-echo-primary" />
            <h2 className="text-xl font-bold">File Watching</h2>
          </div>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Watch Paths
              </label>
              <input
                type="text"
                defaultValue="d:\.atles"
                className="w-full px-4 py-3 bg-white/5 rounded-lg border border-white/10 focus:border-echo-primary focus:outline-none text-white"
              />
              <p className="text-xs text-gray-500 mt-1">
                Comma-separated paths to watch for changes
              </p>
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-2">
                File Extensions
              </label>
              <input
                type="text"
                defaultValue=".py, .md, .txt, .json, .ts, .tsx"
                className="w-full px-4 py-3 bg-white/5 rounded-lg border border-white/10 focus:border-echo-primary focus:outline-none text-white"
              />
            </div>
          </div>
        </div>

        {/* Web Scraping */}
        <div className="glass rounded-xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <Globe className="w-6 h-6 text-echo-primary" />
            <h2 className="text-xl font-bold">Web Scraping</h2>
          </div>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Whitelist Domains
              </label>
              <textarea
                defaultValue="arxiv.org&#10;pubmed.ncbi.nlm.nih.gov"
                rows={4}
                className="w-full px-4 py-3 bg-white/5 rounded-lg border border-white/10 focus:border-echo-primary focus:outline-none text-white"
              />
              <p className="text-xs text-gray-500 mt-1">
                One domain per line. Only these domains will be scraped.
              </p>
            </div>
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <span className="text-gray-300">Rate Limit</span>
              <span className="text-gray-100">0.5 req/sec</span>
            </div>
          </div>
        </div>

        {/* Privacy */}
        <div className="glass rounded-xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <Shield className="w-6 h-6 text-echo-primary" />
            <h2 className="text-xl font-bold">Privacy & Security</h2>
          </div>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <div>
                <div className="text-gray-300 font-medium">
                  Encrypt at Rest
                </div>
                <div className="text-xs text-gray-500">
                  Encrypt all stored data with AES-256
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" className="sr-only peer" />
                <div className="w-11 h-6 bg-gray-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full rtl:peer-checked:after:-translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-echo-primary"></div>
              </label>
            </div>
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <div>
                <div className="text-gray-300 font-medium">Local Only</div>
                <div className="text-xs text-gray-500">
                  Never send data to external services
                </div>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" defaultChecked className="sr-only peer" />
                <div className="w-11 h-6 bg-gray-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full rtl:peer-checked:after:-translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-echo-primary"></div>
              </label>
            </div>
            <button className="w-full mt-4 bg-red-500/20 text-red-400 py-3 rounded-lg hover:bg-red-500/30 transition-colors">
              Delete All Data
            </button>
          </div>
        </div>

        {/* Model Settings */}
        <div className="glass rounded-xl p-6">
          <div className="flex items-center gap-3 mb-4">
            <SettingsIcon className="w-6 h-6 text-echo-primary" />
            <h2 className="text-xl font-bold">Model Settings</h2>
          </div>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <span className="text-gray-300">Embedding Model</span>
              <span className="text-gray-100 text-sm">
                spartan8806/atles-champion-embedding
              </span>
            </div>
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <span className="text-gray-300">Device</span>
              <span className="text-gray-100">CPU</span>
            </div>
            <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg">
              <span className="text-gray-300">Batch Size</span>
              <span className="text-gray-100">32</span>
            </div>
          </div>
        </div>

        <button className="w-full bg-gradient-to-r from-echo-primary to-echo-secondary text-white py-4 rounded-lg font-medium hover:opacity-90 transition-opacity">
          Save Settings
        </button>
      </div>
    </div>
  );
}

