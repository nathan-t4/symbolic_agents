'use client';

import { useState, useRef, useEffect } from 'react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const supportedModels: Record<string, string[]> = {
  groq: ['meta-llama/llama-4-scout-17b-16e-instruct', 'openai/gpt-oss-20b'],
};

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const [isInitializing, setIsInitializing] = useState(false);
  const [serverStatus, setServerStatus] = useState<'stopped' | 'starting' | 'running' | 'not_running'>('stopped');
  const [modelProvider, setModelProvider] = useState('groq');
  const [modelName, setModelName] = useState(supportedModels['groq'][0]);
  const [agentType, setAgentType] = useState<string>('ecommerce');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Check if server is already running
    checkServerHealth();
    
    // Get agent type from URL search params if available
    const urlParams = new URLSearchParams(window.location.search);
    const urlAgentType = urlParams.get('agent');
    setAgentType(urlAgentType || 'ecommerce');

    // Cleanup could be handled here if needed
  }, []);

  const handleModelChange = async (newProvider: string, newModel: string) => {
    setModelProvider(newProvider);
    setModelName(newModel);
    
    // If agent is already initialized, reinitialize with new model
    if (isInitialized) {
      setIsInitialized(false);
      setMessages([]);
      // Wait a tick for state to update, then initialize with new values
      await new Promise(resolve => setTimeout(resolve, 10));
      await initializeAgent(newProvider, newModel);
    }
  };

  const handleAgentChange = (newAgentType: string) => {
    setAgentType(newAgentType);
    // If agent is already initialized, reinitialize with new agent type
    if (isInitialized) {
      setIsInitialized(false);
      setMessages([]);
      // Wait a tick for state to update, then initialize with new values
      initializeAgent(modelProvider, modelName);
    }
  };

  const handleProviderChange = async (newProvider: string) => {
    const modelsForProvider = supportedModels[newProvider] || [];
    const newModel = modelsForProvider[0] || '';
    setModelProvider(newProvider);
    setModelName(newModel);
    
    // If agent is already initialized, reinitialize with new provider/model
    if (isInitialized) {
      setIsInitialized(false);
      setMessages([]);
      await new Promise(resolve => setTimeout(resolve, 10));
      await initializeAgent(newProvider, newModel);
    }
  };

  const checkServerHealth = async () => {
    try {
      const response = await fetch('/api/health');
      if (response.ok) {
        const data = await response.json();
        setServerStatus('running');
        setIsInitialized(data.agent_initialized || false);
      } else {
        setServerStatus('not_running');
      }
    } catch (error) {
      // Silently handle errors - server is just not running yet
      setServerStatus('stopped');
    }
  };

  const startServer = async () => {
    if (serverStatus === 'running') return;
    
    setServerStatus('starting');
    try {
      const response = await fetch('/api/server', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'start' }),
      });

      if (!response.ok) {
        throw new Error('Failed to start server');
      }

      // Wait a bit for server to start, then check health
      await new Promise(resolve => setTimeout(resolve, 3000));
      await checkServerHealth();
    } catch (error) {
      console.error('Failed to start server:', error);
      setServerStatus('stopped');
    }
  };

  const initializeAgent = async (provider: string = modelProvider, model: string = modelName) => {
    setIsInitializing(true);
    try {
      // Get agent type from URL search params or default to environment variable
      const response = await fetch('/api/initialize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model_provider: provider,
          model_name: model,
          agent_type: agentType,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to initialize agent');
      }

      setIsInitialized(true);
      setMessages([{
        role: 'assistant',
        content: 'Hello! I\'m your AI agent. How can I help you today?',
        timestamp: new Date(),
      }]);
    } catch (error: any) {
      alert(`Failed to initialize agent: ${error.message}`);
    } finally {
      setIsInitializing(false);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || isLoading || !isInitialized) return;

    const userMessage: Message = {
      role: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage.content }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to get response');
      }

      const data = await response.json();
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `Error: ${error.message}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex h-screen flex-col bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 dark:from-slate-900 dark:via-slate-800 dark:to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/80 backdrop-blur-sm dark:border-slate-700 dark:bg-slate-800/80">
        <div className="mx-auto max-w-4xl px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
                Symbolic Agents
          </h1>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                {serverStatus === 'running' 
                  ? isInitialized 
                    ? 'Ready to chat' 
                    : 'Agent not initialized'
                  : 'Server not running'}
              </p>
            </div>
            <div className="flex gap-2">
              {serverStatus !== 'running' && (
                <button
                  onClick={startServer}
                  disabled={serverStatus === 'starting'}
                  className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:opacity-50"
                >
                  {serverStatus === 'starting' ? 'Starting...' : 'Start Server'}
                </button>
              )}
              {serverStatus === 'running' && isInitialized && (
                <>
                  <select
                    value={agentType}
                    onChange={(e) => handleAgentChange(e.target.value)}
                    disabled={isInitializing}
                    className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
                  >
                    <option value="ecommerce">E-commerce</option>
                  </select>
                  <select
                    value={modelProvider}
                    onChange={(e) => handleProviderChange(e.target.value)}
                    disabled={isInitializing}
                    className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
                  >
                    {Object.keys(supportedModels).map((provider) => (
                      <option key={provider} value={provider}>{provider.charAt(0).toUpperCase() + provider.slice(1)}</option>
                    ))}
                  </select>
                  <select
                    value={modelName}
                    onChange={(e) => handleModelChange(modelProvider, e.target.value)}
                    disabled={isInitializing}
                    className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
                  >
                    {(supportedModels[modelProvider] || []).map((model) => (
                      <option key={model} value={model}>{model}</option>
                    ))}
                  </select>
                </>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-4xl">
          {messages.length === 0 ? (
            <div className="flex h-full items-center justify-center">
              <div className="text-center">
                <div className="mb-4 text-6xl">🤖</div>
                <h2 className="mb-2 text-xl font-semibold text-slate-900 dark:text-slate-100">
                  Welcome to Symbolic Agents Chat
                </h2>
                {isInitializing ? (
  <div className="flex h-full items-center justify-center">
    <div className="text-center">
      <div className="mb-4 flex justify-center">
        <div className="flex gap-1">
          <div className="h-3 w-3 animate-bounce rounded-full bg-indigo-600 [animation-delay:-0.3s]"></div>
          <div className="h-3 w-3 animate-bounce rounded-full bg-indigo-600 [animation-delay:-0.15s]"></div>
          <div className="h-3 w-3 animate-bounce rounded-full bg-indigo-600"></div>
        </div>
      </div>
      <p className="text-slate-600 dark:text-slate-400">
        Initializing agent...
      </p>
    </div>
  </div>
) : serverStatus === 'running' && !isInitialized ? (
  <div className="mt-6 space-y-4">
    <p className="text-slate-600 dark:text-slate-400 mb-4">
      Select your agent, model and initialize to get started
    </p>
    <div className="flex flex-col items-center gap-4">
      <div className="flex gap-3">
        <select
          value={agentType}
          onChange={(e) => handleAgentChange(e.target.value)}
          disabled={isInitializing}
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
        >
          <option value="ecommerce">E-commerce</option>
        </select>
        <select
          value={modelProvider}
          onChange={(e) => handleProviderChange(e.target.value)}
          disabled={isInitializing}
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
        >
          {Object.keys(supportedModels).map((provider) => (
            <option key={provider} value={provider}>{provider.charAt(0).toUpperCase() + provider.slice(1)}</option>
          ))}
        </select>
        <select
          value={modelName}
          onChange={(e) => handleModelChange(modelProvider, e.target.value)}
          disabled={isInitializing}
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600"
        >
          {(supportedModels[modelProvider] || []).map((model) => (
            <option key={model} value={model}>{model}</option>
          ))}
        </select>
      </div>
      <button
        onClick={() => initializeAgent()}
        disabled={isInitializing}
        className="rounded-lg bg-indigo-600 px-6 py-3 text-sm font-medium text-white transition-colors hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isInitializing ? 'Initializing...' : 'Initialize Agent'}
      </button>
    </div>
  </div>
) : serverStatus === 'running' ? (
  <p className="text-slate-600 dark:text-slate-400">
    Send a message to start chatting
  </p>
) : (
  <p className="text-slate-600 dark:text-slate-400">
    Start the server to begin
  </p>
)}
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`flex ${
                    message.role === 'user' ? 'justify-end' : 'justify-start'
                  }`}
                >
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                      message.role === 'user'
                        ? 'bg-blue-600 text-white'
                        : 'bg-white text-slate-900 shadow-md dark:bg-slate-800 dark:text-slate-100'
                    }`}
                  >
                    <p className="whitespace-pre-wrap break-words">{message.content}</p>
                    <p
                      className={`mt-1 text-xs ${
                        message.role === 'user'
                          ? 'text-blue-100'
                          : 'text-slate-500 dark:text-slate-400'
                      }`}
                    >
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="rounded-2xl bg-white px-4 py-3 shadow-md dark:bg-slate-800">
                    <div className="flex gap-1">
                      <div className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.3s]"></div>
                      <div className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.15s]"></div>
                      <div className="h-2 w-2 animate-bounce rounded-full bg-slate-400"></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>
      </div>

      {/* Input */}
      <div className="border-t border-slate-200 bg-white/80 backdrop-blur-sm dark:border-slate-700 dark:bg-slate-800/80">
        <div className="mx-auto max-w-4xl px-4 py-4">
          <div className="flex gap-3">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={
                isInitialized
                  ? 'Type your message...'
                  : 'Initialize the agent first...'
              }
              disabled={!isInitialized || isLoading}
              rows={1}
              className="flex-1 resize-none rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50 dark:border-slate-600 dark:bg-slate-700 dark:text-slate-100 dark:placeholder-slate-500"
              style={{
                minHeight: '52px',
                maxHeight: '200px',
              }}
              onInput={(e) => {
                const target = e.target as HTMLTextAreaElement;
                target.style.height = 'auto';
                target.style.height = `${Math.min(target.scrollHeight, 200)}px`;
              }}
            />
            <button
              onClick={sendMessage}
              disabled={!isInitialized || isLoading || !input.trim()}
              className="flex items-center justify-center rounded-xl bg-blue-600 px-6 py-3 font-medium text-white transition-colors hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                className="h-5 w-5"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
