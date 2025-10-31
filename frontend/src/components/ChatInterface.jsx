import React, { useState, useRef, useEffect } from 'react';
import { FiSend, FiUser, FiCpu, FiCheckCircle } from 'react-icons/fi';

const ChatInterface = ({ 
  sessionId, 
  placeholders, 
  onSendMessage, 
  onComplete 
}) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [filledValues, setFilledValues] = useState({});
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Initial greeting
    const remainingCount = placeholders.length;
    setMessages([
      {
        type: 'assistant',
        content: `Hello! I've analyzed your document and found ${remainingCount} placeholder${remainingCount !== 1 ? 's' : ''} that need to be filled. Let's go through them together. ${placeholders[0] ? `First, ${placeholders[0].description}` : ''}`
      }
    ]);
  }, [placeholders]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || loading) return;

    const userMessage = inputMessage;
    setInputMessage('');
    setLoading(true);

    // Add user message
    setMessages(prev => [...prev, { type: 'user', content: userMessage }]);

    try {
      const response = await onSendMessage(sessionId, userMessage);
      
      // Update filled values
      if (response.extracted_values) {
        setFilledValues(prev => ({
          ...prev,
          ...response.extracted_values
        }));
      }

      // Add assistant response
      setMessages(prev => [
        ...prev,
        { type: 'assistant', content: response.response }
      ]);

      // Check if all placeholders are filled
      const totalFilled = Object.keys({
        ...filledValues,
        ...response.extracted_values
      }).length;
      
      if (totalFilled === placeholders.length) {
        setTimeout(() => {
          setMessages(prev => [
            ...prev,
            { 
              type: 'assistant', 
              content: 'Great! All placeholders have been filled. You can now generate and download your completed document!' 
            }
          ]);
        }, 500);
      }
    } catch (error) {
      setMessages(prev => [
        ...prev,
        { 
          type: 'assistant', 
          content: 'Sorry, I encountered an error. Please try again.' 
        }
      ]);
      console.error('Chat error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const remainingPlaceholders = placeholders.filter(
    p => !filledValues[p.name]
  );
  const progress = (Object.keys(filledValues).length / placeholders.length) * 100;

  return (
    <div className="w-full max-w-4xl mx-auto">
      <div className="bg-white rounded-2xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-primary-600 to-primary-700 p-6">
          <h2 className="text-2xl font-bold text-white mb-3">
            Fill Document Placeholders
          </h2>
          
          {/* Progress Bar */}
          <div className="bg-white bg-opacity-20 rounded-full h-3 mb-2">
            <div
              className="bg-white h-3 rounded-full transition-all duration-500"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="text-white text-sm">
            {Object.keys(filledValues).length} of {placeholders.length} filled
            {remainingPlaceholders.length > 0 && (
              <span className="ml-2">
                • Next: {remainingPlaceholders[0].description}
              </span>
            )}
          </p>
        </div>

        {/* Messages */}
        <div className="h-96 overflow-y-auto p-6 bg-gray-50">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`mb-4 flex ${
                message.type === 'user' ? 'justify-end' : 'justify-start'
              } fade-in`}
            >
              <div
                className={`flex items-start space-x-2 max-w-3xl ${
                  message.type === 'user' ? 'flex-row-reverse space-x-reverse' : ''
                }`}
              >
                <div
                  className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.type === 'user'
                      ? 'bg-primary-600'
                      : 'bg-gradient-to-br from-purple-500 to-pink-500'
                  }`}
                >
                  {message.type === 'user' ? (
                    <FiUser className="text-white" />
                  ) : (
                    <FiCpu className="text-white" />
                  )}
                </div>
                <div
                  className={`px-4 py-3 rounded-2xl ${
                    message.type === 'user'
                      ? 'bg-primary-600 text-white'
                      : 'bg-white text-gray-800 shadow-md'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{message.content}</p>
                </div>
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start mb-4 fade-in">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
                  <FiCpu className="text-white" />
                </div>
                <div className="bg-white px-4 py-3 rounded-2xl shadow-md">
                  <div className="flex space-x-2">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="p-4 bg-white border-t border-gray-200">
          <div className="flex space-x-3">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your response..."
              disabled={loading}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
            <button
              onClick={handleSendMessage}
              disabled={loading || !inputMessage.trim()}
              className={`px-6 py-3 rounded-xl font-semibold transition-all ${
                loading || !inputMessage.trim()
                  ? 'bg-gray-300 cursor-not-allowed'
                  : 'bg-primary-600 hover:bg-primary-700 text-white'
              }`}
            >
              <FiSend className="text-xl" />
            </button>
          </div>
        </div>

        {/* Complete Button */}
        {progress === 100 && (
          <div className="p-4 bg-green-50 border-t border-green-200">
            <button
              onClick={() => onComplete(filledValues)}
              className="w-full py-3 bg-green-600 hover:bg-green-700 text-white rounded-xl font-semibold flex items-center justify-center space-x-2 transition-all"
            >
              <FiCheckCircle className="text-xl" />
              <span>Generate Document</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatInterface;

