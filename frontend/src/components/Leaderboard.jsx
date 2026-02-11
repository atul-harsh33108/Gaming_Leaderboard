import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

const Leaderboard = ({ data }) => {
  return (
    <div className="w-full max-w-2xl bg-gray-800/50 backdrop-blur-md rounded-xl border border-gray-700 shadow-2xl overflow-hidden">
      <div className="p-6 border-b border-gray-700">
        <h2 className="text-2xl font-bold bg-gradient-to-r from-purple-400 to-pink-600 bg-clip-text text-transparent">
          Global Leaderboard
        </h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-gray-300">
          <thead className="bg-gray-900/50 text-xs uppercase font-medium text-gray-400">
            <tr>
              <th className="px-6 py-4">Rank</th>
              <th className="px-6 py-4">Player</th>
              <th className="px-6 py-4 text-right">Score</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700/50">
            {data.map((player, index) => (
              <motion.tr
                key={player.user_id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                className="hover:bg-gray-700/30 transition-colors duration-200"
              >
                <td className="px-6 py-4 flex items-center gap-3">
                  {player.rank === 1 && <span className="text-2xl">🥇</span>}
                  {player.rank === 2 && <span className="text-2xl">🥈</span>}
                  {player.rank === 3 && <span className="text-2xl">🥉</span>}
                  {player.rank > 3 && <span className="font-mono text-gray-500">#{player.rank}</span>}
                </td>
                <td className="px-6 py-4 font-medium text-white">
                  {player.username || `User ${player.user_id}`}
                </td>
                <td className="px-6 py-4 text-right font-mono text-purple-400">
                  {player.total_score.toLocaleString()}
                </td>
              </motion.tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan="3" className="px-6 py-8 text-center text-gray-500">
                  No data available yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Leaderboard;
