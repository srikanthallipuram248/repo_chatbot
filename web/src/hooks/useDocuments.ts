import { useCallback, useEffect, useState } from "react";

import {
  deleteDocument as deleteDocumentApi,
  getDocuments,
  uploadDocument as uploadDocumentApi,
} from "../api/documentApi";

import type { DocumentItem } from "../api/documentApi";

export default function useDocuments() {
  /* =======================================================
     STATE
  ======================================================= */

  const [documents, setDocuments] = useState<DocumentItem[]>([]);

  const [selectedDocumentIds, setSelectedDocumentIds] = useState<number[]>([]);

  const [isLoading, setIsLoading] = useState(false);

  const [isUploading, setIsUploading] = useState(false);

  const [uploadProgress, setUploadProgress] = useState(0);

  const [error, setError] = useState<string | null>(null);

  /* =======================================================
     LOAD DOCUMENTS
  ======================================================= */

  const loadDocuments = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      const docs = await getDocuments();

      setDocuments(docs);
    } catch (err) {
      console.error("Load documents error:", err);

      setError("Unable to load documents.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  /* =======================================================
     UPLOAD DOCUMENT
  ======================================================= */

  const uploadDocument = useCallback(
    async (file: File): Promise<number | null> => {
      try {
        setIsUploading(true);
        setUploadProgress(0);
        setError(null);

        const result = await uploadDocumentApi(file, setUploadProgress);

        await loadDocuments();

        setSelectedDocumentIds((current) =>
          current.includes(result.id) ? current : [...current, result.id],
        );

        return result.id;
      } catch (err) {
        console.error("Upload document error:", err);

        setError("Unable to upload document.");

        return null;
      } finally {
        setUploadProgress(0);
        setIsUploading(false);
      }
    },
    [loadDocuments],
  );

  /* =======================================================
     DELETE DOCUMENT
  ======================================================= */

  const deleteDocument = useCallback(
    async (documentId: number): Promise<void> => {
      try {
        setError(null);

        await deleteDocumentApi(documentId);

        setDocuments((current) =>
          current.filter((doc) => doc.id !== documentId),
        );

        setSelectedDocumentIds((current) =>
          current.filter((id) => id !== documentId),
        );
      } catch (err) {
        console.error("Delete document error:", err);

        setError("Unable to delete document.");
      }
    },
    [],
  );

  /* =======================================================
     TOGGLE DOCUMENT
  ======================================================= */

  const toggleDocument = useCallback((documentId: number) => {
    setSelectedDocumentIds((current) =>
      current.includes(documentId)
        ? current.filter((id) => id !== documentId)
        : [...current, documentId],
    );
  }, []);

  /* =======================================================
     SELECT DOCUMENT
  ======================================================= */

  const selectDocument = useCallback((documentId: number) => {
    setSelectedDocumentIds((current) =>
      current.includes(documentId) ? current : [...current, documentId],
    );
  }, []);

  /* =======================================================
     CLEAR SELECTION
  ======================================================= */

  const clearSelectedDocuments = useCallback(() => {
    setSelectedDocumentIds([]);
  }, []);

  /* =======================================================
     INITIAL LOAD
  ======================================================= */

  useEffect(() => {
    void loadDocuments();
  }, [loadDocuments]);

  /* =======================================================
     RETURN
  ======================================================= */

  return {
    documents,
    selectedDocumentIds,
    isLoading,
    isUploading,
    uploadProgress,
    error,
    loadDocuments,
    uploadDocument,
    deleteDocument,
    toggleDocument,
    selectDocument,
    clearSelectedDocuments,
  };
}
