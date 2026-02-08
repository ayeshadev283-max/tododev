'use client';

import { useState, useEffect } from 'react';
import { useAuth } from '@/lib/auth';
import ChatInterface from '@/src/components/ChatInterface';
import { FiMessageSquare, FiX } from 'react-icons/fi';

export default function FloatingChatWidget() {
  const { user } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [hasUnread, setHasUnread] = useState(false);

  // Show unread indicator when there's activity
  useEffect(() => {
    if (isOpen) {
      setHasUnread(false);
    }
  }, [isOpen]);

  if (!user) {
    // Don't show the widget if user is not authenticated
    return null;
  }

  return (
    <>
      {isOpen ? (
        <div className="fixed bottom-24 right-6 z-50 w-80 h-96 bg-white rounded-lg shadow-xl border border-gray-200 flex flex-col">
          <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-gray-50 rounded-t-lg">
            <h3 className="font-semibold text-gray-800">Todo AI Assistant</h3>
            <button
              onClick={() => setIsOpen(false)}
              className="text-gray-500 hover:text-gray-700 transition-colors"
            >
              <FiX size={18} />
            </button>
          </div>
          <div className="flex-grow overflow-y-auto overflow-x-hidden">
            <ChatInterface />
          </div>
        </div>
      ) : (
        <button
          onClick={() => {
            setIsOpen(true);
            setHasUnread(false);
          }}
          className={`fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full shadow-lg flex items-center justify-center transition-all duration-200 ${
            hasUnread
              ? 'bg-indigo-600 text-white transform scale-110'
              : 'bg-indigo-500 text-white hover:bg-indigo-600'
          }`}
          aria-label="Open chat"
        >
          <FiMessageSquare size={20} />
          {hasUnread && (
            <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full flex items-center justify-center text-xs text-white"></span>
          )}
        </button>
      )}
    </>
  );
}