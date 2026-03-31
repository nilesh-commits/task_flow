import { useState, useEffect, useCallback } from 'react';
import Header from './Header';
import TaskList from './TaskList';
import TaskForm from './TaskForm';
import { useAuth } from '../contexts/AuthContext';
import { tasksService } from '../services/tasks';
import type { Task, TaskStatus, TaskCreate, TaskUpdate } from '../types/task';

type SortBy = 'created_at' | 'priority';

export default function Dashboard() {
  const { token } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>('');
  const [sortBy, setSortBy] = useState<SortBy>('created_at');

  const fetchTasks = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const data = await tasksService.list(token, filterStatus || undefined, sortBy);
      setTasks(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load tasks');
    } finally {
      setLoading(false);
    }
  }, [token, filterStatus, sortBy]);

  useEffect(() => { fetchTasks(); }, [fetchTasks]);

  const handleCreate = async (data: TaskCreate | TaskUpdate) => {
    await tasksService.create(token!, data as TaskCreate);
    setShowForm(false);
    fetchTasks();
  };

  const handleUpdate = async (data: TaskCreate | TaskUpdate) => {
    if (!editingTask) return;
    await tasksService.update(token!, editingTask.id, data as TaskUpdate);
    setEditingTask(null);
    fetchTasks();
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this task?')) return;
    await tasksService.delete(token!, id);
    fetchTasks();
  };

  const handleStatusChange = async (id: number, status: TaskStatus) => {
    await tasksService.update(token!, id, { status });
    fetchTasks();
  };

  const handleArchiveCompleted = async () => {
    await tasksService.archiveCompleted(token!);
    fetchTasks();
  };

  return (
    <div className="dashboard">
      <Header />
      <main className="dashboard-main">
        <div className="dashboard-toolbar">
          <div className="toolbar-left">
            <select id="filter-status" className="field-select field-select-sm"
              value={filterStatus} onChange={e => setFilterStatus(e.target.value)}>
              <option value="">All Statuses</option>
              <option value="pending">Pending</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
              <option value="archived">Archived</option>
            </select>
            <select id="sort-by" className="field-select field-select-sm"
              value={sortBy} onChange={e => setSortBy(e.target.value as SortBy)}>
              <option value="created_at">Sort: Newest</option>
              <option value="priority">Sort: Priority</option>
            </select>
          </div>
          <div className="toolbar-right">
            <button id="archive-btn" className="btn-ghost btn-sm" onClick={handleArchiveCompleted}>
              Archive Completed
            </button>
            <button id="new-task-btn" className="btn-primary" onClick={() => { setEditingTask(null); setShowForm(true); }}>
              + New Task
            </button>
          </div>
        </div>

        {(showForm && !editingTask) && (
          <TaskForm onSubmit={handleCreate} onCancel={() => setShowForm(false)} />
        )}
        {editingTask && (
          <TaskForm onSubmit={handleUpdate} initialData={editingTask} onCancel={() => setEditingTask(null)} />
        )}

        {loading && <div className="loading-state">Loading tasks…</div>}
        {error && <div className="error-banner">{error}</div>}
        {!loading && !error && (
          <TaskList
            tasks={tasks}
            onEdit={task => { setEditingTask(task); setShowForm(false); }}
            onDelete={handleDelete}
            onStatusChange={handleStatusChange}
          />
        )}
      </main>
    </div>
  );
}
