export const API_URL = "http://localhost:8000";

export async function fetchDocuments() {
  const res = await fetch(`${API_URL}/documents`);
  return res.json();
}

export async function uploadDocument(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_URL}/documents/upload`, {
    method: "POST",
    body: formData,
  });
  return res.json();
}

export async function fetchSegments(docId: string) {
  const res = await fetch(`${API_URL}/documents/${docId}/segments`);
  return res.json();
}

export async function updateTranslation(segmentId: string, text: string) {
  const res = await fetch(`${API_URL}/segments/${segmentId}/translation`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ final_en_text: text }),
  });
  return res.json();
}

export async function approveSegment(segmentId: string) {
  const res = await fetch(`${API_URL}/segments/${segmentId}/approve`, {
    method: "POST",
  });
  return res.json();
}
