import { useState, useRef, useEffect } from "react";
import axios from "axios";

function ChatBot() {
  const [messages, setMessages] = useState([
    {
      role: "model",
      text: "Hi! I'm the Land Registry Assistant. I can help you understand how the forgery detection system works, answer questions about land document registration, or explain what blockchain and IPFS are used for. How can I help you?"
    }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    const text = input.trim();
    if (!text || loading) return;

    const userMsg = { role: "user", text };
    const updatedMessages = [...messages, userMsg];
    setMessages(updatedMessages);
    setInput("");
    setLoading(true);

    // Build history in Gemini format (exclude welcome message)
    const history = updatedMessages
      .slice(1, -1) // exclude welcome msg and current msg
      .map(m => ({
        role: m.role,
        parts: [{ text: m.text }]
      }));

    try {
      const res = await axios.post("http://127.0.0.1:5050/chat", {
        message: text,
        history
      });

      setMessages(prev => [
        ...prev,
        { role: "model", text: res.data.reply }
      ]);
    } catch {
      setMessages(prev => [
        ...prev,
        { role: "model", text: "Sorry, I couldn't connect to the server. Please make sure Flask is running." }
      ]);
    }

    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const suggestedQuestions = [
    "How does forgery detection work?",
    "What is stored on blockchain?",
    "What is IPFS used for?",
    "How do I register a document?"
  ];

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
      <div className="bg-white shadow-lg rounded-xl w-full max-w-2xl flex flex-col" style={{ height: "600px" }}>

        {/* Header */}
        <div className="bg-blue-700 text-white px-6 py-4 rounded-t-xl">
          <h2 className="text-lg font-bold">🤖 Land Registry Assistant</h2>
          <p className="text-blue-200 text-sm">Ask me anything about the system</p>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 py-4 space-y-3">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-xs lg:max-w-md px-4 py-2 rounded-2xl text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-blue-700 text-white rounded-br-sm"
                    : "bg-gray-100 text-gray-800 rounded-bl-sm"
                }`}
              >
                {msg.text}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 text-gray-500 px-4 py-2 rounded-2xl rounded-bl-sm text-sm">
                Thinking...
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Suggested questions — show only at start */}
        {messages.length === 1 && (
          <div className="px-4 pb-2 flex flex-wrap gap-2">
            {suggestedQuestions.map((q, i) => (
              <button
                key={i}
                onClick={() => setInput(q)}
                className="text-xs bg-blue-50 text-blue-700 border border-blue-200 rounded-full px-3 py-1 hover:bg-blue-100"
              >
                {q}
              </button>
            ))}
          </div>
        )}

        {/* Input */}
        <div className="px-4 py-3 border-t flex gap-2">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question..."
            className="flex-1 border rounded-full px-4 py-2 text-sm outline-none focus:border-blue-400"
            disabled={loading}
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="bg-blue-700 text-white px-4 py-2 rounded-full text-sm font-semibold disabled:opacity-50"
          >
            Send
          </button>
        </div>

      </div>
    </div>
  );
}

export default ChatBot;