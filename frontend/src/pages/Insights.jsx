import React, { useState, useEffect } from 'react';
import { insightsService } from '../services/api';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, Activity, Brain, AlertCircle, Lightbulb } from 'lucide-react';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

export default function Insights() {
  const [summary, setSummary] = useState(null);
  const [aiInsights, setAiInsights] = useState(null);
  const [chartData, setChartData] = useState({});
  const [loading, setLoading] = useState(true);
  const [generatingAI, setGeneratingAI] = useState(false);

  useEffect(() => {
    loadInsights();
  }, []);

  const loadInsights = async () => {
    try {
      const summaryData = await insightsService.getSummary();
      setSummary(summaryData);

      // Load chart data
      const [activityData, platformData] = await Promise.all([
        insightsService.getChartData('activity_timeline'),
        insightsService.getChartData('platform_distribution'),
      ]);

      setChartData({
        activity: activityData,
        platforms: platformData,
      });
    } catch (error) {
      console.error('Error loading insights:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateAIInsights = async () => {
    setGeneratingAI(true);
    try {
      const insights = await insightsService.getAIAnalysis();
      setAiInsights(insights);
    } catch (error) {
      console.error('Error generating AI insights:', error);
      alert('Failed to generate AI insights. Make sure you have configured your OpenAI API key.');
    } finally {
      setGeneratingAI(false);
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64">
      <div className="text-gray-500">Loading insights...</div>
    </div>;
  }

  // Prepare pie chart data
  const pieData = summary?.platforms
    ? Object.entries(summary.platforms).map(([name, value]) => ({
        name: name.charAt(0).toUpperCase() + name.slice(1),
        value,
      }))
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Data Insights</h1>
        <p className="text-gray-600 mt-2">Visualize and analyze your digital footprint</p>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-blue-100 rounded-lg">
              <Activity className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Total Records</p>
              <p className="text-2xl font-bold text-gray-900">{summary?.normalized_records || 0}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-green-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Connected Platforms</p>
              <p className="text-2xl font-bold text-gray-900">{summary?.connected_platforms || 0}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-purple-100 rounded-lg">
              <Brain className="w-6 h-6 text-purple-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Categories</p>
              <p className="text-2xl font-bold text-gray-900">{Object.keys(summary?.categories || {}).length}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Platform Distribution */}
        {pieData.length > 0 && (
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Platform Distribution</h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Category Breakdown */}
        {summary?.categories && Object.keys(summary.categories).length > 0 && (
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Data by Category</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={Object.entries(summary.categories).map(([name, value]) => ({
                name: name.replace('_', ' ').charAt(0).toUpperCase() + name.slice(1).replace('_', ' '),
                count: value
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Activity Timeline */}
      {chartData.activity?.labels?.length > 0 && (
        <div className="card">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Activity Timeline</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData.activity.labels.map((label, i) => ({
              date: label,
              activity: chartData.activity.datasets[0]?.data[i] || 0
            }))}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="activity" stroke="#3b82f6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* AI Insights Section */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <Brain className="w-6 h-6 text-purple-600" />
            <h2 className="text-xl font-bold text-gray-900">AI-Powered Insights</h2>
          </div>
          <button
            onClick={generateAIInsights}
            disabled={generatingAI}
            className="btn-primary disabled:opacity-50"
          >
            {generatingAI ? 'Analyzing...' : 'Generate AI Insights'}
          </button>
        </div>

        {aiInsights ? (
          <div className="space-y-4">
            {aiInsights.error ? (
              <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                <div className="flex items-start gap-3">
                  <AlertCircle className="w-5 h-5 text-red-600 mt-0.5" />
                  <div>
                    <h3 className="font-semibold text-red-900">Error</h3>
                    <p className="text-sm text-red-700 mt-1">{aiInsights.error}</p>
                  </div>
                </div>
              </div>
            ) : (
              <>
                {aiInsights.insights && (
                  <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                    <div className="flex items-start gap-3">
                      <Lightbulb className="w-5 h-5 text-blue-600 mt-0.5" />
                      <div>
                        <h3 className="font-semibold text-blue-900">Key Insights</h3>
                        <div className="text-sm text-blue-800 mt-2 space-y-1">
                          {Array.isArray(aiInsights.insights) ? (
                            aiInsights.insights.map((insight, i) => <p key={i}>• {insight}</p>)
                          ) : (
                            <p>{aiInsights.insights}</p>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {aiInsights.privacy_tips && (
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-start gap-3">
                      <AlertCircle className="w-5 h-5 text-green-600 mt-0.5" />
                      <div>
                        <h3 className="font-semibold text-green-900">Privacy Recommendations</h3>
                        <div className="text-sm text-green-800 mt-2 space-y-1">
                          {Array.isArray(aiInsights.privacy_tips) ? (
                            aiInsights.privacy_tips.map((tip, i) => <p key={i}>• {tip}</p>)
                          ) : (
                            <p>{aiInsights.privacy_tips}</p>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {aiInsights.raw_analysis && (
                  <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <pre className="text-sm text-gray-700 whitespace-pre-wrap">{aiInsights.raw_analysis}</pre>
                  </div>
                )}
              </>
            )}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <Brain className="w-12 h-12 mx-auto mb-3 text-gray-400" />
            <p>Click "Generate AI Insights" to analyze your data patterns</p>
            <p className="text-sm mt-2">Requires OpenAI API key to be configured</p>
          </div>
        )}
      </div>

      {/* Date Range */}
      {summary?.date_range && (
        <div className="card bg-gray-50">
          <h3 className="font-semibold text-gray-900 mb-2">📅 Data Range</h3>
          <p className="text-sm text-gray-700">
            Your data spans from{' '}
            <strong>{new Date(summary.date_range.earliest).toLocaleDateString()}</strong>
            {' '}to{' '}
            <strong>{new Date(summary.date_range.latest).toLocaleDateString()}</strong>
          </p>
        </div>
      )}
    </div>
  );
}
