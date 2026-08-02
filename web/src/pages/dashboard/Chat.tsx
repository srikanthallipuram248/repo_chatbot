import { useCallback } from "react";

import ChatSidebar from "../../components/chat/ChatSidebar";
import ChatWindow from "../../components/chat/ChatWindow";

import useChat from "../../hooks/useChat";

export default function Chat() {
  const {
    /* Conversations */
    sessions,
    activeSessionId,

    /* Messages */
    messages,

    selectedRepositoryDashboard,

    openRepositoryDashboard,

    closeRepositoryDashboard,

    /* Attachments */
    attachments,

    /* Stream */
    streamStatus,

    /* Loading */
    isLoadingSessions,
    isLoadingMessages,
    isSending,

    /* Error */
    error,

    /* Conversation actions */
    startNewChat,
    selectSession,
    deleteSession,
    renameSession,

    /* Attachment actions */
    uploadAttachment,
    removeAttachment,

    /* Web Search */
    webSearchEnabled,
    setWebSearchEnabled,

    /* Chat */
    sendMessage,
    stopStreaming,
  } = useChat();

  const handleSendMessage = useCallback(
    async (
      text: string,
      options?: {
        webSearch?: boolean;
      }
    ) => {
      await sendMessage(text, options);
    },
    [sendMessage]
  );
  const handleUploadAttachment = useCallback(
    async (file: File) => {
      await uploadAttachment(file);
    },
    [uploadAttachment]
  );

  const handleRemoveAttachment = useCallback(
    (localId: string) => {
      removeAttachment(localId);
    },
    [removeAttachment]
  );

  const handleSelectConversation = useCallback(
    async (conversationId: string) => {
      await selectSession(conversationId);
    },
    [selectSession]
  );

  const handleDeleteConversation = useCallback(
    async (conversationId: string) => {
      await deleteSession(conversationId);
    },
    [deleteSession]
  );

  const handleRenameConversation = useCallback(
    async (
      conversationId: string,
      title: string,
    ) => {
      await renameSession(
        conversationId,
        title,
      );
    },
    [renameSession]
  );

  return (
    <div className="flex h-[calc(100vh-150px)] overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">

      <ChatSidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        isLoading={isLoadingSessions}
        onNewChat={startNewChat}
        onSelectSession={handleSelectConversation}
        onDeleteSession={handleDeleteConversation}
        onRenameSession={handleRenameConversation}
      />

      <ChatWindow
          messages={messages}
          attachments={attachments}
          streamStatus={streamStatus}
          isLoadingMessages={isLoadingMessages}
          isSending={isSending}
          error={error}

          selectedRepositoryDashboard={
              selectedRepositoryDashboard
          }

          onOpenRepositoryDashboard={
              openRepositoryDashboard
          }

          onCloseRepositoryDashboard={
              closeRepositoryDashboard
          }

          webSearchEnabled={webSearchEnabled}
          onWebSearchChange={setWebSearchEnabled}

          onSend={handleSendMessage}
          onUploadAttachment={handleUploadAttachment}
          onRemoveAttachment={handleRemoveAttachment}
          onStop={stopStreaming}
      />

    </div>
  );
}