
import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  GitFork,
  Database,
  BrainCircuit,
  Search,
  Send,
  RefreshCw,
  FileCode2,
  GitBranch,
  CheckCircle2,
  AlertCircle,
  Bot,
  User,
  Sparkles,
  ExternalLink,
  Code2,
  Layers3,
  MessageSquare,
  LoaderCircle,
  Star,
  CalendarClock,
  FolderGit2,
} from "lucide-react";

import "./App.css";

const API_URL = "http://localhost:8000";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [repository, setRepository] = useState("");
  const [repositories, setRepositories] = useState([]);
  const [loadingRepositories, setLoadingRepositories] = useState(true);
  const [repositoryError, setRepositoryError] = useState("");

  const [syncing, setSyncing] = useState(false);
  const [syncResult, setSyncResult] = useState(null);
  const [syncError, setSyncError] = useState("");

  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [messages, setMessages] = useState([]);

  const selectedRepository = repositories.find(
    (item) => item.full_name === repository
  );

  const extractRepositoryName = (url) => {
    try {
      const parsed = new URL(url);

      if (parsed.hostname.toLowerCase() !== "github.com") {
        return null;
      }

      const parts = parsed.pathname.split("/").filter(Boolean);

      if (parts.length < 2) return null;

      return `${parts[0]}/${parts[1].replace(/\.git$/, "")}`;
    } catch {
      return null;
    }
  };

  const loadRepositories = async () => {
    setLoadingRepositories(true);
    setRepositoryError("");

    try {
      const response = await fetch(`${API_URL}/repositories`);
      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to load repositories."
        );
      }

      setRepositories(result.repositories || []);
    } catch (error) {
      setRepositoryError(
        error.message === "Failed to fetch"
          ? "Cannot connect to RepoMind API. Make sure FastAPI is running."
          : error.message
      );
    } finally {
      setLoadingRepositories(false);
    }
  };

  useEffect(() => {
    loadRepositories();
  }, []);

  const selectRepository = (repo) => {
    setRepository(repo.full_name);
    setRepoUrl(repo.url);
    setMessages([]);
    setQuestion("");
    setSyncResult(null);
    setSyncError("");
  };

  const synchronizeRepository = async () => {
    const repoName = extractRepositoryName(repoUrl);

    if (!repoName) {
      setSyncError("Enter a valid GitHub repository URL.");
      return;
    }

    setSyncing(true);
    setSyncError("");
    setSyncResult(null);
    setMessages([]);
    setRepository("");

    try {
      const response = await fetch(`${API_URL}/repositories/sync`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          repo_url: repoUrl.trim(),
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Repository synchronization failed."
        );
      }

      setRepository(result.data.repository);
      setSyncResult(result.data);

      await loadRepositories();
    } catch (error) {
      setSyncError(
        error.message === "Failed to fetch"
          ? "Cannot connect to RepoMind API. Make sure FastAPI is running on port 8000."
          : error.message
      );
    } finally {
      setSyncing(false);
    }
  };

  const askQuestion = async (event) => {
    event.preventDefault();

    const userQuestion = question.trim();

    if (!userQuestion || !repository || asking) return;

    setQuestion("");
    setAsking(true);

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: userQuestion,
      },
    ]);

    try {
      const response = await fetch(`${API_URL}/chat/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          repository_name: repository,
          question: userQuestion,
          top_k: 5,
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to generate an answer."
        );
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.data.answer,
          sources: result.data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: `**Request failed:** ${error.message}`,
          sources: [],
          error: true,
        },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const suggestions = [
    "What does this repository contain?",
    "Explain the project architecture.",
    "Which programming languages are used?",
  ];

  const formatDate = (date) => {
    if (!date) return "Not available";

    return new Date(date).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={23} />
          </div>
          <div>
            <h1>RepoMind</h1>
            <span>REPOSITORY INTELLIGENCE</span>
          </div>
        </div>

        <div className="sidebar-section">
          <span className="section-label">WORKSPACE</span>

          <div className="nav-item active">
            <MessageSquare size={17} />
            <span>Repository Chat</span>
          </div>

          <div className="nav-item">
            <Database size={17} />
            <span>Knowledge Base</span>
          </div>

          <div className="nav-item">
            <GitBranch size={17} />
            <span>Synchronization</span>
          </div>
        </div>

        <div className="sidebar-section stack-section">
          <span className="section-label">TECHNOLOGY STACK</span>

          <div className="stack-item">
            <GitFork size={16} />
            <span>GitHub API</span>
            <span className="stack-dot" />
          </div>

          <div className="stack-item">
            <Database size={16} />
            <span>PostgreSQL</span>
            <span className="stack-dot" />
          </div>

          <div className="stack-item">
            <Layers3 size={16} />
            <span>Qdrant + FastEmbed</span>
            <span className="stack-dot" />
          </div>

          <div className="stack-item">
            <BrainCircuit size={16} />
            <span>Groq LLM</span>
            <span className="stack-dot" />
          </div>
        </div>

        <div className="sidebar-footer">
          <div className="avatar">RM</div>
          <div>
            <strong>RepoMind AI</strong>
            <span>Developer Workspace</span>
          </div>
          <span className="online-dot" />
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-separator">/</span>
            <strong>Repository Chat</strong>
          </div>

          <div className="topbar-right">
            <span className="api-status">
              <span className="status-dot" />
              API endpoint configured
            </span>

            <a
              className="docs-link"
              href={`${API_URL}/docs`}
              target="_blank"
              rel="noreferrer"
            >
              API Docs <ExternalLink size={13} />
            </a>
          </div>
        </header>

        <div className="content-area">
          <section className="welcome-section">
            <div className="eyebrow">
              <Sparkles size={14} />
              AI-POWERED REPOSITORY INTELLIGENCE
            </div>

            <h2>
              Understand your code.
              <br />
              <span>Think beyond search.</span>
            </h2>

            <p>
              Connect a GitHub repository and ask questions about its
              architecture, implementation, documentation and code.
            </p>
          </section>

          <section className="connect-card">
            <div className="card-heading">
              <div className="heading-icon">
                <GitFork size={20} />
              </div>

              <div>
                <h3>Connect Repository</h3>
                <p>Import and index a GitHub repository.</p>
              </div>
            </div>

            <div className="repo-input-row">
              <div className="repo-input-wrapper">
                <GitFork size={17} />

                <input
                  type="url"
                  placeholder="https://github.com/owner/repository"
                  value={repoUrl}
                  onChange={(event) => setRepoUrl(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") {
                      synchronizeRepository();
                    }
                  }}
                />
              </div>

              <button
                className="sync-button"
                onClick={synchronizeRepository}
                disabled={syncing || !repoUrl.trim()}
              >
                {syncing ? (
                  <LoaderCircle className="spin" size={17} />
                ) : (
                  <RefreshCw size={16} />
                )}

                {syncing ? "Synchronizing..." : "Sync Repository"}
              </button>
            </div>

            {syncing && (
              <div className="sync-progress">
                <LoaderCircle className="spin" size={15} />
                Fetching repository, processing files and updating indexes...
              </div>
            )}

            {syncError && (
              <div className="error-message">
                <AlertCircle size={17} />
                {syncError}
              </div>
            )}

            {syncResult && (
              <div className="sync-success">
                <div className="success-heading">
                  <CheckCircle2 size={18} />
                  <strong>Repository synchronized successfully</strong>
                </div>

                <div className="repo-name">
                  <GitFork size={15} />
                  {repository}
                </div>

                <div className="sync-stats">
                  <div>
                    <strong>{syncResult.summary.new}</strong>
                    <span>New files</span>
                  </div>

                  <div>
                    <strong>{syncResult.summary.modified}</strong>
                    <span>Modified</span>
                  </div>

                  <div>
                    <strong>{syncResult.summary.unchanged}</strong>
                    <span>Unchanged</span>
                  </div>

                  <div>
                    <strong>{syncResult.indexing.indexed_chunks}</strong>
                    <span>Chunks indexed</span>
                  </div>
                </div>

                <div className="commit-info">
                  Latest commit: {syncResult.latest_commit_sha?.slice(0, 12)}
                </div>
              </div>
            )}
          </section>

          <section
            className="connect-card"
            style={{ marginTop: "22px" }}
          >
            <div className="card-heading">
              <div className="heading-icon">
                <FolderGit2 size={20} />
              </div>

              <div>
                <h3>Repository Library</h3>
                <p>
                  Select an existing repository to explore its codebase.
                </p>
              </div>

              <button
                className="sync-button"
                style={{ marginLeft: "auto" }}
                onClick={loadRepositories}
                disabled={loadingRepositories}
              >
                {loadingRepositories ? (
                  <LoaderCircle className="spin" size={15} />
                ) : (
                  <RefreshCw size={15} />
                )}
                Refresh
              </button>
            </div>

            {repositoryError && (
              <div className="error-message">
                <AlertCircle size={17} />
                {repositoryError}
              </div>
            )}

            {loadingRepositories ? (
              <div className="sync-progress">
                <LoaderCircle className="spin" size={15} />
                Loading registered repositories...
              </div>
            ) : repositories.length === 0 ? (
              <div className="empty-library">
                No repositories found. Connect and synchronize a GitHub
                repository to get started.
              </div>
            ) : (
              <div className="repository-grid">
                {repositories.map((repo) => {
                  const isSelected = repository === repo.full_name;

                  return (
                    <button
                      key={repo.id}
                      className={`repository-card ${
                        isSelected ? "repository-card-selected" : ""
                      }`}
                      onClick={() => selectRepository(repo)}
                    >
                      <div className="repository-card-top">
                        <div className="repository-card-icon">
                          <GitFork size={19} />
                        </div>

                        {isSelected && (
                          <span className="repository-selected-label">
                            <CheckCircle2 size={13} />
                            Selected
                          </span>
                        )}
                      </div>

                      <strong className="repository-card-name">
                        {repo.full_name}
                      </strong>

                      <span className="repository-card-description">
                        {repo.description || "No description available."}
                      </span>

                      <div className="repository-card-meta">
                        <span>
                          <Code2 size={13} />
                          {repo.language || "Unknown"}
                        </span>

                        <span>
                          <Star size={13} />
                          {(repo.stars || 0).toLocaleString("en-IN")}
                        </span>
                      </div>

                      <div className="repository-card-footer">
                        <span>
                          <CalendarClock size={13} />
                          {formatDate(repo.last_synced_at)}
                        </span>

                        <span className="repository-open-label">
                          Open <ExternalLink size={12} />
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            )}

            <div className="repository-library-count">
              {repositories.length} registered{" "}
              {repositories.length === 1 ? "repository" : "repositories"}
            </div>
          </section>

          <section className="chat-section">
            <div className="chat-heading">
              <div>
                <h3>
                  <BrainCircuit size={20} />
                  Ask RepoMind
                </h3>

                <p>
                  Ask natural-language questions about your indexed codebase.
                </p>
              </div>

              {repository && (
                <span className="connected-badge">
                  <span className="status-dot" />
                  {repository}
                </span>
              )}
            </div>

            {selectedRepository && (
              <div className="selected-repository-info">
                <div>
                  <strong>{selectedRepository.full_name}</strong>
                  <span>
                    {selectedRepository.language || "Unknown language"}
                    {" · "}
                    {selectedRepository.stars.toLocaleString("en-IN")} stars
                  </span>
                </div>

                <a
                  href={selectedRepository.url}
                  target="_blank"
                  rel="noreferrer"
                  className="docs-link"
                >
                  GitHub <ExternalLink size={13} />
                </a>
              </div>
            )}

            <div className="chat-window">
              {messages.length === 0 ? (
                <div className="empty-chat">
                  <div className="empty-icon">
                    <Bot size={29} />
                  </div>

                  <h4>Your repository, understood.</h4>

                  <p>
                    {repository
                      ? `Ask anything about ${repository}. RepoMind will retrieve relevant code and documentation.`
                      : "Select a repository from your library or synchronize a new one to start asking questions."}
                  </p>

                  {repository && (
                    <div className="suggestion-list">
                      {suggestions.map((suggestion) => (
                        <button
                          key={suggestion}
                          onClick={() => setQuestion(suggestion)}
                          disabled={asking}
                        >
                          <Search size={14} />
                          {suggestion}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div className="messages-list">
                  {messages.map((message, index) => (
                    <div
                      className={`message-row ${message.role}`}
                      key={index}
                    >
                      <div className="message-avatar">
                        {message.role === "user" ? (
                          <User size={17} />
                        ) : (
                          <BrainCircuit size={18} />
                        )}
                      </div>

                      <div className="message-body">
                        <div className="message-author">
                          {message.role === "user" ? "You" : "RepoMind AI"}

                          {message.error && (
                            <span className="error-label">Error</span>
                          )}
                        </div>

                        <div className="markdown-content">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                          </ReactMarkdown>
                        </div>

                        {message.sources?.length > 0 && (
                          <div className="sources-panel">
                            <div className="sources-heading">
                              <FileCode2 size={15} />
                              Sources ({message.sources.length})
                            </div>

                            {message.sources.map((source, sourceIndex) => (
                              <div className="source-item" key={sourceIndex}>
                                <div className="source-file">
                                  <Code2 size={14} />
                                  <strong>{source.file_path}</strong>
                                </div>

                                <span>
                                  Lines {source.start_line}–{source.end_line}
                                </span>

                                <span>
                                  Relevance: {source.relevance_score}
                                </span>

                                <span className="source-commit">
                                  Commit: {source.commit_sha?.slice(0, 10)}
                                </span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}

                  {asking && (
                    <div className="thinking-row">
                      <LoaderCircle className="spin" size={17} />
                      RepoMind is searching and generating an answer...
                    </div>
                  )}
                </div>
              )}
            </div>

            <form className="chat-input-area" onSubmit={askQuestion}>
              <div className="chat-input-wrapper">
                <input
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  placeholder={
                    repository
                      ? "Ask a question about your repository..."
                      : "Select a repository to enable chat..."
                  }
                  disabled={!repository || asking}
                />

                <button
                  type="submit"
                  disabled={!repository || !question.trim() || asking}
                  aria-label="Send question"
                >
                  {asking ? (
                    <LoaderCircle className="spin" size={18} />
                  ) : (
                    <Send size={18} />
                  )}
                </button>
              </div>

              <span className="input-hint">
                Powered by Qdrant semantic search and Groq LLM
              </span>
            </form>
          </section>

          <footer className="page-footer">
            <span>RepoMind © 2026</span>
            <span>Built with Data Engineering + RAG</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
