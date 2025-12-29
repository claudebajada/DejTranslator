"use client";
import { useEffect, useState } from "react";
import { fetchDocuments, uploadDocument } from "@/lib/api";
import Link from "next/link";

export default function Home() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadDocs();
    const interval = setInterval(loadDocs, 5000); // Poll for status updates
    return () => clearInterval(interval);
  }, []);

  async function loadDocs() {
    const docs = await fetchDocuments();
    setDocuments(docs);
  }

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    if (!e.target.files?.[0]) return;
    setUploading(true);
    await uploadDocument(e.target.files[0]);
    await loadDocs();
    setUploading(false);
  }

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">Translation Pipeline</h1>

      <div className="mb-8 p-4 border rounded bg-gray-50">
        <h2 className="text-lg font-semibold mb-2">Upload PDF</h2>
        <input
          type="file"
          accept=".pdf"
          onChange={handleUpload}
          disabled={uploading}
          className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
        />
        {uploading && <p className="text-sm text-blue-600 mt-2">Uploading...</p>}
      </div>

      <div className="grid gap-4">
        {documents.map((doc) => (
          <Link key={doc.id} href={`/documents/${doc.id}`} className="block p-4 border rounded hover:shadow transition-shadow bg-white">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="font-semibold">{doc.filename}</h3>
                <p className="text-sm text-gray-500">{doc.created_at}</p>
              </div>
              <span className={`px-2 py-1 rounded text-xs font-bold ${
                doc.status === 'ready' ? 'bg-green-100 text-green-800' :
                doc.status === 'error' ? 'bg-red-100 text-red-800' :
                'bg-yellow-100 text-yellow-800'
              }`}>
                {doc.status.toUpperCase()}
              </span>
            </div>
          </Link>
        ))}
        {documents.length === 0 && <p className="text-gray-500">No documents found.</p>}
      </div>
    </div>
  );
}
