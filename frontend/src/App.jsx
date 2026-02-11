import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Leaderboard from './components/Leaderboard';
import { motion } from 'framer-motion';

const API_BASE_URL = 'http://localhost:8000/api/leaderboard';

function App() {
  const [leaderboard, setLeaderboard] = useState([]);
  const [loading, setLoading] = useState(true);
  const [rankSearch, setRankSearch] = useState('');
  const [userRank, setUserRank] = useState(null);
  const [error, setError] = useState(null);

  const fetchLeaderboard = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/top`);
      setLeaderboard(response.data);
      setError(null);
    } catch (err) {
      console.error("Failed to fetch leaderboard", err);
      // setError("Could not connect to server");
    } finally {
      setLoading(false);
    }
  };

  const fetchUserRank = async (e) => {
    e.preventDefault();
    if (!rankSearch) return;
    try {
      // Assume user inputs ID for now as per prompt "rank/{user_id}"
      // In real app, would search by username.
      const response = await axios.get(`${API_BASE_URL}/rank/${rankSearch}`);
      setUserRank(response.data);
    } catch (err) {
      setUserRank(null);
      alert("User not found or error fetching rank");
    }
  };

  useEffect(() => {
    fetchLeaderboard();
    const interval = setInterval(fetchLeaderboard, 2000); // Live updates
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-[#0f111a] text-white font-sans selection:bg-purple-500/30">
      <div className="max-w-4xl mx-auto px-4 py-12">
        <header className="mb-12 text-center">
          <motion.h1
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-5xl font-black tracking-tight mb-4 bg-gradient-to-br from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent"
          >
            Nexus Leaderboard
          </motion.h1>
          <p className="text-gray-400">Real-time Global Rankings</p>
        </header>

        <div className="grid gap-8 md:grid-cols-[1fr_300px]">
          <main>
            {loading && leaderboard.length === 0 ? (
              <div className="text-center py-10 animate-pulse text-gray-500">Loading rankings...</div>
            ) : (
              <Leaderboard data={leaderboard} />
            )}
          </main>

          <aside className="space-y-6">
            <div className="bg-gray-800/30 p-6 rounded-xl border border-gray-700/50">
              <h3 className="font-bold text-lg mb-4 text-gray-200">Find Your Rank</h3>
              <form onSubmit={fetchUserRank} className="space-y-3">
                <input
                  type="number"
                  placeholder="Enter User ID"
                  value={rankSearch}
                  onChange={(e) => setRankSearch(e.target.value)}
                  className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 focus:ring-2 focus:ring-purple-500 focus:outline-none transition-all placeholder:text-gray-600"
                />
                <button
                  type="submit"
                  className="w-full bg-purple-600 hover:bg-purple-500 text-white font-semibold py-2 rounded-lg transition-colors shadow-lg shadow-purple-900/20"
                >
                  Lookup
                </button>
              </form>
              {userRank && (
                <motion.div
                  initial={{ scale: 0.9, opacity: 0 }}
                  animate={{ scale: 1, opacity: 1 }}
                  className="mt-6 text-center p-4 bg-purple-500/10 rounded-lg border border-purple-500/20"
                >
                  <div className="text-sm text-gray-400 uppercase tracking-wider mb-1">Current Rank</div>
                  <div className="text-4xl font-bold text-white">#{userRank.rank}</div>
                  <div className="text-xs text-gray-500 mt-2">ID: {userRank.user_id}</div>
                </motion.div>
              )}
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
}

export default App;
