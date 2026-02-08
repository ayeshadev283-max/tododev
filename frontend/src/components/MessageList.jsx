import React from 'react';

export default function MessageList({ messages }) {
  if (messages.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-500">
        <div className="bg-gray-200 border-2 border-dashed rounded-xl w-16 h-16 mb-4" />
        <p className="text-lg">No messages yet</p>
        <p className="text-sm mt-1">Send a message to start the conversation</p>
      </div>
    );
  }

  return (
    <div className="space-y-3 w-full">
      {messages.map((message, index) => (
        <div
          key={index}
          className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
        >
          <div
            className={`max-w-[85%] sm:max-w-[80%] rounded-2xl px-4 py-3 shadow-sm ${
              message.role === 'user'
                ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-br-md'
                : 'bg-white text-gray-800 border border-gray-200 rounded-bl-md'
            }`}
          >
            <div className="whitespace-pre-wrap break-words text-sm sm:text-base">
              {/* Format assistant responses to highlight task information */}
              {message.role === 'assistant' ? (
                <FormattedAssistantMessage content={message.content} />
              ) : (
                message.content
              )}
            </div>
            <div
              className={`text-xs mt-2 opacity-70 ${
                message.role === 'user' ? 'text-blue-100' : 'text-gray-500'
              }`}
            >
              {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

// Component to format assistant messages with better readability for task information
function FormattedAssistantMessage({ content }) {
  // Check if the content contains task information (has bullet points or numbered lists)
  const hasListFormat = content.includes('\n') && (content.includes('- ') || content.includes('. ['));

  if (hasListFormat) {
    // Split content into lines
    const lines = content.split('\n');

    return (
      <div className="space-y-1">
        {lines.map((line, idx) => {
          // Check if line is a task item (starts with number and bracket like "1. [X]")
          if (/^\d+\.\s\[/.test(line)) {
            return (
              <div key={idx} className="flex items-start">
                <span className="mr-2 mt-0.5 text-sm">{line.substring(0, line.indexOf(']') + 1)}</span>
                <span className="text-sm">{line.substring(line.indexOf(']') + 1).trim()}</span>
              </div>
            );
          }

          // Check if line is a regular list item
          if (line.trim().startsWith('- ')) {
            return (
              <div key={idx} className="flex items-start">
                <span className="mr-2 mt-0.5">•</span>
                <span className="text-sm">{line.substring(2)}</span>
              </div>
            );
          }

          // Regular line
          return <div key={idx} className="text-sm">{line}</div>;
        })}
      </div>
    );
  }

  // If not a list format, return as plain text
  return <>{content}</>;
}