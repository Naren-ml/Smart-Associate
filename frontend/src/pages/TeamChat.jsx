import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AlertCircle,
  Download,
  FileText,
  MessageSquare,
  Paperclip,
  Search,
  Send,
  ShieldCheck,
  Trash2,
  UserRound,
  X,
} from "lucide-react";
import api, { getApiErrorMessage } from "../services/api";
import { useAuth } from "../context/AuthContext";

const MAX_FILE_BYTES = 10 * 1024 * 1024;
const FILE_ACCEPT = ".bmp,.csv,.doc,.docx,.gif,.jpeg,.jpg,.pdf,.png,.ppt,.pptx,.rtf,.txt,.webp,.xls,.xlsx,.zip";

function initials(name) {
  return (name || "SA").split(/\s+/).slice(0, 2).map((part) => part[0]).join("").toUpperCase();
}

function formatMessageTime(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? ""
    : date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

function TeamChat() {
  const { user, isAdmin } = useAuth();
  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);
  const [mode, setMode] = useState("my");
  const [contacts, setContacts] = useState([]);
  const [selectedContactId, setSelectedContactId] = useState("");
  const [managedUsers, setManagedUsers] = useState([]);
  const [managedEmployeeId, setManagedEmployeeId] = useState("");
  const [managedContacts, setManagedContacts] = useState([]);
  const [managedContactId, setManagedContactId] = useState("");
  const [messages, setMessages] = useState([]);
  const [messagesKey, setMessagesKey] = useState("");
  const [messageBody, setMessageBody] = useState("");
  const [attachment, setAttachment] = useState(null);
  const [search, setSearch] = useState("");
  const [loadingContacts, setLoadingContacts] = useState(true);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const fetchContacts = useCallback(async () => {
    const response = await api.get("/api/chat/users");
    return response.data.users || [];
  }, []);

  const applyContacts = useCallback((nextContacts) => {
    setContacts(nextContacts);
    setSelectedContactId((current) =>
      nextContacts.some((contact) => String(contact.id) === String(current))
        ? current
        : String(nextContacts[0]?.id || ""),
    );
  }, []);

  const loadContacts = useCallback(async () => {
    try {
      applyContacts(await fetchContacts());
      setError("");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setLoadingContacts(false);
    }
  }, [applyContacts, fetchContacts]);

  useEffect(() => {
    let active = true;
    fetchContacts()
      .then((nextContacts) => {
        if (active) {
          applyContacts(nextContacts);
          setError("");
        }
      })
      .catch((requestError) => {
        if (active) setError(getApiErrorMessage(requestError));
      })
      .finally(() => {
        if (active) setLoadingContacts(false);
      });
    return () => {
      active = false;
    };
  }, [applyContacts, fetchContacts]);

  useEffect(() => {
    if (!isAdmin) return;
    let active = true;
    api.get("/api/admin/staff")
      .then((response) => {
        if (!active) return;
        const nextUsers = (response.data.employees || []).filter(
          (person) => person.is_active && person.id !== user?.id,
        );
        setManagedUsers(nextUsers);
        setManagedEmployeeId((current) =>
          nextUsers.some((person) => String(person.id) === String(current))
            ? current
            : String(nextUsers[0]?.id || ""),
        );
      })
      .catch((requestError) => {
        if (active) setError(getApiErrorMessage(requestError));
      });
    return () => {
      active = false;
    };
  }, [isAdmin, user?.id]);

  useEffect(() => {
    if (mode !== "manage" || !managedEmployeeId) return;
    let active = true;
    api.get(`/api/admin/chats/users/${managedEmployeeId}`)
      .then((response) => {
        if (!active) return;
        const nextContacts = response.data.contacts || [];
        setManagedContacts(nextContacts);
        setManagedContactId((current) =>
          nextContacts.some((contact) => String(contact.id) === String(current))
            ? current
            : String(nextContacts[0]?.id || ""),
        );
        setError("");
      })
      .catch((requestError) => {
        if (active) setError(getApiErrorMessage(requestError));
      });
    return () => {
      active = false;
    };
  }, [mode, managedEmployeeId]);

  const selectedContact = useMemo(() => {
    const activeId = mode === "manage" ? managedContactId : selectedContactId;
    const activeContacts = mode === "manage" ? managedContacts : contacts;
    return activeContacts.find((contact) => String(contact.id) === String(activeId)) || null;
  }, [contacts, managedContactId, managedContacts, mode, selectedContactId]);

  const activeContactId = mode === "manage" ? managedContactId : selectedContactId;
  const conversationKey = `${mode}:${mode === "manage" ? managedEmployeeId : user?.id}:${activeContactId}`;
  const visibleMessages = useMemo(
    () => messagesKey === conversationKey ? messages : [],
    [conversationKey, messages, messagesKey],
  );

  const loadMessages = useCallback(async () => {
    const contactId = mode === "manage" ? managedContactId : selectedContactId;
    const requestKey = `${mode}:${mode === "manage" ? managedEmployeeId : user?.id}:${contactId}`;
    if (!contactId) {
      setMessages([]);
      setMessagesKey(requestKey);
      return;
    }
    setLoadingMessages(true);
    try {
      const response = mode === "manage"
        ? await api.get(`/api/admin/chats/${managedEmployeeId}/messages/${contactId}`)
        : await api.get(`/api/chat/${contactId}/messages`);
      setMessages(response.data.messages || []);
      setMessagesKey(requestKey);
      setError("");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
      setMessages([]);
      setMessagesKey(requestKey);
    } finally {
      setLoadingMessages(false);
    }
  }, [managedContactId, managedEmployeeId, mode, selectedContactId, user?.id]);

  useEffect(() => {
    let active = true;
    let requestInFlight = false;
    const refresh = async () => {
      if (!active || requestInFlight) return;
      requestInFlight = true;
      try {
        await loadMessages();
      } finally {
        requestInFlight = false;
      }
    };
    refresh();
    const timer = window.setInterval(refresh, 10_000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [loadMessages]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [visibleMessages]);

  const currentUserId = mode === "manage" ? Number(managedEmployeeId) : user?.id;
  const filteredContacts = (mode === "manage" ? managedContacts : contacts).filter((contact) =>
    `${contact.name} ${contact.role} ${contact.user_id || ""}`.toLowerCase().includes(search.toLowerCase()),
  );

  const selectFile = (event) => {
    const selectedFile = event.target.files?.[0] || null;
    if (selectedFile && selectedFile.size > MAX_FILE_BYTES) {
      setError("Attachments cannot exceed 10 MB.");
      event.target.value = "";
      return;
    }
    setError("");
    setAttachment(selectedFile);
  };

  const sendMessage = async (event) => {
    event.preventDefault();
    if (mode === "manage" || !selectedContactId || sending) return;
    if (!messageBody.trim() && !attachment) {
      setError("Enter a message or attach a file.");
      return;
    }
    const formData = new FormData();
    formData.append("recipient_id", selectedContactId);
    formData.append("body", messageBody.trim());
    if (attachment) formData.append("file", attachment);

    setSending(true);
    setError("");
    setNotice("");
    try {
      await api.post("/api/chat/messages", formData, { timeout: 60_000 });
      setMessageBody("");
      setAttachment(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      await loadMessages();
      await loadContacts();
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setSending(false);
    }
  };

  const downloadAttachment = async (file) => {
    try {
      const response = await api.get(file.url, { responseType: "blob" });
      const objectUrl = URL.createObjectURL(response.data);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = file.file_name;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    }
  };

  const deleteMessage = async (message) => {
    if (!window.confirm("Delete this chat message and its attachment?")) return;
    try {
      await api.delete(`/api/admin/chats/${managedEmployeeId}/messages/${message.id}`);
      setMessages((current) => current.filter((item) => item.id !== message.id));
      setNotice("Message deleted.");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    }
  };

  const clearConversation = async () => {
    if (!selectedContact || !window.confirm(`Delete the conversation between ${managedUsers.find((person) => String(person.id) === String(managedEmployeeId))?.name || "this associate"} and ${selectedContact.name}?`)) return;
    try {
      await api.delete(`/api/admin/chats/${managedEmployeeId}/conversations/${managedContactId}`);
      setMessages([]);
      setMessagesKey(conversationKey);
      setNotice("Conversation deleted.");
      await loadContacts();
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    }
  };

  const managedEmployee = managedUsers.find((person) => String(person.id) === String(managedEmployeeId));

  return (
    <div className="team-chat-page">
      <div className="module-header">
        <div className="module-title">
          <div className="staff-admin-eyebrow"><MessageSquare size={14} /><span>STAFF MESSAGING</span></div>
          <h1>Team Chat</h1>
          <p>Direct staff conversations with file sharing. Admins can review and manage staff chats.</p>
        </div>
        {isAdmin && (
          <div className="chat-mode-switch" role="group" aria-label="Chat mode">
            <button type="button" className={mode === "my" ? "active" : ""} onClick={() => { setMode("my"); setError(""); setNotice(""); }}>
              My chats
            </button>
            <button type="button" className={mode === "manage" ? "active" : ""} onClick={() => { setMode("manage"); setError(""); setNotice(""); }}>
              Manage user chats
            </button>
          </div>
        )}
      </div>

      {error && <div className="staff-admin-alert error" role="alert"><AlertCircle size={16} /><span>{error}</span></div>}
      {notice && <div className="staff-admin-alert success" role="status">{notice}</div>}

      {mode === "manage" && isAdmin && (
        <div className="chat-manage-selector">
          <label className="form-group">
            <span className="form-label">Associate account</span>
            <select className="form-input" value={managedEmployeeId} onChange={(event) => { setManagedEmployeeId(event.target.value); setManagedContactId(""); }}>
              <option value="">Choose an account</option>
              {managedUsers.map((person) => <option key={person.id} value={person.id}>{person.name} · {person.user_id}</option>)}
            </select>
          </label>
          {managedEmployee && <p>Viewing conversations for <strong>{managedEmployee.name}</strong>. This read-only admin view is restricted to Admin accounts.</p>}
        </div>
      )}

      <div className={`chat-app-card${mode === "manage" ? " admin-chat-mode" : ""}`}>
        <aside className="chat-roster-sidebar">
          <div className="chat-roster-header">
            {mode === "manage" && (
              <label className="form-group chat-contact-label">
                <span className="form-label">Conversation with</span>
                <select className="form-input" value={managedContactId} onChange={(event) => setManagedContactId(event.target.value)} disabled={!managedContacts.length}>
                  <option value="">Choose a contact</option>
                  {managedContacts.map((contact) => <option key={contact.id} value={contact.id}>{contact.name} · {contact.user_id}</option>)}
                </select>
              </label>
            )}
            <div className="input-with-icon">
              <Search size={15} className="input-icon-left" />
              <input
                type="search"
                placeholder="Search associates…"
                className="chat-search-input"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            </div>
          </div>
          <div className="chat-roster-list">
            {loadingContacts && mode === "my" && <div className="chat-empty-state">Loading associates…</div>}
            {filteredContacts.map((contact) => {
              const activeId = mode === "manage" ? managedContactId : selectedContactId;
              return (
                <button
                  type="button"
                  key={contact.id}
                  className={`roster-contact-item${String(activeId) === String(contact.id) ? " active" : ""}`}
                  onClick={() => mode === "manage" ? setManagedContactId(String(contact.id)) : setSelectedContactId(String(contact.id))}
                >
                  <div className="contact-avatar">{initials(contact.name)}</div>
                  <div className="contact-details">
                    <div className="contact-details-top"><strong>{contact.name}</strong></div>
                    <span className="chat-contact-role">{contact.role} · {contact.user_id || "No User ID"}</span>
                    <p className="contact-preview-text">{contact.last_message || "No messages yet"}</p>
                  </div>
                </button>
              );
            })}
            {!loadingContacts && !filteredContacts.length && (
              <div className="chat-empty-state">
                {mode === "manage" ? "No other active accounts are available." : "No associates are available to chat yet."}
              </div>
            )}
          </div>
        </aside>

        <main className="chat-window">
          {selectedContact ? (
            <>
              <div className="chat-window-header">
                <div className="chat-recipient-info">
                  <div className="contact-avatar" aria-hidden="true">{initials(selectedContact.name)}</div>
                  <div><h3>{selectedContact.name}</h3><span>{selectedContact.role} · {selectedContact.user_id || "No User ID"}</span></div>
                </div>
                {mode === "manage" && isAdmin && (
                  <button type="button" className="btn btn-secondary btn-sm chat-clear-button" onClick={clearConversation} disabled={!visibleMessages.length}>
                    <Trash2 size={14} /><span>Delete conversation</span>
                  </button>
                )}
              </div>

              {mode === "manage" && (
                <div className="chat-admin-readonly"><ShieldCheck size={14} /> Admin review mode · messages are read-only</div>
              )}

              <div className="chat-messages-container" aria-live="polite">
                {loadingMessages && visibleMessages.length === 0 && <div className="chat-empty-state">Loading messages…</div>}
                {!loadingMessages && visibleMessages.length === 0 && <div className="chat-empty-state">No messages in this conversation yet.</div>}
                {visibleMessages.map((message) => {
                  const own = message.sender_id === currentUserId;
                  return (
                    <article key={message.id} className={`chat-bubble-row${own ? " outgoing" : " incoming"}`}>
                      <span className="chat-message-sender">{own ? (mode === "manage" ? managedEmployee?.name : "You") : message.sender_name}</span>
                      {message.body && <div className="chat-bubble"><p>{message.body}</p></div>}
                      {message.attachment && (
                        <button type="button" className="chat-attachment-link" onClick={() => downloadAttachment(message.attachment)}>
                          {message.attachment.media_type?.startsWith("image/") ? <Paperclip size={15} /> : <FileText size={15} />}
                          <span>{message.attachment.file_name}</span>
                          <Download size={14} />
                        </button>
                      )}
                      <div className="chat-bubble-time">
                        <span>{formatMessageTime(message.created_at)}</span>
                        {mode === "manage" && isAdmin && <button type="button" aria-label="Delete message" onClick={() => deleteMessage(message)}><Trash2 size={13} /></button>}
                      </div>
                    </article>
                  );
                })}
                <div ref={messagesEndRef} />
              </div>

              {mode === "manage" ? (
                <div className="chat-readonly-notice">Admin chat review is read-only. Switch to <strong>My chats</strong> to send a message from your own account.</div>
              ) : (
                <form className="chat-input-toolbar" onSubmit={sendMessage}>
                  <input ref={fileInputRef} className="chat-file-input" type="file" accept={FILE_ACCEPT} onChange={selectFile} />
                  <button type="button" className="btn btn-secondary btn-sm chat-attach-button" title="Attach a file (up to 10 MB)" aria-label="Attach a file" onClick={() => fileInputRef.current?.click()} disabled={!selectedContactId || sending}>
                    <Paperclip size={16} />
                  </button>
                  <div className="chat-composer">
                    {attachment && <div className="chat-selected-file"><Paperclip size={13} /><span>{attachment.name}</span><button type="button" aria-label="Remove attachment" onClick={() => { setAttachment(null); if (fileInputRef.current) fileInputRef.current.value = ""; }}><X size={14} /></button></div>}
                    <input
                      type="text"
                      className="chat-composer-input"
                      placeholder={selectedContact ? `Message ${selectedContact.name}…` : "Select an associate to start"}
                      value={messageBody}
                      maxLength={2000}
                      onChange={(event) => setMessageBody(event.target.value)}
                      disabled={!selectedContactId || sending}
                    />
                  </div>
                  <button type="submit" className="btn btn-primary btn-sm" disabled={!selectedContactId || sending || (!messageBody.trim() && !attachment)}>
                    <span>{sending ? "Sending…" : "Send"}</span><Send size={14} />
                  </button>
                </form>
              )}
            </>
          ) : (
            <div className="chat-empty-state chat-no-selection">
              <UserRound size={28} />
              <strong>{mode === "manage" ? "Choose an associate and conversation" : "Choose an associate to start chatting"}</strong>
              <span>Only active staff accounts are shown.</span>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default TeamChat;
