import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ChatInterface from './components/ChatInterface';
import DocumentPreview from './components/DocumentPreview';
import { 
  uploadDocument, 
  sendChatMessage, 
  generateDocument, 
  getDownloadUrl 
} from './services/api';

function App() {
  const [stage, setStage] = useState('upload'); // upload, chat, complete
  const [loading, setLoading] = useState(false);
  const [sessionData, setSessionData] = useState(null);
  const [error, setError] = useState(null);

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await uploadDocument(file);
      setSessionData({
        sessionId: response.session_id,
        filename: response.filename,
        placeholders: response.placeholders,
        documentPreview: response.document_preview
      });
      setStage('chat');
    } catch (err) {
      console.error('Upload error:', err);
      setError(err.response?.data?.detail || 'Failed to upload document. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (sessionId, message) => {
    try {
      const response = await sendChatMessage(sessionId, message);
      return response;
    } catch (err) {
      console.error('Chat error:', err);
      throw err;
    }
  };

  const handleComplete = async (filledValues) => {
    setLoading(true);
    setError(null);
    
    try {
      await generateDocument(sessionData.sessionId, filledValues);
      setStage('complete');
    } catch (err) {
      console.error('Generate error:', err);
      setError(err.response?.data?.detail || 'Failed to generate document. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setStage('upload');
    setSessionData(null);
    setError(null);
  };

  return (
    <div className="min-h-screen py-8 px-4">
      <div className="container mx-auto">
        {/* Header */}
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-3 drop-shadow-lg">
            Legal Document Filler
          </h1>
          <p className="text-xl text-white opacity-90">
            Automatically fill legal documents with AI-powered assistance
          </p>
        </header>

        {/* Error Message */}
        {error && (
          <div className="max-w-2xl mx-auto mb-6 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-xl fade-in">
            <p className="font-semibold">Error</p>
            <p>{error}</p>
          </div>
        )}

        {/* Main Content */}
        <main>
          {stage === 'upload' && (
            <FileUpload 
              onFileUpload={handleFileUpload} 
              loading={loading} 
            />
          )}

          {stage === 'chat' && sessionData && (
            <ChatInterface
              sessionId={sessionData.sessionId}
              placeholders={sessionData.placeholders}
              onSendMessage={handleSendMessage}
              onComplete={handleComplete}
            />
          )}

          {stage === 'complete' && sessionData && (
            <DocumentPreview
              sessionId={sessionData.sessionId}
              filename={sessionData.filename}
              downloadUrl={getDownloadUrl(sessionData.sessionId)}
              onReset={handleReset}
            />
          )}
        </main>

        {/* Footer */}
        <footer className="mt-16 text-center text-white opacity-75">
          <p className="text-sm">
            Powered by OpenAI • Built with React & FastAPI
          </p>
          <div className="mt-4 flex justify-center space-x-4 text-xs">
            <span>Stage: {stage}</span>
            {sessionData && (
              <span>Session: {sessionData.sessionId.slice(0, 8)}...</span>
            )}
          </div>
        </footer>
      </div>
    </div>
  );
}

export default App;

