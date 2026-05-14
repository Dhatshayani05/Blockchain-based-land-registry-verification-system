import { useState } from "react";
import axios from "axios";

function UploadPage() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const submitDoc = async () => {
    if (!file) {
      alert("Please select a document");
      return;
    }

    const formData = new FormData();
    formData.append("documents", file);

    setLoading(true);
    setResult(null);

    try {
      const res = await axios.post(
        "http://127.0.0.1:5050/verify-and-register",
        formData,
        { timeout: 300000 } // 2 min timeout for large PDFs
      );
      setResult({ ...res.data, _httpStatus: res.status });
    } catch (err) {
      if (err.response) {
        // Server responded with error status
        setResult({ ...err.response.data, _httpStatus: err.response.status });
      } else if (err.code === "ECONNABORTED") {
        setResult({ status: "ERROR", reason: "Request timed out — PDF may be too large or server is slow" });
      } else {
        setResult({ status: "ERROR", reason: "Could not connect to backend. Is Flask running?" });
      }
    }

    setLoading(false);
  };

  const getStatusStyle = (status) => {
    switch (status) {
      case "REGISTERED":
        return { bg: "bg-green-50", border: "border-green-400", text: "text-green-700", icon: "✅" };
      case "ALREADY REGISTERED":
        return { bg: "bg-yellow-50", border: "border-yellow-400", text: "text-yellow-700", icon: "⚠️" };
      case "REJECTED":
        return { bg: "bg-red-50", border: "border-red-400", text: "text-red-700", icon: "❌" };
      case "ERROR":
        return { bg: "bg-orange-50", border: "border-orange-400", text: "text-orange-700", icon: "⚠️" };
      default:
        return { bg: "bg-gray-50", border: "border-gray-300", text: "text-gray-700", icon: "ℹ️" };
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
      <div className="bg-white shadow-lg rounded-xl w-full max-w-xl p-8">

        <h2 className="text-2xl font-bold text-center mb-2">
          Upload Your Document
        </h2>
        <p className="text-gray-500 text-center mb-6">
          Upload a land or property document for AI-powered verification
        </p>

        {/* Upload Box */}
        <div className="border-2 border-dashed rounded-lg p-6 text-center mb-4">
          <input
            type="file"
            accept=".pdf,.jpg,.png"
            onChange={(e) => setFile(e.target.files[0])}
            className="mx-auto"
          />
          <p className="text-sm text-gray-500 mt-2">
            Supported formats: PDF, JPG, PNG (Max 10MB)
          </p>
        </div>

        {/* Guidelines */}
        <div className="bg-gray-100 p-4 rounded-lg text-sm text-gray-600 mb-4">
          <ul className="list-disc list-inside space-y-1">
            <li>Ensure document is clearly scanned</li>
            <li>All text should be readable</li>
            <li>Include all pages</li>
            <li>Avoid password-protected files</li>
          </ul>
        </div>

        {/* Button */}
        <button
          onClick={submitDoc}
          disabled={loading}
          className="w-full bg-blue-700 text-white py-3 rounded-lg font-semibold disabled:opacity-60"
        >
          {loading ? "Verifying..." : "Verify Document"}
        </button>

        {/* Result */}
        {result && (() => {
          const style = getStatusStyle(result.status);
          return (
            <div className={`mt-6 border-2 ${style.border} ${style.bg} rounded-lg p-5`}>

              {/* Status Header */}
              <div className={`text-xl font-bold ${style.text} mb-3`}>
                {style.icon} {result.status}
              </div>

              {/* Main message */}
              {result.message && (
                <p className="text-gray-700 mb-2">{result.message}</p>
              )}
              {result.reason && (
                <p className="text-gray-700 mb-2">{result.reason}</p>
              )}

              {/* Hash */}
              {result.hash && (
                <div className="mt-3">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Document Hash</p>
                  <p className="text-xs font-mono break-all text-gray-600">{result.hash}</p>
                </div>
              )}

              {/* IPFS */}
              {result.ipfs_cid && (
                <div className="mt-3">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">IPFS CID</p>
                  <a
                    href={result.ipfs_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs font-mono text-blue-600 hover:underline break-all"
                  >
                    {result.ipfs_cid}
                  </a>
                </div>
              )}

              {/* Extracted Parameters */}
              {result.extracted_parameters && Object.keys(result.extracted_parameters).length > 0 && (
                <div className="mt-3">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Extracted Parameters</p>
                  {Object.entries(result.extracted_parameters).map(([k, v]) => (
                    <p key={k} className="text-sm text-gray-700">
                      <span className="font-medium capitalize">{k.replace("_", " ")}:</span> {v}
                    </p>
                  ))}
                </div>
              )}

              {/* AI Result summary */}
              {result.ai_result && (
                <div className="mt-3">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">AI Analysis</p>
                  {result.ai_result.confidence && (
                    <p className="text-sm text-gray-700">
                      Confidence: {(result.ai_result.confidence * 100).toFixed(0)}%
                    </p>
                  )}
                  {result.ai_result.reason && (
                    <p className="text-sm text-red-600 mt-1">{result.ai_result.reason}</p>
                  )}
                </div>
              )}

              {/* Error detail */}
              {result.detail && (
                <div className="mt-3">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Error Detail</p>
                  <p className="text-xs text-red-600 font-mono">{result.detail}</p>
                </div>
              )}

            </div>
          );
        })()}

      </div>
    </div>
  );
}

export default UploadPage;