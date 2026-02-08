// API client service for chat endpoint
import { apiFetch } from '@/lib/api';

/**
 * Send a message to the chat endpoint
 * @param {string} userId - The ID of the user sending the message
 * @param {string} message - The message content
 * @param {number|null} conversationId - Optional conversation ID (if null, creates new conversation)
 * @returns {Promise<Object>} Promise resolving to chat response
 */
export async function sendMessageToChat(userId, message, conversationId = null) {
  try {
    const requestBody = {
      conversation_id: conversationId || undefined, // Send as undefined if null to let backend create new
      message: message,
    };

    const response = await apiFetch(`/api/${userId}/chat`, {
      method: 'POST',
      body: JSON.stringify(requestBody),
    });

    return response;
  } catch (error) {
    console.error('Error sending message to chat:', error);
    throw error;
  }
}

/**
 * Get conversation history
 * @param {string} userId - The ID of the user
 * @param {number} conversationId - The conversation ID to fetch history for
 * @returns {Promise<Object>} Promise resolving to conversation data
 */
export async function getConversationHistory(userId, conversationId) {
  try {
    const response = await apiFetch(`/api/v1/conversations/${conversationId}`, {
      method: 'GET',
    });

    return response;
  } catch (error) {
    console.error('Error fetching conversation history:', error);
    throw error;
  }
}