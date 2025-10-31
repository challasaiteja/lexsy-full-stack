import React, { useState } from 'react';
import { FiDownload, FiCheckCircle, FiRefreshCw } from 'react-icons/fi';

const DocumentPreview = ({ 
  sessionId, 
  filename, 
  downloadUrl, 
  onReset 
}) => {
  const [downloading, setDownloading] = useState(false);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = filename.replace('.docx', '_completed.docx');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (error) {
      console.error('Download error:', error);
      alert('Failed to download document. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="bg-white rounded-2xl shadow-2xl p-8">
        <div className="text-center">
          {/* Success Icon */}
          <div className="mx-auto w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-6">
            <FiCheckCircle className="text-5xl text-green-600" />
          </div>

          {/* Success Message */}
          <h2 className="text-3xl font-bold text-gray-800 mb-3">
            Document Ready!
          </h2>
          <p className="text-gray-600 mb-8">
            Your document has been successfully completed and is ready for download.
          </p>

          {/* File Info */}
          <div className="bg-gray-50 rounded-xl p-6 mb-8">
            <p className="text-sm text-gray-500 mb-1">File Name</p>
            <p className="text-lg font-semibold text-gray-800">
              {filename.replace('.docx', '_completed.docx')}
            </p>
          </div>

          {/* Action Buttons */}
          <div className="space-y-3">
            <button
              onClick={handleDownload}
              disabled={downloading}
              className={`w-full py-4 rounded-xl font-semibold text-white transition-all flex items-center justify-center space-x-3 ${
                downloading
                  ? 'bg-gray-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-primary-600 to-primary-700 hover:from-primary-700 hover:to-primary-800'
              }`}
            >
              <FiDownload className="text-xl" />
              <span>
                {downloading ? 'Downloading...' : 'Download Document'}
              </span>
            </button>

            <button
              onClick={onReset}
              className="w-full py-4 border-2 border-gray-300 rounded-xl font-semibold text-gray-700 hover:border-primary-500 hover:text-primary-600 transition-all flex items-center justify-center space-x-3"
            >
              <FiRefreshCw className="text-xl" />
              <span>Process Another Document</span>
            </button>
          </div>

          {/* Additional Info */}
          <div className="mt-8 p-4 bg-blue-50 rounded-xl border border-blue-200">
            <p className="text-sm text-blue-800">
              <strong>Tip:</strong> Your completed document maintains all the original formatting, styles, and structure from your template.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DocumentPreview;

