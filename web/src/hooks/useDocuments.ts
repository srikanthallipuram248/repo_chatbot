import {
  useCallback,
  useEffect,
  useState,
} from "react";

import {
  deleteDocument as deleteDocumentApi,
  getDocuments,
  uploadDocument as uploadDocumentApi,
} from "../api/documentApi";

import type {
  DocumentItem,
} from "../api/documentApi";


export default function useDocuments() {
  /* =======================================================
     STATE
  ======================================================= */

  const [
    documents,
    setDocuments,
  ] = useState<DocumentItem[]>([]);

  const [
    selectedDocumentIds,
    setSelectedDocumentIds,
  ] = useState<number[]>([]);

  const [
    isLoading,
    setIsLoading,
  ] = useState<boolean>(false);

  const [
    isUploading,
    setIsUploading,
  ] = useState<boolean>(false);

  const [
    uploadProgress,
    setUploadProgress,
  ] = useState<number>(0);

  const [
    error,
    setError,
  ] = useState<string | null>(null);


  /* =======================================================
     LOAD DOCUMENTS
  ======================================================= */

  const loadDocuments = useCallback(
    async (): Promise<void> => {
      try {
        setIsLoading(true);

        setError(null);

        const data = await getDocuments();

        setDocuments(data);
      } catch (err) {
        console.error(
          "Load documents error:",
          err
        );

        setError(
          "Unable to load documents."
        );
      } finally {
        setIsLoading(false);
      }
    },
    []
  );


  /* =======================================================
     UPLOAD DOCUMENT
  ======================================================= */

  const uploadDocument = useCallback(
    async (
      file: File
    ): Promise<number | null> => {
      try {
        setIsUploading(true);

        setUploadProgress(0);

        setError(null);

        const result = await uploadDocumentApi(
          file,
          setUploadProgress
        );

        await loadDocuments();

        if (result.document_id) {
          setSelectedDocumentIds(
            (current) => {
              if (
                current.includes(
                  result.document_id!
                )
              ) {
                return current;
              }

              return [
                ...current,
                result.document_id!,
              ];
            }
          );

          return result.document_id;
        }

        return null;
      } catch (err) {
        console.error(
          "Upload document error:",
          err
        );

        setError(
          "Unable to upload document."
        );

        return null;
      } finally {
        setIsUploading(false);

        setUploadProgress(0);
      }
    },
    [loadDocuments]
  );


  /* =======================================================
     DELETE DOCUMENT
  ======================================================= */

  const deleteDocument = useCallback(
    async (
      documentId: number
    ): Promise<void> => {
      try {
        setError(null);

        await deleteDocumentApi(
          documentId
        );

        setDocuments(
          (current) =>
            current.filter(
              (document) =>
                document.id !== documentId
            )
        );

        setSelectedDocumentIds(
          (current) =>
            current.filter(
              (id) => id !== documentId
            )
        );
      } catch (err) {
        console.error(
          "Delete document error:",
          err
        );

        setError(
          "Unable to delete document."
        );
      }
    },
    []
  );


  /* =======================================================
     TOGGLE DOCUMENT
  ======================================================= */

  const toggleDocument = useCallback(
    (
      documentId: number
    ): void => {
      setSelectedDocumentIds(
        (current) => {
          if (
            current.includes(
              documentId
            )
          ) {
            return current.filter(
              (id) =>
                id !== documentId
            );
          }

          return [
            ...current,
            documentId,
          ];
        }
      );
    },
    []
  );


  /* =======================================================
     CLEAR SELECTION
  ======================================================= */

  const clearSelectedDocuments = useCallback(
    (): void => {
      setSelectedDocumentIds([]);
    },
    []
  );


  /* =======================================================
     SELECT DOCUMENT
  ======================================================= */

  const selectDocument = useCallback(
    (
      documentId: number
    ): void => {
      setSelectedDocumentIds(
        (current) => {
          if (
            current.includes(
              documentId
            )
          ) {
            return current;
          }

          return [
            ...current,
            documentId,
          ];
        }
      );
    },
    []
  );


  /* =======================================================
     INITIAL LOAD
  ======================================================= */

  useEffect(
    () => {
      void loadDocuments();
    },
    [loadDocuments]
  );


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