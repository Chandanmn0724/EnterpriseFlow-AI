
import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import {
  Bot, BrainCircuit, CheckCircle2, ChevronRight, Clock3, Cpu, Database,
  FileText, Gauge, Headphones, LayoutDashboard,
  ListTodo, Network, RefreshCw, Search, Send, Settings, ShieldCheck,
  Sparkles, Users, Workflow, X, Zap
} from 'lucide-react'
import './App.css'

interface Ticket {
  ticket_id: string
  employee_id: string
  employee_name: string
  issue: string
  priority: string
  status: string
  created_at: string
  assigned_to: string | null
}

interface Agent {
  agent_id: string
  agent_name: string
  department: string
}

const API = 'http://127.0.0.1:8000'

function App() {
  const [employeeId, setEmployeeId] = useState('EMP001')
  const [message, setMessage] = useState('')
  const [response, setResponse] = useState('')
  const [intent, setIntent] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [tickets, setTickets] = useState<Ticket[]>([])
  const [agents, setAgents] = useState<Agent[]>([])
  const [ticketLoading, setTicketLoading] = useState(false)
  const [ticketError, setTicketError] = useState('')

  const [ticketSearch, setTicketSearch] = useState('')
  const [employeeFilter, setEmployeeFilter] = useState('ALL')
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null)

  const [updatingTicketId, setUpdatingTicketId] = useState<string | null>(null)
  const [assigningTicketId, setAssigningTicketId] = useState<string | null>(null)

  const [activeNav, setActiveNav] = useState('Overview')

  // Load tickets from FastAPI
  async function loadTickets() {
    setTicketLoading(true)
    setTicketError('')

    try {
      const result = await fetch(`${API}/tickets`)
      const data = await result.json()

      if (!result.ok) {
        throw new Error(data.detail || 'Unable to load tickets.')
      }

      setTickets(data.tickets || [])
    } catch (err) {
      setTicketError(
        err instanceof Error ? err.message : 'Unable to load tickets.'
      )
    } finally {
      setTicketLoading(false)
    }
  }

  // Load support agents from FastAPI
  async function loadAgents() {
    try {
      const result = await fetch(`${API}/agents`)
      const data = await result.json()

      if (!result.ok) {
        throw new Error(data.detail || 'Unable to load support agents.')
      }

      setAgents(data.agents || [])
    } catch (err) {
      setTicketError(
        err instanceof Error ? err.message : 'Unable to load support agents.'
      )
    }
  }

  // Initial data loading
  useEffect(() => {
    void loadTickets()
    void loadAgents()
  }, [])

  // Automatically refresh dashboard data every 15 seconds.
  // This keeps the dashboard synchronized with changes made through the API
  // or another client while the dashboard is open.
  useEffect(() => {
    const refreshInterval = window.setInterval(() => {
      if (document.visibilityState === 'visible') {
        void loadTickets()
        void loadAgents()
      }
    }, 15000)

    return () => window.clearInterval(refreshInterval)
  }, [])

  // Synchronize sidebar navigation with browser URL
  useEffect(() => {
    const sectionMap: Record<string, string> = {
      overview: 'Overview',
      actions: 'Actions',
      workflows: 'Workflows',
      integrations: 'Integrations',
      logs: 'Logs',
      activity: 'Logs',
      settings: 'Settings',
    }

    const syncNavigation = () => {
      const hash = window.location.hash
        .replace('#', '')
        .toLowerCase()

      setActiveNav(sectionMap[hash] || 'Overview')
    }

    syncNavigation()

    window.addEventListener('hashchange', syncNavigation)
    window.addEventListener('popstate', syncNavigation)

    return () => {
      window.removeEventListener('hashchange', syncNavigation)
      window.removeEventListener('popstate', syncNavigation)
    }
  }, [])

  // Update ticket status
  async function handleStatusChange(ticketId: string, status: string) {
    setUpdatingTicketId(ticketId)
    setTicketError('')

    try {
      const result = await fetch(
        `${API}/tickets/${encodeURIComponent(ticketId)}/status`,
        {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ status }),
        }
      )

      const data = await result.json()

      if (!result.ok) {
        throw new Error(data.detail || 'Unable to update status.')
      }

      setTickets(items =>
        items.map(ticket =>
          ticket.ticket_id === ticketId ? data.ticket : ticket
        )
      )

      setSelectedTicket(current =>
        current?.ticket_id === ticketId ? data.ticket : current
      )
    } catch (err) {
      setTicketError(
        err instanceof Error ? err.message : 'Unable to update status.'
      )
      await loadTickets()
    } finally {
      setUpdatingTicketId(null)
    }
  }

  // Assign support agent
  async function handleAssignmentChange(ticketId: string, agentId: string) {
    setAssigningTicketId(ticketId)
    setTicketError('')

    try {
      const result = await fetch(
        `${API}/tickets/${encodeURIComponent(ticketId)}/assign`,
        {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ agent_id: agentId }),
        }
      )

      const data = await result.json()

      if (!result.ok) {
        throw new Error(data.detail || 'Unable to assign agent.')
      }

      setTickets(items =>
        items.map(ticket =>
          ticket.ticket_id === ticketId ? data.ticket : ticket
        )
      )

      setSelectedTicket(current =>
        current?.ticket_id === ticketId ? data.ticket : current
      )
    } catch (err) {
      setTicketError(
        err instanceof Error ? err.message : 'Unable to assign agent.'
      )
      await loadTickets()
    } finally {
      setAssigningTicketId(null)
    }
  }

  // Submit IT support request
  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!message.trim()) {
      setError('Please describe your IT issue.')
      return
    }

    setLoading(true)
    setError('')
    setResponse('')
    setIntent('')

    try {
      const result = await fetch(`${API}/support`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_message: message,
          employee_id: employeeId,
        }),
      })

      const data = await result.json()

      if (!result.ok) {
        throw new Error(data.detail || 'Unable to process your request.')
      }

      setResponse(data.response || 'No response received.')
      setIntent(data.intent || 'UNKNOWN')

      await loadTickets()
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  // Dashboard calculations
  const openTickets = tickets.filter(
    t => t.status?.toUpperCase() === 'OPEN'
  ).length

  const inProgressTickets = tickets.filter(
    t => t.status?.toUpperCase() === 'IN PROGRESS'
  ).length

  const resolvedTickets = tickets.filter(
    t => t.status?.toUpperCase() === 'RESOLVED'
  ).length

  const highPriorityTickets = tickets.filter(
    t => t.priority?.toUpperCase() === 'HIGH'
  ).length

  const resolutionRate = tickets.length
    ? Math.round((resolvedTickets / tickets.length) * 100)
    : 0

  // Employee dropdown options
  const employeeOptions = useMemo(
    () =>
      Array.from(
        new Map(
          tickets.map(t => [
            t.employee_id,
            {
              employee_id: t.employee_id,
              employee_name: t.employee_name,
            },
          ])
        ).values()
      ),
    [tickets]
  )

  // Ticket search and employee filter
  const filteredTickets = tickets.filter(ticket => {
    const q = ticketSearch.trim().toLowerCase()

    const matches =
      !q ||
      [
        ticket.ticket_id,
        ticket.employee_id,
        ticket.employee_name,
        ticket.issue,
        ticket.status,
        ticket.priority,
        ticket.assigned_to || '',
      ].some(value => value?.toLowerCase().includes(q))

    return (
      matches &&
      (employeeFilter === 'ALL' || ticket.employee_id === employeeFilter)
    )
  })

  // Recent tickets
  const recentTickets = [...tickets]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )
    .slice(0, 4)

  // Active support actions
  const inProgressItems = tickets
    .filter(
      t =>
        t.status?.toUpperCase() === 'IN PROGRESS' ||
        t.status?.toUpperCase() === 'OPEN'
    )
    .slice(0, 3)

  // Calculate each agent's active workload from real ticket records.
  // OPEN and IN PROGRESS tickets count as active; RESOLVED tickets do not.
  const agentWorkloads = useMemo(
    () =>
      agents.map(agent => {
        const activeTickets = tickets.filter(
          ticket =>
            ticket.assigned_to === agent.agent_id &&
            ['OPEN', 'IN PROGRESS'].includes(ticket.status?.toUpperCase())
        )

        return {
          ...agent,
          activeTicketCount: activeTickets.length,
          totalTicketCount: tickets.filter(
            ticket => ticket.assigned_to === agent.agent_id
          ).length,
        }
      }),
    [agents, tickets]
  )

  const unassignedActiveTickets = tickets.filter(
    ticket =>
      !ticket.assigned_to &&
      ['OPEN', 'IN PROGRESS'].includes(ticket.status?.toUpperCase())
  ).length

  const maxAgentWorkload = Math.max(
    1,
    ...agentWorkloads.map(agent => agent.activeTicketCount)
  )

  const getAgentName = (id: string | null) =>
    !id
      ? 'Unassigned'
      : agents.find(a => a.agent_id === id)?.agent_name || id

  const formatDate = (value: string) => {
    const date = new Date(value)
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
  }

  const formatTime = (value: string) => {
    const date = new Date(value)

    return Number.isNaN(date.getTime())
      ? ''
      : date.toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
        })
  }

  // Sidebar navigation
  const scrollTo = (id: string, label: string) => {
    setActiveNav(label)

    window.history.pushState(null, '', `#${id}`)

    document.getElementById(id)?.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    })
  }

  return (
    <div className="control-shell">
      <aside className="control-sidebar">
        <div className="control-brand">
          <div className="brand-mark">
            <Bot size={25} />
          </div>
          <div>
            <strong>AI AGENT</strong>
            <span>CONTROL CENTER</span>
          </div>
        </div>

        <div className="side-caption">WORKSPACE</div>

        <nav className="control-nav">
          <button
            className={activeNav === 'Overview' ? 'selected' : ''}
            onClick={() => scrollTo('overview', 'Overview')}
          >
            <LayoutDashboard />Overview
          </button>

          <button
            className={activeNav === 'Actions' ? 'selected' : ''}
            onClick={() => scrollTo('actions', 'Actions')}
          >
            <Zap />Actions
          </button>

          <button
            className={activeNav === 'Workflows' ? 'selected' : ''}
            onClick={() => scrollTo('workflows', 'Workflows')}
          >
            <Workflow />Workflows
          </button>

          <button
            className={activeNav === 'Integrations' ? 'selected' : ''}
            onClick={() => scrollTo('integrations', 'Integrations')}
          >
            <Network />Integrations
          </button>

          <button
            className={activeNav === 'Logs' ? 'selected' : ''}
            onClick={() => scrollTo('logs', 'Logs')}
          >
            <FileText />Logs
          </button>

          <button
            className={activeNav === 'Settings' ? 'selected' : ''}
            onClick={() => scrollTo('settings', 'Settings')}
          >
            <Settings />Settings
          </button>
        </nav>

        <div className="evolution-card">
          <div className="side-caption">AGENT EVOLUTION</div>

          <div className="evolution-item">
            <span className="evolution-icon chatbot">
              <Headphones />
            </span>
            <div>
              <strong>IT Support</strong>
              <small>Knowledge assistant</small>
            </div>
            <span className="lock-dot">
              <ShieldCheck size={13} />
            </span>
          </div>

          <div className="evolution-item active-evolution">
            <span className="evolution-icon agent">
              <BrainCircuit />
            </span>
            <div>
              <strong>AI Agent</strong>
              <small>LangGraph + MCP</small>
            </div>
            <span className="live-dot" />
          </div>

          <p>
            From insight to action.
            <br />
            <b>The power to execute.</b>
          </p>
        </div>

        <div className="sidebar-foot">
          <span className="pulse-dot" />
          Local AI services
          <span className="version">v1.0</span>
        </div>
      </aside>

      <main className="control-main" id="overview">
        <header className="control-header">
          <div>
            <div className="eyebrow-text">
              ENTERPRISEFLOW / OPERATIONS
            </div>
            <h1>AI AGENT CONTROL PANEL</h1>
            <p>
              Autonomous IT support operations <span className="pulse-dot" />
            </p>
          </div>

          <div className="header-actions">
            <div className="agent-status">
              <span className="status-ring">
                <span />
              </span>
              <div>
                <small>Agent Status</small>
                <strong><i />Active</strong>
              </div>
            </div>

            <button
              className="activity-button"
              onClick={() => scrollTo('logs', 'Logs')}
            >
              <ListTodo size={16} />
              View Activity Log
            </button>
          </div>
        </header>

        <section className="command-grid" id="actions">
          <div className="brain-stage">
            <div className="stage-heading">
              <span>AI AGENT BRAIN</span>
              <small>Reasoning &amp; Decision Engine</small>
            </div>

            <div className="brain-visual">
              <div className="brain-orbit orbit-one" />
              <div className="brain-orbit orbit-two" />
              <div className="brain-core">
                <BrainCircuit size={112} strokeWidth={1.15} />
              </div>
              <div className="brain-base" />
              <span className="brain-node node-a" />
              <span className="brain-node node-b" />
              <span className="brain-node node-c" />
            </div>

            <div className="stage-foot">
              <span><Cpu size={14} /> Qwen2.5:3B</span>
              <span><Database size={14} /> RAG + Knowledge Graph</span>
            </div>
          </div>

          <div className="action-column">
            <div className="panel-kicker">
              ACTIONS IN PROGRESS
              <span>{inProgressItems.length} ACTIVE</span>
            </div>

            {inProgressItems.length ? (
              inProgressItems.map((ticket, index) => (
                <article className="action-card" key={ticket.ticket_id}>
                  <div className={`action-symbol action-${index}`}>
                    <Users size={20} />
                  </div>

                  <div className="action-content">
                    <div className="action-title-row">
                      <strong>
                        {ticket.status === 'OPEN'
                          ? 'Support request queued'
                          : 'Resolving support issue'}
                      </strong>
                      <small>{ticket.priority}</small>
                    </div>

                    <p>{ticket.issue}</p>

                    <div className="progress-track">
                      <span
                        style={{
                          width: ticket.status === 'OPEN' ? '28%' : '68%',
                        }}
                      />
                    </div>

                    <div className="action-meta">
                      <span>
                        <i
                          className={
                            ticket.status === 'OPEN'
                              ? 'amber-dot'
                              : 'green-dot'
                          }
                        />
                        {ticket.status}
                      </span>
                      <span>{formatTime(ticket.created_at)}</span>
                    </div>
                  </div>
                </article>
              ))
            ) : (
              <div className="empty-action">
                <CheckCircle2 size={20} />
                <span>No active support actions</span>
                <small>New requests will appear here.</small>
              </div>
            )}

            <div className="mini-metrics">
              <div>
                <span className="metric-icon cyan"><Zap /></span>
                <small>Tickets</small>
                <strong>{tickets.length}</strong>
                <em>All recorded</em>
              </div>

              <div>
                <span className="metric-icon violet"><Gauge /></span>
                <small>Resolution rate</small>
                <strong>{resolutionRate}%</strong>
                <em>Based on tickets</em>
              </div>

              <div>
                <span className="metric-icon blue"><Clock3 /></span>
                <small>In progress</small>
                <strong>{inProgressTickets}</strong>
                <em>Active queue</em>
              </div>

              <div>
                <span className="metric-icon purple"><Users /></span>
                <small>Agents</small>
                <strong>{agents.length}</strong>
                <em>Available records</em>
              </div>
            </div>
          </div>

          <aside className="operations-panel" id="integrations">
            <div className="operations-heading">
              <div>
                <span>IT SUPPORT</span>
                <h2>OPERATIONS CENTER</h2>
                <small>
                  <i className="green-dot" />
                  Connected to local FastAPI
                </small>
              </div>
              <div className="ops-icon">
                <ShieldCheck size={24} />
              </div>
            </div>

            <div className="ops-tabs">
              <span className="active-tab">Overview</span>
              <span>Tickets</span>
              <span>Agents</span>
              <span>Queue</span>
            </div>

            <div className="ops-summary-grid">
              <div className="ops-summary">
                <small>Open tickets</small>
                <strong>{openTickets}</strong>
                <span className="summary-blue">Awaiting action</span>
              </div>

              <div className="ops-summary">
                <small>High priority</small>
                <strong>{highPriorityTickets}</strong>
                <span className="summary-purple">Needs attention</span>
              </div>
            </div>

            <div className="workflow-box">
              <div className="workflow-top">
                <span><Workflow size={15} /> Support workflow</span>
                <b><i className="green-dot" /> READY</b>
              </div>

              <strong>Classify → Retrieve → Respond</strong>

              <p>
                LangGraph routes requests to the appropriate support
                capability.
              </p>

              <div className="workflow-steps">
                <span>CLASSIFY</span>
                <span>RAG / MCP</span>
                <span>RESPONSE</span>
              </div>
            </div>

          </aside>
        </section>

        <section className="live-operations-grid" aria-label="Live operations">
          <div className="live-operations-card recent-operations-card">
            <div className="recent-heading">
              <span>RECENT TICKETS</span>
              <button onClick={() => scrollTo('logs', 'Logs')}>
                View all <ChevronRight size={13} />
              </button>
            </div>

            <div className="recent-list">
              {recentTickets.length ? (
                recentTickets.map(ticket => (
                  <button
                    className="recent-row"
                    key={ticket.ticket_id}
                    onClick={() => setSelectedTicket(ticket)}
                  >
                    <span
                      className={`recent-icon ${ticket.status
                        .toLowerCase()
                        .replaceAll(' ', '-')}`}
                    >
                      <FileText size={15} />
                    </span>

                    <span className="recent-copy">
                      <strong>{ticket.ticket_id}</strong>
                      <small>
                        {ticket.employee_name} · {ticket.status}
                      </small>
                    </span>

                    <span className="recent-time">
                      {formatTime(ticket.created_at)}
                    </span>
                  </button>
                ))
              ) : (
                <div className="no-recent">
                  No tickets have been created yet.
                </div>
              )}
            </div>

          </div>
          <div className="live-operations-card workload-operations-card">
            <div className="live-operations-heading">
              <div>
                <span className="eyebrow-text">TEAM CAPACITY</span>
                <h2>Support agent workload</h2>
                <p>Active tickets assigned to each support agent.</p>
              </div>
              <span className="workload-total">
                {agentWorkloads.reduce(
                  (total, agent) => total + agent.activeTicketCount,
                  0
                )} ACTIVE
              </span>
            </div>
            {agentWorkloads.length ? (
              <div className="agent-workload-list">
                {agentWorkloads.map(agent => (
                  <div className="agent-workload-row" key={agent.agent_id}>
                    <div className="agent-workload-info">
                      <span className="agent-workload-avatar"><Users size={14} /></span>
                      <span className="agent-workload-name">
                        <strong>{agent.agent_name}</strong>
                        <small>{agent.agent_id}</small>
                      </span>
                      <span className="agent-workload-count">{agent.activeTicketCount} active</span>
                    </div>
                    <div className="agent-workload-track" role="progressbar"
                      aria-label={`${agent.agent_name} active ticket workload`}
                      aria-valuemin={0} aria-valuemax={maxAgentWorkload}
                      aria-valuenow={agent.activeTicketCount}>
                      <span style={{ width: `${(agent.activeTicketCount / maxAgentWorkload) * 100}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-recent">No support agents are available.</div>
            )}
            <div className="unassigned-workload">
              <span>Unassigned active tickets</span>
              <strong>{unassignedActiveTickets}</strong>
            </div>
          </div>
        </section>

        <section className="request-section" id="workflows">
          <div className="section-title">
            <div>
              <span className="eyebrow-text">
                HUMAN + AI COLLABORATION
              </span>
              <h2>Submit an IT support request</h2>
              <p>
                Describe an issue and let the agent classify, retrieve
                knowledge and respond.
              </p>
            </div>

            <span className="section-chip">
              <Sparkles size={14} /> AI ASSISTED
            </span>
          </div>

          <div className="request-grid">
            <form className="request-form" onSubmit={handleSubmit}>
              <label htmlFor="employeeId">EMPLOYEE ID</label>

              <input
                id="employeeId"
                value={employeeId}
                onChange={e => setEmployeeId(e.target.value)}
                placeholder="e.g. EMP001"
              />

              <label htmlFor="issue">ISSUE DESCRIPTION</label>

              <textarea
                id="issue"
                rows={4}
                value={message}
                onChange={e => setMessage(e.target.value)}
                placeholder="Describe your IT issue..."
              />

              <div className="request-form-bottom">
                <span>
                  <ShieldCheck size={14} />
                  Request processed by local AI services
                </span>

                <button type="submit" disabled={loading}>
                  {loading ? 'Processing...' : 'Run AI support'}
                  <Send size={15} />
                </button>
              </div>

              {error && <div className="inline-error">{error}</div>}
            </form>

            <div className="agent-response">
              <div className="response-top">
                <span className="response-avatar">
                  <Bot size={19} />
                </span>

                <div>
                  <strong>Agent response</strong>
                  <small>
                    {loading
                      ? 'Analyzing your request…'
                      : response
                        ? `Intent: ${intent}`
                        : 'Waiting for a request'}
                  </small>
                </div>

                <span className="response-state">
                  <i className={loading ? 'amber-dot' : 'green-dot'} />
                  {loading
                    ? 'Working'
                    : response
                      ? 'Complete'
                      : 'Standby'}
                </span>
              </div>

              {loading ? (
                <div className="response-placeholder">
                  <span className="loading-pulse" />
                  The agent is processing your request.
                </div>
              ) : response ? (
                <p className="response-answer">{response}</p>
              ) : (
                <div className="response-placeholder">
                  Your AI-generated troubleshooting guidance will appear
                  here after you submit a request.
                </div>
              )}
            </div>
          </div>
        </section>

        <section className="ticket-console" id="logs">
          <div className="section-title">
            <div>
              <span className="eyebrow-text">SERVICE OPERATIONS</span>
              <h2>Ticket activity &amp; management</h2>
              <p>
                Live ticket records from your SQLite-backed FastAPI service.
              </p>
            </div>

            <button
              className="refresh-control"
              onClick={() => {
                void loadTickets()
                void loadAgents()
              }}
              disabled={ticketLoading}
            >
              <RefreshCw
                size={15}
                className={ticketLoading ? 'spin' : ''}
              />
              Refresh data
            </button>
          </div>

          <div className="ticket-toolbar-dark">
            <div className="dark-search">
              <Search size={16} />
              <input
                value={ticketSearch}
                onChange={e => setTicketSearch(e.target.value)}
                placeholder="Search ticket, employee or issue…"
              />
            </div>

            <select
              value={employeeFilter}
              onChange={e => setEmployeeFilter(e.target.value)}
            >
              <option value="ALL">All employees</option>

              {employeeOptions.map(employee => (
                <option
                  key={employee.employee_id}
                  value={employee.employee_id}
                >
                  {employee.employee_name} ({employee.employee_id})
                </option>
              ))}
            </select>

            <div className="queue-count">
              {filteredTickets.length} RECORDS
            </div>
          </div>

          {ticketError && (
            <div className="inline-error">{ticketError}</div>
          )}

          <div className="dark-table-wrap">
            <table className="dark-ticket-table">
              <thead>
                <tr>
                  <th>Ticket</th>
                  <th>Employee</th>
                  <th>Issue</th>
                  <th>Priority</th>
                  <th>Assigned agent</th>
                  <th>Status</th>
                  <th>Created</th>
                  <th />
                </tr>
              </thead>

              <tbody>
                {ticketLoading && !tickets.length ? (
                  <tr>
                    <td colSpan={8} className="table-empty">
                      Loading tickets…
                    </td>
                  </tr>
                ) : filteredTickets.length ? (
                  filteredTickets.map(ticket => (
                    <tr key={ticket.ticket_id}>
                      <td>
                        <strong className="ticket-id">
                          {ticket.ticket_id}
                        </strong>
                      </td>

                      <td>
                        <strong>{ticket.employee_name}</strong>
                        <small>{ticket.employee_id}</small>
                      </td>

                      <td className="issue-cell" title={ticket.issue}>
                        {ticket.issue}
                      </td>

                      <td>
                        <span
                          className={`priority-pill ${ticket.priority.toLowerCase()}`}
                        >
                          {ticket.priority}
                        </span>
                      </td>

                      <td>
                        <select
                          className="dark-select"
                          value={ticket.assigned_to || ''}
                          disabled={
                            assigningTicketId === ticket.ticket_id ||
                            !agents.length
                          }
                          onChange={e =>
                            void handleAssignmentChange(
                              ticket.ticket_id,
                              e.target.value
                            )
                          }
                        >
                          <option value="">Unassigned</option>

                          {ticket.assigned_to &&
                            !agents.some(
                              a => a.agent_id === ticket.assigned_to
                            ) && (
                              <option value={ticket.assigned_to}>
                                {ticket.assigned_to}
                              </option>
                            )}

                          {agents.map(agent => (
                            <option
                              key={agent.agent_id}
                              value={agent.agent_id}
                            >
                              {agent.agent_name}
                            </option>
                          ))}
                        </select>
                      </td>

                      <td>
                        <select
                          className={`dark-select status-${ticket.status
                            .toLowerCase()
                            .replaceAll(' ', '-')}`}
                          value={ticket.status}
                          disabled={updatingTicketId === ticket.ticket_id}
                          onChange={e =>
                            void handleStatusChange(
                              ticket.ticket_id,
                              e.target.value
                            )
                          }
                        >
                          <option value="OPEN">OPEN</option>
                          <option value="IN PROGRESS">IN PROGRESS</option>
                          <option value="RESOLVED">RESOLVED</option>
                        </select>
                      </td>

                      <td className="date-cell">
                        {formatDate(ticket.created_at)}
                      </td>

                      <td>
                        <button
                          className="view-button"
                          onClick={() => setSelectedTicket(ticket)}
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={8} className="table-empty">
                      No tickets match your search.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          <div className="table-foot">
            <span>
              Showing {filteredTickets.length} of {tickets.length} tickets
            </span>

            <span>
              <i className="green-dot" />
              Synced with local database
            </span>
          </div>
        </section>

        <section className="settings-section" id="settings">
          <div className="section-title">
            <div>
              <span className="eyebrow-text">CONFIGURATION</span>
              <h2>Agent Settings</h2>
              <p>View the current configuration of your EnterpriseFlow AI services.</p>
            </div>
            <span className="section-chip">
              <Settings size={14} /> SYSTEM SETTINGS
            </span>
          </div>

          <div className="settings-grid">
            <div className="settings-card">
              <Cpu size={22} />
              <h3>AI Language Model</h3>
              <p>Qwen2.5:3B</p>
              <small>Local model served through Ollama.</small>
            </div>

            <div className="settings-card">
              <Database size={22} />
              <h3>Knowledge Services</h3>
              <p>ChromaDB + RDFLib</p>
              <small>Retrieval-augmented knowledge and employee graph.</small>
            </div>

            <div className="settings-card">
              <Network size={22} />
              <h3>Backend API</h3>
              <p>127.0.0.1:8000</p>
              <small>FastAPI service for support requests and ticket operations.</small>
            </div>

            <div className="settings-card">
              <ShieldCheck size={22} />
              <h3>Agent Integrations</h3>
              <p>LangGraph + MCP</p>
              <small>Workflow orchestration and support tools.</small>
            </div>
          </div>
        </section>

        <footer className="control-footer">
          <span>
            ENTERPRISEFLOW AI <b>© 2026</b>
          </span>
          <span>
            AGENTIC IT SUPPORT PLATFORM <i className="pulse-dot" />
          </span>
        </footer>
      </main>

      {selectedTicket && (
        <div
          className="dark-modal-backdrop"
          onClick={() => setSelectedTicket(null)}
        >
          <div
            className="dark-modal"
            onClick={e => e.stopPropagation()}
          >
            <div className="modal-head">
              <div>
                <span className="eyebrow-text">TICKET RECORD</span>
                <h2>{selectedTicket.ticket_id}</h2>
              </div>

              <button
                onClick={() => setSelectedTicket(null)}
                aria-label="Close"
              >
                <X size={19} />
              </button>
            </div>

            <div className="modal-grid">
              <div>
                <small>Employee</small>
                <strong>{selectedTicket.employee_name}</strong>
              </div>

              <div>
                <small>Employee ID</small>
                <strong>{selectedTicket.employee_id}</strong>
              </div>

              <div>
                <small>Priority</small>
                <strong>{selectedTicket.priority}</strong>
              </div>

              <div>
                <small>Status</small>
                <strong>{selectedTicket.status}</strong>
              </div>

              <div>
                <small>Assigned agent</small>
                <strong>
                  {getAgentName(selectedTicket.assigned_to)}
                </strong>
              </div>

              <div>
                <small>Created</small>
                <strong>{formatDate(selectedTicket.created_at)}</strong>
              </div>
            </div>

            <div className="modal-issue">
              <small>ISSUE DESCRIPTION</small>
              <p>{selectedTicket.issue}</p>
            </div>

            <button
              className="modal-close"
              onClick={() => setSelectedTicket(null)}
            >
              Close record
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
