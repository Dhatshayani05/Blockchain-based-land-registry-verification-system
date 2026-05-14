import { useNavigate } from "react-router-dom";

export default function HomePage() {
  const navigate = useNavigate();
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navbar */}
      <nav className="bg-blue-900 text-white px-8 py-4 flex justify-between items-center">
        <div className="text-lg font-semibold">
          Land Document Verification
        </div>
        <div className="space-x-4">
          <button className="bg-blue-800 px-4 py-2 rounded">
            Home
          </button>
          <button onClick={() => navigate("/upload")} className="bg-blue-700 px-4 py-2 rounded">
            Upload Document
          </button>
          <button onClick={() => navigate("/chat")} className="bg-green-600 px-4 py-2 rounded">
            🤖 AI Assistant
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="text-center py-20 bg-gradient-to-b from-blue-900 to-blue-700 text-white">
        <span className="inline-block bg-blue-800 px-4 py-1 rounded-full text-sm mb-4">
          Secure & Reliable Verification
        </span>
        <h1 className="text-4xl font-bold mb-4">
          AI-Based Land Document <span className="text-blue-200">Verification System</span>
        </h1>
        <p className="max-w-2xl mx-auto text-blue-100 mb-8">
          Verify the authenticity of land documents using OCR, AI-based forgery
          detection, and blockchain-backed security.
        </p>

        <div className="space-x-4">
          <button onClick={() => navigate("/upload")} className="bg-white text-blue-900 px-6 py-3 rounded font-semibold">
            Upload Document
          </button>
          <button onClick={() => navigate("/chat")} className="bg-green-500 text-white px-6 py-3 rounded font-semibold">
            🤖 Ask AI Assistant
          </button>
          <button className="border border-white px-6 py-3 rounded">
            Learn More →
          </button>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 px-10 grid grid-cols-1 md:grid-cols-4 gap-6">
        {[
          ["OCR Extraction", "Extracts text from scanned land documents"],
          ["Forgery Detection", "Detects tampering or alterations"],
          ["Field Validation", "Checks owner name, survey no, patta no"],
          ["Instant Results", "Fast AI-based verification"],
        ].map(([title, desc]) => (
          <div key={title} className="bg-white p-6 rounded shadow">
            <h3 className="font-semibold text-lg mb-2">{title}</h3>
            <p className="text-gray-600 text-sm">{desc}</p>
          </div>
        ))}
      </section>

      {/* Upload Box */}
      <section className="py-16 px-10 grid md:grid-cols-2 gap-10 items-center">
        <div>
          <h2 className="text-2xl font-bold mb-4">Supported Documents</h2>
          <ul className="space-y-2 text-gray-700">
            <li>✔ Sale Deed</li>
            <li>✔ Registration Records</li>
            <li>✔ Mutation Records</li>
          </ul>
        </div>

        <div className="border-2 border-dashed border-blue-400 p-10 text-center rounded">
          <p className="mb-4 font-semibold">Ready to Verify?</p>
          <p className="text-gray-600 mb-6">
            Upload your document (PDF, JPG, PNG)
          </p>
          <div className="space-x-3">
            <button onClick={() => navigate("/upload")} className="bg-blue-900 text-white px-6 py-3 rounded">
              Start Verification
            </button>
            <button onClick={() => navigate("/chat")} className="bg-green-600 text-white px-6 py-3 rounded">
              🤖 Chat
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-100 text-center py-6 text-sm text-gray-600">
        AI-Based Land Document Verification System · Academic Project
      </footer>
    </div>
  );
}