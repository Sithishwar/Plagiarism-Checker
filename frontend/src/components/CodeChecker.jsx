import React, { useState } from 'react';
import axios from 'axios';

// Initial state for the dynamic code array (starts with 2 inputs)
const initialCodes = [
    { id: 1, content: "" },
    { id: 2, content: "" },
];

export default function CodeChecker() {
    // State for dynamic code inputs
    const [codes, setCodes] = useState(initialCodes); 

    // State for file upload and status tracking
    const [selectedFile, setSelectedFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState(""); 
    
    // State for analysis results (separated outputs)
    const [traditionalResults, setTraditionalResults] = useState(null); // Holds {graph_url, details}
    const [aiResults, setAiResults] = useState(null);                   // Holds {details}


    // --- Utility Functions ---

    const clearResults = () => {
        setMessage("");
        setTraditionalResults(null);
        setAiResults(null);
    };

    const addCodeSnippet = () => {
        // Limit to 10 snippets for performance
        if (codes.length >= 10) {
            setMessage("Maximum 10 code snippets allowed for manual entry.");
            return;
        }
        // Generate a unique ID (max ID + 1)
        const newId = codes.length > 0 ? Math.max(...codes.map(c => c.id)) + 1 : 1;
        setCodes([...codes, { id: newId, content: "" }]);
        clearResults();
    };

    const removeCodeSnippet = (idToRemove) => {
        // Must maintain at least two snippets for comparison logic
        if (codes.length <= 2) {
            setMessage("Must have at least two code snippets for comparison.");
            return;
        }
        setCodes(codes.filter(code => code.id !== idToRemove));
        clearResults();
    };

    const handleChange = (id, newContent) => {
        setCodes(codes.map(code => 
            code.id === id ? { ...code, content: newContent } : code
        ));
    };

    // --- Submission for Manual Snippets (/check) ---
    const handleSubmit = async () => {
        // Extract content from the array
        const codeArray = codes.map(c => c.content).filter((c) => c.trim() !== "");
        
        if (codeArray.length < 2) {
            setMessage("Please enter at least two code snippets to compare.");
            return;
        }

        setLoading(true);
        clearResults();

        try {
            // NOTE: The backend needs to handle converting the list back to a dictionary with filenames
            const response = await axios.post("http://localhost:8000/check", {
                codes: codeArray,
                lang: "python",
            });

            if (response.data.traditional_plagiarism && response.data.ai_check) {
                setTraditionalResults(response.data.traditional_plagiarism);
                setAiResults(response.data.ai_check);
                setMessage("Analysis generated successfully!");
            } else {
                setMessage("Analysis structure is incomplete. Check your backend logic for /check.");
            }

        } catch (error) {
            console.error("Error:", error);
            setMessage(error.response?.data?.detail || "Error checking similarity.");
        } finally {
            setLoading(false);
        }
    };

    const handleFileChange = (event) => {
        clearResults(); 
        const file = event.target.files[0];
        if (file && (file.type === "application/zip" || file.type === "application/x-zip-compressed")) {
            setSelectedFile(file);
        } else {
            setSelectedFile(null);
            setMessage("Please select a valid .zip file.");
        }
    };

    // --- Submission for ZIP Upload (/upload-zip) ---
    const handleUpload = async () => {
        if (!selectedFile) {
            setMessage("Please select a .zip file first!");
            return;
        }

        setLoading(true);
        clearResults(); 
        
        const formData = new FormData();
        formData.append('zipfile', selectedFile);

        try {
            const response = await axios.post("http://localhost:8000/upload-zip", formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            
            const data = response.data;
            
            if (data.traditional_plagiarism && data.ai_check) {
                setTraditionalResults(data.traditional_plagiarism);
                setAiResults(data.ai_check);
                setMessage("Analysis generated successfully!");
            } else {
                setMessage("Analysis structure is incomplete. Check backend response format.");
            }
            
        } catch (error) {
            console.error("Error uploading zip file:", error);
            if (error.code === "ERR_NETWORK") {
                 setMessage("Cannot connect to server at http://localhost:8000. Is it running?");
            } else {
                setMessage(error.response?.data?.detail || "File upload failed.");
            }
        } finally {
            setLoading(false); 
        }
    };

    // --- Rendering Logic ---
    return (
        <div className="min-h-screen w-full bg-gradient-to-br from-gray-100 to-blue-50 p-6 lg:p-12 font-sans">
        <div className="w-full max-w-6xl mx-auto bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-3xl font-semibold text-center text-gray-800 mb-8">
                Code Plagiarism Checker (cadodeep)
            </h2>

            <div className="flex flex-col md:flex-row gap-8">
                
                {/* === LEFT COLUMN: INPUTS === */}
                <div className="w-full md:w-1/2 space-y-6">

                    <div>
                        <h3 className="text-lg font-medium text-gray-700 mb-3">
                            Paste Code Snippets ({codes.length} currently)
                        </h3>
                        <div className="grid grid-cols-1 gap-4">
                            {codes.map((code, index) => (
                                <div key={code.id} className="flex gap-2 items-start">
                                    <textarea
                                        name={`code-${code.id}`} 
                                        value={code.content}
                                        onChange={(e) => handleChange(code.id, e.target.value)}
                                        placeholder={`Enter Code ${index + 1}`}
                                        rows="3" 
                                        className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400 font-mono text-sm resize-none"
                                    />
                                    <button
                                        onClick={() => removeCodeSnippet(code.id)}
                                        className="p-2 mt-1 text-red-600 hover:text-red-800 disabled:text-gray-400"
                                        title="Remove snippet"
                                        disabled={codes.length <= 2}
                                    >
                                        🗑️
                                    </button>
                                </div>
                            ))}
                        </div>
                         <button
                            onClick={addCodeSnippet}
                            className="mt-4 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition font-medium"
                        >
                            + Add Another Snippet
                        </button>
                    </div>

                    <div className="flex items-center gap-4">
                        <hr className="flex-grow border-t border-gray-300" />
                        <span className="text-gray-500 font-medium">OR</span>
                        <hr className="flex-grow border-t border-gray-300" />
                    </div>

                    <div>
                        <h3 className="text-lg font-medium text-gray-700 mb-3">Upload a .zip File</h3>
                        <div className="upload-box border-2 border-dashed border-gray-300 rounded-lg p-6 bg-gray-50 text-center">
                            <input 
                                type="file" 
                                id="file-upload"
                                className="hidden"
                                accept=".zip,application/zip,application/x-zip-compressed" 
                                onChange={handleFileChange} 
                            />
                            <label htmlFor="file-upload" className="inline-block px-6 py-3 bg-blue-600 text-white rounded-lg cursor-pointer font-medium hover:bg-blue-700 transition-colors">
                                {selectedFile ? 'File Selected' : 'Choose a .zip File'}
                            </label>
                            {selectedFile && (
                                <div className="file-info mt-3 text-sm text-gray-600">
                                    <strong>Selected:</strong> {selectedFile.name}
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="space-y-4 pt-4">
                        <button 
                            onClick={handleUpload} 
                            className="w-full py-3 bg-green-600 text-white rounded-lg text-base font-semibold hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed" 
                            disabled={!selectedFile || loading} 
                        >
                            {loading ? 'Processing...' : 'Upload ZIP and Check'}
                        </button>

                        <button
                            onClick={handleSubmit}
                            disabled={loading} 
                            className={`w-full py-3 rounded-lg text-white font-medium transition ${
                                loading
                                    ? "bg-blue-300 cursor-not-allowed"
                                    : "bg-blue-600 hover:bg-blue-700"
                            }`}
                        >
                            {loading ? "Processing..." : "Check Snippets"}
                        </button>
                    </div>
                </div>

                {/* === RIGHT COLUMN: OUTPUTS === */}
                <div className="w-full md:w-1/2 flex flex-col border-l-0 md:border-l border-t md:border-t-0 border-gray-200 pt-6 md:pt-0 md:pl-8 space-y-6">
                    
                    {/* Status Message */}
                    { message && ( 
                        <div className="w-full">
                            <h3 className="text-lg font-medium mb-3 text-gray-800">Status</h3>
                            <div className={`p-4 rounded-lg font-medium ${traditionalResults?.graph_url ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                                {message}
                            </div>
                        </div>
                    )}

                    {/* ------------------------------------- */}
                    {/* SECTION 1: TRADITIONAL PLAGIARISM CHECK */}
                    {/* ------------------------------------- */}
                    <div className="w-full border-b pb-4">
                        <h3 className="text-xl font-bold mb-3 text-blue-700">1. Plagiarism Similarity Check</h3>
                        
                        {/* Graph Display */}
                        <div className="w-full">
                            <h4 className="text-lg font-medium mb-2 text-gray-800">Similarity Graph</h4>
                            <div className="w-full min-h-[200px] flex items-center justify-center bg-gray-50 rounded-lg border p-4">
                                {loading ? (
                                    <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-blue-500"></div>
                                ) : traditionalResults?.graph_url ? (
                                    <img
                                        src={`http://localhost:8000${traditionalResults.graph_url}`}
                                        alt="Similarity Heatmap"
                                        className="max-w-full rounded-lg border shadow-md"
                                    />
                                ) : (
                                    <p className="text-gray-500 italic text-sm text-center px-4">
                                        Similarity graph will appear here.
                                    </p>
                                )}
                            </div>
                        </div>

                        {/* Match Details */}
                        {traditionalResults?.details?.length > 0 && (
                            <div className="mt-4">
                                <h4 className="text-lg font-medium mb-2 text-gray-800">Top Matches Per File</h4>
                                <div className="space-y-2 max-h-[200px] overflow-y-auto p-2 border rounded-lg bg-gray-100">
                                    {traditionalResults.details.map((result, index) => (
                                        <div key={index} className="p-2 border-b border-gray-300 last:border-b-0">
                                            <p className="font-semibold text-gray-700">📄 {result.file_name}:</p>
                                            <ul className="list-disc list-inside text-sm text-gray-600 ml-4">
                                                {result.top_matches.map((match, matchIndex) => (
                                                    <li key={matchIndex}>
                                                        {match.match_file}: <span className="font-semibold">{Math.round(match.similarity * 100)}%</span> similarity
                                                    </li>
                                                ))}
                                            </ul>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>

                    {/* ------------------------------------- */}
                    {/* SECTION 2: AI CODE CHECK */}
                    {/* ------------------------------------- */}
                    {aiResults?.details?.length > 0 && (
                        <div className="w-full">
                            <h3 className="text-xl font-bold mb-3 text-blue-700">2. AI Code Detection</h3>
                            <div className="space-y-3 max-h-[300px] overflow-y-auto p-3 border rounded-lg bg-white shadow">
                                {aiResults.details.map((result, index) => (
                                    <div key={index} className="p-3 border border-gray-200 rounded-lg">
                                        <p className="font-semibold text-gray-800 mb-1">📄 {result.file_name}</p>
                                        <p className={`font-bold ${result.is_ai_generated ? 'text-red-600' : 'text-green-600'}`}>
                                            🤖 Status: {result.is_ai_generated ? 'LIKELY AI GENERATED' : 'Human-Written'}
                                        </p>
                                        <p className="text-sm text-gray-600">Likelihood Score: {result.ai_likelihood_score}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
        </div>
    );
}