import { useState, useRef, useEffect } from 'react';
import { useAuth } from '@/lib/auth';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import { sendMessageToChat } from '../services/api';

export default function ChatInterface() {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [conversationId, setConversationId] = useState(null);
  const messagesEndRef = useRef(null);

  // Sample commands for the user
  const sampleCommands = [
    "Add a task to buy groceries",
    "Show me all my tasks",
    "What's pending?",
    "Mark task 3 as complete",
    "Delete the meeting task",
    "Change task 1 to 'Call mom tonight'",
    "I need to remember to pay bills",
    "What have I completed?"
  ];

  // Scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    // Use a slight delay to ensure DOM has updated
    setTimeout(() => {
      if (messagesEndRef.current) {
        messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
      }
    }, 10);
  };

  const handleSendMessage = async (content) => {
    if (isLoading || !user?.id) return;

    setIsLoading(true);
    setError(null);

    try {
      // Add user message to the chat
      const userMessage = {
        role: 'user',
        content,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, userMessage]);

      // Send message to backend
      const response = await sendMessageToChat(user.id, content, conversationId);

      // Update conversation ID if it's a new conversation
      if (response.conversation_id && !conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant response to the chat
      const assistantMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      console.error('Error sending message:', err);
      setError(err instanceof Error ? err.message : 'Failed to send message');

      // Add error message to the chat
      const errorMessage = {
        role: 'assistant',
        content: `Error: ${err instanceof Error ? err.message : 'Failed to send message'}`,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSampleCommandClick = (command) => {
    handleSendMessage(command);
  };

  return (
    <div className="w-full max-w-4xl mx-auto h-[calc(100vh-2rem)] flex flex-col bg-gray-50">
      <div className="bg-white shadow-sm border border-gray-200 flex-grow flex flex-col h-full flex-shrink-0">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-blue-700 text-white p-4 border-b border-gray-200 flex-shrink-0">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <h1 className="text-lg sm:text-xl font-semibold">Todo AI Assistant</h1>
              <p className="text-blue-100 text-sm">Manage your tasks with natural language</p>
            </div>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border-l-4 border-red-500 p-3 m-3 rounded-lg flex-shrink-0">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        {/* Messages Container - Fixed to ensure proper scrolling */}
        <div className="flex-grow overflow-y-auto p-3 sm:p-4 bg-gradient-to-b from-white to-gray-50" style={{ minHeight: 0 }}>
          <div className="max-w-full">
            {messages.length === 0 && (
              <div className="mb-6">
                <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 mb-6">
                  <h3 className="font-semibold text-blue-800 mb-2">How to use the Todo AI Assistant:</h3>
                  <ul className="text-blue-700 text-sm space-y-1">
                    <li>• <strong>Add tasks:</strong> Say "Add a task to buy groceries"</li>
                    <li>• <strong>List tasks:</strong> Say "Show me all my tasks" or "What's pending?"</li>
                    <li>• <strong>Complete tasks:</strong> Say "Mark task 3 as complete"</li>
                    <li>• <strong>Delete tasks:</strong> Say "Delete the meeting task"</li>
                    <li>• <strong>Update tasks:</strong> Say "Change task 1 to 'Call mom tonight'"</li>
                  </ul>
                </div>

                <h4 className="font-medium text-gray-700 mb-3">Try these examples:</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {sampleCommands.map((command, index) => (
                    <button
                      key={index}
                      onClick={() => handleSampleCommandClick(command)}
                      disabled={isLoading}
                      className="text-left p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 hover:border-blue-300 transition-colors text-sm text-gray-700 truncate"
                    >
                      {command}
                    </button>
                  ))}
                </div>
              </div>
            )}
            <MessageList messages={messages} />
          </div>
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 bg-white p-3 sm:p-4 flex-shrink-0">
          <MessageInput
            onSendMessage={handleSendMessage}
            disabled={isLoading}
          />

          {isLoading && (
            <div className="mt-2 flex items-center justify-center">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
              <span className="ml-2 text-sm text-gray-500">AI assistant is thinking...</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}