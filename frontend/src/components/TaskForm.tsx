import { useState, type FormEvent } from 'react';
import type { TaskCreate, TaskUpdate, Task } from '../types/task';

interface Props {
  onSubmit: (data: TaskCreate | TaskUpdate) => Promise<void>;
  initialData?: Task;
  onCancel: () => void;
}

export default function TaskForm({ onSubmit, initialData, onCancel }: Props) {
  const [title, setTitle] = useState(initialData?.title ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
  const [priority, setPriority] = useState(initialData?.priority ?? 1);
  const [dueDate, setDueDate] = useState(initialData?.due_date?.slice(0, 10) ?? '');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const payload: TaskCreate = {
        title,
        description: description || undefined,
        priority,
        due_date: dueDate || undefined,
      };
      await onSubmit(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save task');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="task-form">
      <h3 className="form-title">{initialData ? 'Edit Task' : 'New Task'}</h3>
      {error && <div className="error-banner">{error}</div>}
      <div className="field-group">
        <label className="field-label" htmlFor="task-title">Title</label>
        <input id="task-title" className="field-input" value={title}
          onChange={e => setTitle(e.target.value)} placeholder="Task title" required maxLength={200} />
      </div>
      <div className="field-group">
        <label className="field-label" htmlFor="task-desc">Description</label>
        <textarea id="task-desc" className="field-textarea" value={description}
          onChange={e => setDescription(e.target.value)} placeholder="Optional description" rows={3} />
      </div>
      <div className="form-row">
        <div className="field-group">
          <label className="field-label" htmlFor="task-priority">Priority</label>
          <select id="task-priority" className="field-select" value={priority}
            onChange={e => setPriority(Number(e.target.value))}>
            {[1, 2, 3, 4, 5].map(p => <option key={p} value={p}>{p}</option>)}
          </select>
        </div>
        <div className="field-group">
          <label className="field-label" htmlFor="task-due">Due Date</label>
          <input id="task-due" type="date" className="field-input" value={dueDate}
            onChange={e => setDueDate(e.target.value)} />
        </div>
      </div>
      <div className="form-actions">
        <button type="button" className="btn-ghost" onClick={onCancel}>Cancel</button>
        <button id="save-task-btn" type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Saving…' : initialData ? 'Update Task' : 'Create Task'}
        </button>
      </div>
    </form>
  );
}
