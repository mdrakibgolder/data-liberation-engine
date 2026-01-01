import React, { useState, useEffect } from 'react';
import { dataService } from '../services/api';
import { Download, FileJson, FileSpreadsheet, File, CheckCircle } from 'lucide-react';

export default function DataExport() {
  const [exportFormat, setExportFormat] = useState('json');
  const [normalizing, setNormalizing] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportResult, setExportResult] = useState(null);

  const formats = [
    { id: 'json', name: 'JSON', icon: FileJson, description: 'Machine-readable format, ideal for developers' },
    { id: 'csv', name: 'CSV', icon: FileSpreadsheet, description: 'Spreadsheet format, works with Excel' },
    { id: 'xlsx', name: 'Excel', icon: File, description: 'Excel workbook with multiple sheets' },
  ];

  const handleNormalize = async () => {
    setNormalizing(true);
    try {
      const result = await dataService.normalizeData();
      alert(`Successfully normalized ${result.records_normalized} records!`);
    } catch (error) {
      console.error('Error normalizing data:', error);
      alert('Failed to normalize data. Please try again.');
    } finally {
      setNormalizing(false);
    }
  };

  const handleExport = async () => {
    setExporting(true);
    setExportResult(null);
    try {
      const result = await dataService.exportData(exportFormat);
      setExportResult(result);
    } catch (error) {
      console.error('Error exporting data:', error);
      alert('Failed to export data. Please try again.');
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Export Your Data</h1>
        <p className="text-gray-600 mt-2">Download and backup your consolidated data</p>
      </div>

      {/* Normalize Data Section */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Step 1: Normalize Data</h2>
        <p className="text-gray-600 mb-4">
          Before exporting, normalize your data to consolidate information from different platforms into a unified format.
        </p>
        <button
          onClick={handleNormalize}
          disabled={normalizing}
          className="btn-primary disabled:opacity-50"
        >
          {normalizing ? 'Normalizing...' : 'Normalize Data'}
        </button>
      </div>

      {/* Export Format Selection */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Step 2: Choose Export Format</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {formats.map((format) => {
            const Icon = format.icon;
            return (
              <button
                key={format.id}
                onClick={() => setExportFormat(format.id)}
                className={`p-6 border-2 rounded-lg transition-all text-left ${
                  exportFormat === format.id
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-300 hover:border-gray-400'
                }`}
              >
                <div className="flex items-center justify-between mb-3">
                  <Icon className={`w-8 h-8 ${exportFormat === format.id ? 'text-primary-600' : 'text-gray-400'}`} />
                  {exportFormat === format.id && (
                    <CheckCircle className="w-5 h-5 text-primary-600" />
                  )}
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">{format.name}</h3>
                <p className="text-sm text-gray-600">{format.description}</p>
              </button>
            );
          })}
        </div>
      </div>

      {/* Export Section */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Step 3: Export</h2>
        <p className="text-gray-600 mb-4">
          Export your normalized data in the selected format.
        </p>
        <button
          onClick={handleExport}
          disabled={exporting}
          className="btn-primary disabled:opacity-50"
        >
          <Download className="w-5 h-5 inline mr-2" />
          {exporting ? 'Exporting...' : `Export as ${exportFormat.toUpperCase()}`}
        </button>

        {exportResult && (
          <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-start gap-3">
              <CheckCircle className="w-5 h-5 text-green-600 mt-0.5" />
              <div className="flex-1">
                <h3 className="font-semibold text-green-900">Export Successful!</h3>
                <p className="text-sm text-green-700 mt-1">
                  Your data has been exported to: <code className="bg-green-100 px-2 py-1 rounded">{exportResult.file_path}</code>
                </p>
                {exportResult.download_url && (
                  <a
                    href={`http://localhost:8000${exportResult.download_url}`}
                    className="inline-block mt-3 text-sm text-green-700 hover:text-green-800 font-medium"
                    download
                  >
                    Download File →
                  </a>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Information */}
      <div className="card bg-blue-50 border border-blue-200">
        <h3 className="font-semibold text-blue-900 mb-2">📊 Export Information</h3>
        <ul className="space-y-2 text-sm text-blue-800">
          <li>• <strong>JSON:</strong> Best for developers, contains all metadata and nested data structures</li>
          <li>• <strong>CSV:</strong> Simple format that opens in Excel, Google Sheets, or any spreadsheet app</li>
          <li>• <strong>Excel:</strong> Organized into multiple sheets by category with formatting</li>
          <li>• All exports include timestamps and are saved with unique filenames</li>
          <li>• Your data remains on your local machine and is never uploaded to external servers</li>
        </ul>
      </div>
    </div>
  );
}
