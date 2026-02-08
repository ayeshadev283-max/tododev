'use client';

import { useState, useEffect } from 'react';
import { useAuth } from '@/lib/auth';
import ChatInterface from '@/src/components/ChatInterface';

export default function ChatPage() {
  const { user, isLoading, isAuthenticated } = useAuth();
  const [userId, setUserId] = useState<string | null>(null);

  useEffect(() => {
    if (user?.id) {
      setUserId(user.id);
    }
  }, [user]);

  if (isLoading) {
    return <div className="flex items-center justify-center min-h-screen">Loading...</div>;
  }

  if (!isAuthenticated) {
    // Redirect to login if not authenticated
    if (typeof window !== 'undefined') {
      window.location.href = '/login';
    }
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <ChatInterface />
    </div>
  );
}