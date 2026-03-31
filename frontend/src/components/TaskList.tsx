import type { Task, TaskStatus } from '../types/task';

interface Props {
  tasks: Task[];
  onEdit: (task: Task) => void;
  onDelete: (id: number) => void;
  onStatusChange: (id: number, status: TaskStatus) => void;
}

const STATUS_LABELS: Record<TaskStatus, string> = {
  pending: 'Pending',
  in_progress: 'In Progress',
  completed: 'Completed',
  archived: 'Archived',
};

const STATUS_NEXT: Partial<Record<TaskStatus, TaskStatus>> = {
  pending: 'in_progress',
  in_progress: 'completed',
  completed: 'archived',
};

const PRIORITY_COLORS = ['', '#6b7280', '#3b82f6', '#f59e0b', '#ef4444', '#dc2626'];

export default function TaskList({ tasks, onEdit, onDelete, onStatusChange }: Props) {
  if (tasks.length === 0) {
    return <div className="empty-state">No tasks yet. Create your first task!</div>;
  }

  return (
    <div className="task-list">
      {tasks.map(task => (
        <div key={task.id} className={`task-card status-${task.status}`}>
          <div className="task-card-header">
            <span className="task-title">{task.title}</span>
            <div className="task-badges">
              <span className="badge-priority" style={{ color: PRIORITY_COLORS[task.priority] }}>
                P{task.priority}
              </span>
              <span className={`badge-status badge-${task.status}`}>
                {STATUS_LABELS[task.status]}
              </span>
            </div>
          </div>
          {task.description && (
            <p className="task-description">{task.description}</p>
          )}
          {task.due_date && (
            <p className="task-due">Due: {new Date(task.due_date).toLocaleDateString()}</p>
          )}
          <div className="task-actions">
            {STATUS_NEXT[task.status] && (
              <button className="btn-status" onClick={() => onStatusChange(task.id, STATUS_NEXT[task.status]!)}>
                → {STATUS_LABELS[STATUS_NEXT[task.status]!]}
              </button>
            )}
            <button className="btn-ghost btn-sm" onClick={() => onEdit(task)}>Edit</button>
            <button className="btn-danger btn-sm" onClick={() => onDelete(task.id)}>Delete</button>
          </div>
        </div>
      ))}
    </div>
  );
}
