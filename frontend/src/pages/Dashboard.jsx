import React, { useState, useEffect } from 'react';
import { insightsService, platformService } from '../services/api';
import { Database, TrendingUp, Activity, Calendar } from 'lucide-react';

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [connections, setConnections] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [summaryData, connectionsData] = await Promise.all([
        insightsService.getSummary(),
        platformService.getConnections(),
      ]);
      setSummary(summaryData);
      setConnections(connectionsData);
    } catch (error) {
      console.error('Error loading dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading dashboard...</div>
      </div>
    );
  }

  const stats = [
    {
      name: 'Connected Platforms',
      value: summary?.connected_platforms || 0,
      icon: Database,
      color: 'bg-blue-500',
    },
    {
      name: 'Raw Data Records',
      value: summary?.raw_data_records || 0,
      icon: Activity,
      color: 'bg-green-500',
    },
    {
      name: 'Normalized Records',
      value: summary?.normalized_records || 0,
      icon: TrendingUp,
      color: 'bg-purple-500',
    },
    {
      name: 'Data Categories',
      value: summary?.data_categories?.length || 0,
      icon: Calendar,
      color: 'bg-orange-500',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Overview of your data liberation progress</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.name} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">{stat.name}</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{stat.value}</p>
                </div>
                <div className={`p-3 rounded-lg ${stat.color}`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Connected Platforms */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Connected Platforms</h2>
        {connections.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p>No platforms connected yet.</p>
            <p className="text-sm mt-2">Visit the Platforms page to connect your accounts.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {connections.map((conn) => (
              <div key={conn.id} className="p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900 capitalize">{conn.platform_name}</h3>
                    {conn.platform_username && (
                      <p className="text-sm text-gray-500">@{conn.platform_username}</p>
                    )}
                  </div>
                  <div className={`w-3 h-3 rounded-full ${conn.is_active ? 'bg-green-500' : 'bg-gray-300'}`} />
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  Connected {new Date(conn.connected_at).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <a href="/platforms" className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 transition-colors text-center">
            <Database className="w-8 h-8 mx-auto text-gray-400 mb-2" />
            <p className="font-medium text-gray-900">Connect Platform</p>
            <p className="text-sm text-gray-500 mt-1">Add a new data source</p>
          </a>
          <a href="/export" className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 transition-colors text-center">
            <TrendingUp className="w-8 h-8 mx-auto text-gray-400 mb-2" />
            <p className="font-medium text-gray-900">Export Data</p>
            <p className="text-sm text-gray-500 mt-1">Download your data</p>
          </a>
          <a href="/insights" className="p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 transition-colors text-center">
            <Activity className="w-8 h-8 mx-auto text-gray-400 mb-2" />
            <p className="font-medium text-gray-900">View Insights</p>
            <p className="text-sm text-gray-500 mt-1">Analyze your patterns</p>
          </a>
        </div>
      </div>
    </div>
  );
}
