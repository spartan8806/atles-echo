import { Routes, Route } from 'react-router-dom';
import { useEffect } from 'react';
import Dashboard from './pages/Dashboard';
import Search from './pages/Search';
import Browse from './pages/Browse';
import Settings from './pages/Settings';
import Layout from './components/Layout';
import { echoWs } from './lib/websocket';

function App() {
  useEffect(() => {
    // Connect to WebSocket
    echoWs.connect();

    return () => {
      echoWs.disconnect();
    };
  }, []);

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/search" element={<Search />} />
        <Route path="/browse" element={<Browse />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  );
}

export default App;

