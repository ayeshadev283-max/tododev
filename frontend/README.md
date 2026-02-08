# Todo AI Chatbot Frontend

This is the frontend for the Todo AI Chatbot application, built with Next.js and integrated with OpenAI ChatKit for natural language task management.

## Features

- **Natural Language Task Management**: Interact with your todo list using natural language commands
- **AI-Powered Interface**: Conversational AI assistant that understands task-related commands
- **Real-time Chat Interface**: Interactive chat interface for managing tasks
- **Responsive Design**: Works on desktop and mobile devices

## Natural Language Commands

The AI assistant understands the following commands:

### Task Creation
- `"Add a task to buy groceries"`
- `"I need to remember to pay bills"`

### Task Listing
- `"Show me all my tasks"`
- `"What's pending?"`
- `"What have I completed?"`

### Task Completion
- `"Mark task 3 as complete"`

### Task Deletion
- `"Delete the meeting task"`

### Task Updates
- `"Change task 1 to 'Call mom tonight'"`

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create a `.env.local` file with your environment variables:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-here
```

3. Run the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`.

## Architecture

- **Next.js**: React framework for the frontend
- **Tailwind CSS**: Styling framework
- **OpenAI ChatKit**: AI-powered chat interface
- **Better Auth**: Authentication system
- **REST API**: Communication with backend services

## Components

- `ChatInterface`: Main chat interface component
- `MessageList`: Displays conversation history
- `MessageInput`: Input field for user messages
- `FloatingChatWidget`: Optional floating chat widget

## API Integration

The frontend communicates with the backend through the `/api/v1/chat/` endpoint, sending user messages and receiving AI-generated responses with task operations.

## Environment Variables

- `NEXT_PUBLIC_API_URL`: Backend API URL
- `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`: OpenAI domain key for ChatKit (if using hosted version)

## Deployment

For deployment, ensure your domain is added to OpenAI's domain allowlist if using the hosted ChatKit option.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT