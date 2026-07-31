import {
  useMemo,
  useState,
} from "react";

import {
  CalendarDays,
  Clock3,
  LoaderCircle,
  MessageSquare,
  MoreHorizontal,
  Pencil,
  Plus,
  Search,
  Trash2,
} from "lucide-react";

import type {
  Conversation,
} from "../../types/chat.types";


/* =========================================================
   PROPS
========================================================= */

interface ChatSidebarProps {
  sessions: Conversation[];

  activeSessionId: string | null;

  isLoading: boolean;

  onNewChat: () => void;

  onSelectSession: (
    sessionId: string
  ) => Promise<void>;

  onDeleteSession: (
    sessionId: string
  ) => Promise<void>;

  onRenameSession: (
    sessionId: string,
    title: string
  ) => Promise<void>;
}


/* =========================================================
   SESSION GROUP
========================================================= */

interface SessionGroup {
  title: string;

  type:
    | "today"
    | "yesterday"
    | "week"
    | "older";

  sessions: Conversation[];
}


/* =========================================================
   DATE HELPERS
========================================================= */

const startOfDay = (
  date: Date
): Date => {
  const result = new Date(date);

  result.setHours(0, 0, 0, 0);

  return result;
};


const getSessionDate = (
  session: Conversation
): Date => {
  const value =
    session.updated_at ??
    session.created_at;

  return new Date(value);
};


const groupSessions = (
  sessions: Conversation[]
): SessionGroup[] => {
  const now = startOfDay(
    new Date()
  );

  const yesterday = new Date(now);

  yesterday.setDate(
    yesterday.getDate() - 1
  );

  const sevenDaysAgo = new Date(now);

  sevenDaysAgo.setDate(
    sevenDaysAgo.getDate() - 7
  );


  const todaySessions: Conversation[] = [];

  const yesterdaySessions: Conversation[] = [];

  const weekSessions: Conversation[] = [];

  const olderSessions: Conversation[] = [];


  const sortedSessions = [
    ...sessions,
  ].sort((first, second) => {
    return (
      getSessionDate(second).getTime() -
      getSessionDate(first).getTime()
    );
  });


  for (const session of sortedSessions) {
    const sessionDate =
      getSessionDate(session);


    if (
      Number.isNaN(
        sessionDate.getTime()
      )
    ) {
      olderSessions.push(session);

      continue;
    }


    if (sessionDate >= now) {
      todaySessions.push(session);

      continue;
    }


    if (sessionDate >= yesterday) {
      yesterdaySessions.push(session);

      continue;
    }


    if (sessionDate >= sevenDaysAgo) {
      weekSessions.push(session);

      continue;
    }


    olderSessions.push(session);
  }


  return [
    {
      title: "Today",
      type: "today",
      sessions: todaySessions,
    },
    {
      title: "Yesterday",
      type: "yesterday",
      sessions: yesterdaySessions,
    },
    {
      title: "Last 7 Days",
      type: "week",
      sessions: weekSessions,
    },
    {
      title: "Older",
      type: "older",
      sessions: olderSessions,
    },
  ].filter(
    (group) =>
      group.sessions.length > 0
  ) as SessionGroup[];
};


/* =========================================================
   CHAT SIDEBAR
========================================================= */

export default function ChatSidebar({
  sessions,
  activeSessionId,
  isLoading,
  onNewChat,
  onSelectSession,
  onDeleteSession,
  onRenameSession,
}: ChatSidebarProps) {
  const [
    searchQuery,
    setSearchQuery,
  ] = useState("");

  const [
    openMenuSessionId,
    setOpenMenuSessionId,
  ] = useState<string | null>(null);

  const [
    editingSessionId,
    setEditingSessionId,
  ] = useState<string | null>(null);

  const [
    editingTitle,
    setEditingTitle,
  ] = useState("");


  /* =======================================================
     FILTER SESSIONS
  ======================================================= */

  const filteredSessions = useMemo(() => {
    const query = searchQuery
      .trim()
      .toLowerCase();


    if (!query) {
      return sessions;
    }


    return sessions.filter(
      (session) =>
        (
          session.title ||
          "New Chat"
        )
          .toLowerCase()
          .includes(query)
    );
  }, [
    searchQuery,
    sessions,
  ]);


  /* =======================================================
     GROUP SESSIONS
  ======================================================= */

  const sessionGroups = useMemo(
    () =>
      groupSessions(
        filteredSessions
      ),
    [filteredSessions]
  );


  /* =======================================================
     SELECT SESSION
  ======================================================= */

  const handleSelectSession = async (
    sessionId: string
  ): Promise<void> => {
    if (
      editingSessionId === sessionId
    ) {
      return;
    }


    setOpenMenuSessionId(null);


    await onSelectSession(sessionId);
  };


  /* =======================================================
     START RENAME
  ======================================================= */

  const handleStartRename = (
    session: Conversation
  ): void => {
    setOpenMenuSessionId(null);


    setEditingSessionId(
      session.id
    );


    setEditingTitle(
      session.title ||
      "New Chat"
    );
  };


  /* =======================================================
     SAVE RENAME
  ======================================================= */

  const handleSaveRename = async (
    sessionId: string
  ): Promise<void> => {
    const title =
      editingTitle.trim();


    if (!title) {
      setEditingSessionId(null);

      setEditingTitle("");

      return;
    }


    await onRenameSession(
      sessionId,
      title
    );


    setEditingSessionId(null);

    setEditingTitle("");
  };


  /* =======================================================
     DELETE SESSION
  ======================================================= */

  const handleDeleteSession = async (
    sessionId: string
  ): Promise<void> => {
    setOpenMenuSessionId(null);


    await onDeleteSession(sessionId);
  };


  /* =======================================================
     RENDER
  ======================================================= */

  return (
    <aside className="flex h-full w-[320px] shrink-0 flex-col border-r border-slate-200 bg-white">

      {/* ===================================================
          HEADER
      =================================================== */}

      <div className="border-b border-slate-200 p-5">

        <button
          type="button"
          onClick={onNewChat}
          className="
            flex
            w-full
            items-center
            justify-center
            gap-2
            rounded-2xl
            bg-violet-600
            py-3
            font-semibold
            text-white
            transition
            hover:bg-violet-700
            focus:outline-none
            focus:ring-2
            focus:ring-violet-500
            focus:ring-offset-2
          "
        >
          <Plus size={18} />

          New Chat
        </button>


        {/* Search */}

        <div className="relative mt-5">

          <Search
            size={18}
            className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
          />

          <input
            value={searchQuery}
            onChange={(event) =>
              setSearchQuery(
                event.target.value
              )
            }
            placeholder="Search conversations..."
            className="
              w-full
              rounded-xl
              border
              border-slate-200
              bg-slate-50
              py-3
              pl-11
              pr-4
              outline-none
              transition
              focus:border-violet-500
              focus:bg-white
              focus:ring-2
              focus:ring-violet-100
            "
          />

        </div>

      </div>


      {/* ===================================================
          CONVERSATION LIST
      =================================================== */}

      <div className="flex-1 overflow-y-auto px-4 py-5">

        {/* Loading */}

        {isLoading && (
          <div className="flex items-center justify-center gap-2 py-10 text-sm text-slate-500">

            <LoaderCircle
              size={18}
              className="animate-spin"
            />

            Loading conversations...

          </div>
        )}


        {/* Empty */}

        {!isLoading &&
          sessionGroups.length === 0 && (
            <div className="px-4 py-10 text-center">

              <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100">

                <MessageSquare
                  size={20}
                  className="text-slate-400"
                />

              </div>


              <p className="mt-4 text-sm font-medium text-slate-700">

                {searchQuery.trim()
                  ? "No conversations found"
                  : "No conversations yet"}

              </p>


              <p className="mt-1 text-xs leading-5 text-slate-400">

                {searchQuery.trim()
                  ? "Try a different search."
                  : "Start a new chat to create your first conversation."}

              </p>

            </div>
          )}


        {/* Session Groups */}

        {!isLoading &&
          sessionGroups.map(
            (group) => (
              <ChatSection
                key={group.type}
                title={group.title}
                type={group.type}
                sessions={group.sessions}
                activeSessionId={
                  activeSessionId
                }
                openMenuSessionId={
                  openMenuSessionId
                }
                editingSessionId={
                  editingSessionId
                }
                editingTitle={
                  editingTitle
                }
                onEditingTitleChange={
                  setEditingTitle
                }
                onSelectSession={
                  handleSelectSession
                }
                onToggleMenu={
                  setOpenMenuSessionId
                }
                onStartRename={
                  handleStartRename
                }
                onSaveRename={
                  handleSaveRename
                }
                onCancelRename={() => {
                  setEditingSessionId(null);

                  setEditingTitle("");
                }}
                onDeleteSession={
                  handleDeleteSession
                }
              />
            )
          )}

      </div>

    </aside>
  );
}


/* =========================================================
   CHAT SECTION PROPS
========================================================= */

interface ChatSectionProps {
  title: string;

  type: SessionGroup["type"];

  sessions: Conversation[];

  activeSessionId: string | null;

  openMenuSessionId: string | null;

  editingSessionId: string | null;

  editingTitle: string;

  onEditingTitleChange: (
    title: string
  ) => void;

  onSelectSession: (
    sessionId: string
  ) => Promise<void>;

  onToggleMenu: (
    sessionId: string | null
  ) => void;

  onStartRename: (
    session: Conversation
  ) => void;

  onSaveRename: (
    sessionId: string
  ) => Promise<void>;

  onCancelRename: () => void;

  onDeleteSession: (
    sessionId: string
  ) => Promise<void>;
}


/* =========================================================
   CHAT SECTION
========================================================= */

function ChatSection({
  title,
  type,
  sessions,
  activeSessionId,
  openMenuSessionId,
  editingSessionId,
  editingTitle,
  onEditingTitleChange,
  onSelectSession,
  onToggleMenu,
  onStartRename,
  onSaveRename,
  onCancelRename,
  onDeleteSession,
}: ChatSectionProps) {
  const icon =
    type === "today" ? (
      <Clock3 size={16} />
    ) : (
      <CalendarDays size={16} />
    );


  return (
    <div className="mb-8">

      {/* Section Header */}

      <div className="mb-3 flex items-center gap-2 px-2 text-xs font-semibold uppercase tracking-wider text-slate-400">

        {icon}

        {title}

      </div>


      {/* Sessions */}

      <div className="space-y-1">

        {sessions.map((session) => {
          const sessionId =
            session.id;

          const active =
            sessionId ===
            activeSessionId;

          const menuOpen =
            sessionId ===
            openMenuSessionId;

          const editing =
            sessionId ===
            editingSessionId;


          return (
            <div
              key={sessionId}
              className="relative"
            >

              {/* ===========================================
                  SESSION ROW

                  IMPORTANT:
                  This is a DIV, not a BUTTON.

                  The session button and options button are
                  siblings. This prevents nested buttons.
              =========================================== */}

              <div
                className={`
                  group
                  flex
                  w-full
                  items-center
                  justify-between
                  rounded-xl
                  transition

                  ${
                    active
                      ? "bg-violet-50 text-violet-700"
                      : "text-slate-700 hover:bg-slate-100"
                  }
                `}
              >

                {/* =========================================
                    SESSION SELECT BUTTON
                ========================================= */}

                <button
                  type="button"
                  onClick={() =>
                    void onSelectSession(
                      sessionId
                    )
                  }
                  disabled={editing}
                  className="
                    flex
                    min-w-0
                    flex-1
                    items-center
                    gap-3
                    rounded-l-xl
                    px-3
                    py-3
                    text-left
                    outline-none
                    focus-visible:ring-2
                    focus-visible:ring-inset
                    focus-visible:ring-violet-500
                    disabled:cursor-default
                  "
                >

                  <MessageSquare
                    size={18}
                    className={
                      active
                        ? "shrink-0 text-violet-600"
                        : "shrink-0 text-slate-500"
                    }
                  />


                  {/* Rename Input */}

                  {editing ? (
                    <input
                      autoFocus
                      value={editingTitle}
                      onChange={(event) =>
                        onEditingTitleChange(
                          event.target.value
                        )
                      }
                      onClick={(event) =>
                        event.stopPropagation()
                      }
                      onKeyDown={(event) => {
                        event.stopPropagation();


                        if (
                          event.key === "Enter"
                        ) {
                          event.preventDefault();

                          void onSaveRename(
                            sessionId
                          );
                        }


                        if (
                          event.key === "Escape"
                        ) {
                          event.preventDefault();

                          onCancelRename();
                        }
                      }}
                      onBlur={() =>
                        void onSaveRename(
                          sessionId
                        )
                      }
                      className="
                        min-w-0
                        flex-1
                        rounded-lg
                        border
                        border-violet-300
                        bg-white
                        px-2
                        py-1
                        text-sm
                        text-slate-800
                        outline-none
                        ring-2
                        ring-violet-100
                      "
                    />
                  ) : (
                    <span className="truncate text-sm">

                      { session.title } 

                    </span>
                  )}

                </button>


                {/* =========================================
                    MORE MENU BUTTON
                ========================================= */}

                {!editing && (
                  <button
                    type="button"
                    aria-label="Conversation options"
                    aria-expanded={menuOpen}
                    title="Conversation options"
                    onClick={() => {
                      onToggleMenu(
                        menuOpen
                          ? null
                          : sessionId
                      );
                    }}
                    className={`
                      mr-2
                      shrink-0
                      rounded-lg
                      p-2
                      text-slate-500
                      transition
                      hover:bg-white
                      hover:text-slate-800
                      focus:outline-none
                      focus-visible:ring-2
                      focus-visible:ring-violet-500

                      ${
                        menuOpen
                          ? "opacity-100"
                          : "opacity-0 group-hover:opacity-100 focus:opacity-100"
                      }
                    `}
                  >
                    <MoreHorizontal
                      size={16}
                    />
                  </button>
                )}

              </div>


              {/* ===========================================
                  SESSION MENU
              =========================================== */}

              {menuOpen && !editing && (
                <div
                  role="menu"
                  className="
                    absolute
                    right-2
                    top-11
                    z-30
                    w-36
                    rounded-xl
                    border
                    border-slate-200
                    bg-white
                    p-1.5
                    shadow-lg
                  "
                >

                  {/* Rename */}

                  <button
                    type="button"
                    role="menuitem"
                    onClick={() =>
                      onStartRename(session)
                    }
                    className="
                      flex
                      w-full
                      items-center
                      gap-2
                      rounded-lg
                      px-3
                      py-2
                      text-left
                      text-sm
                      text-slate-700
                      transition
                      hover:bg-slate-100
                      focus:outline-none
                      focus-visible:ring-2
                      focus-visible:ring-violet-500
                    "
                  >
                    <Pencil size={15} />

                    Rename
                  </button>


                  {/* Delete */}

                  <button
                    type="button"
                    role="menuitem"
                    onClick={() =>
                      void onDeleteSession(
                        sessionId
                      )
                    }
                    className="
                      flex
                      w-full
                      items-center
                      gap-2
                      rounded-lg
                      px-3
                      py-2
                      text-left
                      text-sm
                      text-red-600
                      transition
                      hover:bg-red-50
                      focus:outline-none
                      focus-visible:ring-2
                      focus-visible:ring-red-500
                    "
                  >
                    <Trash2 size={15} />

                    Delete
                  </button>

                </div>
              )}

            </div>
          );
        })}

      </div>

    </div>
  );
}