import React, { useState, useEffect, useCallback, useRef } from 'react';
import { DragDropContext, Droppable, Draggable } from '@hello-pangea/dnd';
import { useNavigate } from 'react-router-dom';
import confetti from 'canvas-confetti';
import { Sparkles, Plus, Eye, RefreshCw, AlertTriangle, GripVertical } from 'lucide-react';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import API from '../services/api';

const COLUMNS = [
  { id: 'Applied', title: 'Applied', color: 'from-blue-500/20 to-indigo-500/10', borderColor: 'border-blue-500/40', badge: 'bg-blue-500/20 text-blue-300' },
  { id: 'Interview', title: 'Interview', color: 'from-purple-500/20 to-pink-500/10', borderColor: 'border-purple-500/40', badge: 'bg-purple-500/20 text-purple-300' },
  { id: 'Offer', title: 'Offer Granted', color: 'from-emerald-500/20 to-teal-500/10', borderColor: 'border-emerald-500/40', badge: 'bg-emerald-500/20 text-emerald-300' },
  { id: 'Rejected', title: 'Rejected', color: 'from-rose-500/20 to-red-500/10', borderColor: 'border-rose-500/40', badge: 'bg-rose-500/20 text-rose-300' }
];

const VALID_IDS = new Set(COLUMNS.map((c) => c.id));

const normalizeStatus = (raw) => {
  if (!raw || typeof raw !== 'string') return 'Applied';
  const lowered = raw.trim().toLowerCase();
  const match = COLUMNS.find((c) => c.id.toLowerCase() === lowered);
  return match ? match.id : 'Applied';
};

function Board() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');
  const [savingId, setSavingId] = useState(null);
  const isDraggingRef = useRef(false);
  const navigate = useNavigate();

  const fetchApps = useCallback(async () => {
    try {
      setLoading(true);
      setErrorMsg('');
      const res = await API.get('/applications');
      const normalized = (res.data || []).map((app) => ({
        ...app,
        status: VALID_IDS.has(app.status) ? app.status : normalizeStatus(app.status),
      }));
      setApplications(normalized);
    } catch (err) {
      console.error(err);
      if (err.response && err.response.status === 401) {
        navigate('/login');
        return;
      }
      setErrorMsg(err.response?.data?.error || 'Could not load applications from the server.');
    } finally {
      setLoading(false);
    }
  }, [navigate]);

  useEffect(() => {
    fetchApps();
  }, [fetchApps]);

  const moveApplication = async (appId, newStatus) => {
    const target = applications.find((a) => a.id === appId);
    if (!target || target.status === newStatus || !VALID_IDS.has(newStatus)) return;

    const previousApps = applications;
    setErrorMsg('');
    setSavingId(appId);
    setApplications((prev) =>
      prev.map((app) => (app.id === appId ? { ...app, status: newStatus } : app))
    );

    try {
      await API.patch(`/applications/${appId}/status`, { status: newStatus });
      if (newStatus === 'Offer') {
        confetti({
          particleCount: 120,
          spread: 80,
          origin: { y: 0.6 },
        });
      }
    } catch (err) {
      console.error('Failed to update status', err);
      // Roll back optimistic move so board stays accurate
      setApplications(previousApps);
      if (err.response && err.response.status === 401) {
        navigate('/login');
        return;
      }
      setErrorMsg(err.response?.data?.error || 'Failed to save status change. Card moved back.');
    } finally {
      setSavingId(null);
    }
  };

  const onDragStart = () => {
    isDraggingRef.current = true;
  };

  const onDragEnd = async (result) => {
    const { destination, source, draggableId } = result;
    // Allow click handlers again right after drop settles
    setTimeout(() => {
      isDraggingRef.current = false;
    }, 50);

    if (!destination) return;
    if (destination.droppableId === source.droppableId && destination.index === source.index) {
      return;
    }

    const appId = Number.parseInt(draggableId, 10);
    if (!Number.isInteger(appId)) return;
    await moveApplication(appId, destination.droppableId);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white font-sans selection:bg-indigo-500 selection:text-white">
      <Navbar />

      <div className="flex">
        <Sidebar />

        <main className="flex-1 max-w-7xl mx-auto p-4 sm:p-6 lg:p-8 space-y-6">
          {/* Header Banner */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-6 rounded-3xl bg-gradient-to-r from-indigo-950/60 via-purple-950/40 to-gray-900 border border-indigo-500/20 backdrop-blur-xl shadow-2xl">
            <div>
              <h1 className="text-2xl sm:text-3xl font-black bg-clip-text text-transparent bg-gradient-to-r from-white via-indigo-100 to-purple-300">
                Kanban Career Pipeline
              </h1>
              <p className="text-xs sm:text-sm text-gray-400 font-medium mt-1">
                Drag and drop cards across hiring stages (or use the stage dropdown on any card).
              </p>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={fetchApps}
                disabled={loading}
                className="flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-2xl text-xs font-bold text-gray-200 bg-gray-900 border border-gray-700 hover:bg-gray-800 transition-colors"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
              </button>
              <button
                onClick={() => navigate('/add')}
                className="flex items-center justify-center gap-2 px-5 py-2.5 rounded-2xl text-sm font-bold text-white bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 shadow-xl shadow-indigo-600/30 hover:scale-105 transition-all"
              >
                <Plus className="w-4 h-4" /> Add Application
              </button>
            </div>
          </div>

          {errorMsg && (
            <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs font-bold flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          {loading ? (
            <div className="flex items-center justify-center py-24 text-sm text-gray-400 gap-3">
              <RefreshCw className="w-5 h-5 animate-spin text-indigo-400" />
              Loading your applications...
            </div>
          ) : (
            <DragDropContext onDragStart={onDragStart} onDragEnd={onDragEnd}>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {COLUMNS.map((col) => {
                  const colApps = applications.filter((app) => app.status === col.id);

                  return (
                    <div
                      key={col.id}
                      className={`bg-gradient-to-b ${col.color} bg-gray-900/90 rounded-3xl p-4 border ${col.borderColor} backdrop-blur-xl flex flex-col min-h-[540px] shadow-xl`}
                    >
                      <div className="flex items-center justify-between mb-4 pb-3 border-b border-gray-800">
                        <div className="flex items-center gap-2">
                          <h2 className="text-base font-bold text-white tracking-wide">{col.title}</h2>
                          <span className={`px-2 py-0.5 rounded-full text-xs font-black ${col.badge}`}>
                            {colApps.length}
                          </span>
                        </div>
                      </div>

                      <Droppable droppableId={col.id}>
                        {(provided, snapshot) => (
                          <div
                            {...provided.droppableProps}
                            ref={provided.innerRef}
                            className={`flex-1 space-y-3 transition-colors rounded-2xl p-1 min-h-[420px] ${
                              snapshot.isDraggingOver ? 'bg-indigo-500/10 border border-indigo-500/30 ring-2 ring-indigo-500/20' : ''
                            }`}
                          >
                            {colApps.length === 0 && !snapshot.isDraggingOver && (
                              <div className="h-24 rounded-2xl border border-dashed border-gray-800 flex items-center justify-center text-xs text-gray-500">
                                Drop jobs here
                              </div>
                            )}
                            {colApps.map((app, index) => (
                              <Draggable key={String(app.id)} draggableId={String(app.id)} index={index}>
                                {(dragProvided, dragSnapshot) => (
                                  <div
                                    ref={dragProvided.innerRef}
                                    {...dragProvided.draggableProps}
                                    className={`p-4 rounded-2xl bg-gray-900/95 border border-gray-800 hover:border-indigo-500/50 backdrop-blur-xl shadow-lg transition-all duration-150 ${
                                      dragSnapshot.isDragging ? 'rotate-2 scale-105 ring-2 ring-indigo-400 opacity-95 shadow-2xl' : 'hover:-translate-y-0.5'
                                    } ${savingId === app.id ? 'opacity-60' : ''}`}
                                  >
                                    <div className="flex items-start justify-between gap-2 mb-2">
                                      <div className="flex items-center gap-1.5 min-w-0">
                                        <span
                                          {...dragProvided.dragHandleProps}
                                          title="Drag to move"
                                          className="text-gray-500 hover:text-indigo-300 cursor-grab active:cursor-grabbing shrink-0"
                                        >
                                          <GripVertical className="w-4 h-4" />
                                        </span>
                                        <h3
                                          onClick={() => {
                                            if (!isDraggingRef.current) navigate(`/application/${app.id}`);
                                          }}
                                          className="font-bold text-white text-sm truncate cursor-pointer hover:text-indigo-300"
                                        >
                                          {app.company}
                                        </h3>
                                      </div>
                                      {app.aiScore !== null && app.aiScore !== undefined && (
                                        <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 flex items-center gap-1 shrink-0">
                                          <Sparkles className="w-3 h-3" /> {app.aiScore}%
                                        </span>
                                      )}
                                    </div>

                                    <p className="text-xs font-semibold text-gray-400 mb-3 pl-5 truncate">{app.role}</p>

                                    <div className="flex items-center justify-between gap-2 text-[11px] font-medium text-gray-400 pt-2 border-t border-gray-800/80">
                                      <select
                                        aria-label={`Change status for ${app.company}`}
                                        value={app.status}
                                        disabled={savingId === app.id}
                                        onChange={(e) => moveApplication(app.id, e.target.value)}
                                        className="bg-gray-950 border border-gray-800 rounded-lg px-2 py-1 text-[11px] text-gray-200 focus:outline-none focus:border-indigo-500"
                                      >
                                        {COLUMNS.map((opt) => (
                                          <option key={opt.id} value={opt.id}>
                                            {opt.id}
                                          </option>
                                        ))}
                                      </select>

                                      <button
                                        type="button"
                                        onClick={() => {
                                          if (!isDraggingRef.current) navigate(`/application/${app.id}`);
                                        }}
                                        className="flex items-center gap-1 text-indigo-400 hover:text-white transition-colors"
                                      >
                                        <Eye className="w-3.5 h-3.5" /> View
                                      </button>
                                    </div>
                                  </div>
                                )}
                              </Draggable>
                            ))}
                            {provided.placeholder}
                          </div>
                        )}
                      </Droppable>
                    </div>
                  );
                })}
              </div>
            </DragDropContext>
          )}
        </main>
      </div>
    </div>
  );
}

export default Board;
