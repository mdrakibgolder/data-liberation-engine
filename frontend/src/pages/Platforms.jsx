import React, { useState, useEffect } from 'react';
import { platformService } from '../services/api';
import { ExternalLink, Trash2, Download, CheckCircle, XCircle } from 'lucide-react';

export default function Platforms() {
  const [availablePlatforms, setAvailablePlatforms] = useState([]);
  const [connections, setConnections] = useState([]);
  const [loading, setLoading] = useState(true);
  const [fetchingData, setFetchingData] = useState({});

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [platforms, conns] = await Promise.all([
        platformService.getAvailablePlatforms(),
        platformService.getConnections(),
      ]);
      setAvailablePlatforms(platforms);
      setConnections(conns);
    } catch (error) {
      console.error('Error loading platforms:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleConnect = async (platformId) => {
    try {
      const { authorization_url } = await platformService.getAuthUrl(platformId);
      window.location.href = authorization_url;
    } catch (error) {
      console.error('Error connecting platform:', error);
      alert('Failed to connect platform. Please try again.');
    }
  };

  const handleDisconnect = async (connectionId) => {
    if (!confirm('Are you sure you want to disconnect this platform?')) return;

    try {
      await platformService.deleteConnection(connectionId);
      setConnections(connections.filter(c => c.id !== connectionId));
    } catch (error) {
      console.error('Error disconnecting:', error);
      alert('Failed to disconnect platform.');
    }
  };

  const handleFetchData = async (platform) => {
    setFetchingData({ ...fetchingData, [platform]: true });
    try {
      await platformService.fetchData(platform);
      alert('Data fetched successfully!');
    } catch (error) {
      console.error('Error fetching data:', error);
      alert('Failed to fetch data. Please try again.');
    } finally {
      setFetchingData({ ...fetchingData, [platform]: false });
    }
  };

  const isConnected = (platformId) => {
    return connections.some(c => c.platform_name === platformId);
  };

  const getConnection = (platformId) => {
    return connections.find(c => c.platform_name === platformId);
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64">
      <div className="text-gray-500">Loading platforms...</div>
    </div>;
  }

  const groupedPlatforms = availablePlatforms.reduce((acc, platform) => {
    if (!acc[platform.category]) acc[platform.category] = [];
    acc[platform.category].push(platform);
    return acc;
  }, {});

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Platform Connections</h1>
        <p className="text-gray-600 mt-2">Connect your accounts to start liberating your data</p>
      </div>

      {Object.entries(groupedPlatforms).map(([category, platforms]) => (
        <div key={category} className="card">
          <h2 className="text-xl font-bold text-gray-900 mb-4 capitalize">{category}</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {platforms.map((platform) => {
              const connected = isConnected(platform.id);
              const connection = getConnection(platform.id);
              const isFetching = fetchingData[platform.id];

              return (
                <div
                  key={platform.id}
                  className={`p-6 border rounded-lg transition-all ${
                    connected
                      ? 'border-green-300 bg-green-50'
                      : 'border-gray-300 hover:border-primary-300'
                  }`}
                >
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="font-semibold text-gray-900">{platform.name}</h3>
                      {connected && connection?.platform_username && (
                        <p className="text-sm text-gray-600">@{connection.platform_username}</p>
                      )}
                    </div>
                    {connected ? (
                      <CheckCircle className="w-5 h-5 text-green-600" />
                    ) : (
                      <XCircle className="w-5 h-5 text-gray-400" />
                    )}
                  </div>

                  <div className="space-y-2">
                    {connected ? (
                      <>
                        <button
                          onClick={() => handleFetchData(platform.id)}
                          disabled={isFetching}
                          className="w-full btn-primary text-sm disabled:opacity-50"
                        >
                          <Download className="w-4 h-4 inline mr-2" />
                          {isFetching ? 'Fetching...' : 'Fetch Data'}
                        </button>
                        <button
                          onClick={() => handleDisconnect(connection.id)}
                          className="w-full btn-secondary text-sm"
                        >
                          <Trash2 className="w-4 h-4 inline mr-2" />
                          Disconnect
                        </button>
                        {connection?.last_synced_at && (
                          <p className="text-xs text-gray-500 text-center">
                            Last synced: {new Date(connection.last_synced_at).toLocaleString()}
                          </p>
                        )}
                      </>
                    ) : (
                      <button
                        onClick={() => handleConnect(platform.id)}
                        className="w-full btn-primary text-sm"
                      >
                        <ExternalLink className="w-4 h-4 inline mr-2" />
                        Connect
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
