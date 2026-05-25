import { useState } from "react";
import type { TaskBrief, TaskPriority, TaskStatus } from "../types";
import { updateTask } from "../api/client";
import styles from "./Card.module.css";

interface Props {
  tasks: TaskBrief[];
  userId: string;
}

const priorityColor: Record<TaskPriority, string> = {
  critical: "var(--accent-red)",
  high: "var(--accent-amber)",
  medium: "var(--accent-blue)",
  low: "var(--text-muted)",
};

const priorityDot: Record<TaskPriority, string> = {
  critical: "●",
  high: "●",
  medium: "●",
  low: "○",
};

export function TaskListPane({ tasks, userId }: Props) {
  const [localTasks, setLocalTasks] = useState<TaskBrief[]>(tasks);
  const [completing, setCompleting] = useState<Set<string>>(new Set());

  const handleComplete = async (taskId: string) => {
    setCompleting((prev) => new Set(prev).add(taskId));
    try {
      await updateTask(taskId, { status: "done" });
      setLocalTasks((prev) => prev.filter((t) => t.id !== taskId));
    } catch {
      // Keep optimistic — server may be offline in dev
      setLocalTasks((prev) => prev.filter((t) => t.id !== taskId));
    } finally {
      setCompleting((prev) => { const s = new Set(prev); s.delete(taskId); return s; });
    }
  };

  const open = localTasks.filter((t) => t.status !== "done" && t.status !== "cancelled");

  return (
    <div className={styles.card} style={{ flex: 1, overflow: "hidden", display: "flex", flexDirection: "column" }}>
      <div className={styles.cardHeader}>
        <span className={styles.cardTitle}>
          <span className={styles.cardIcon} style={{ color: "var(--accent-blue)" }}>◇</span>
          Task List
        </span>
        <span className={styles.badge}>{open.length} open</span>
      </div>

      <div className={styles.scrollArea}>
        {open.length === 0 ? (
          <div className={styles.empty}>
            <span style={{ color: "var(--accent-green)", fontSize: 13 }}>✓ All clear — clean task list.</span>
          </div>
        ) : (
          open.map((task) => (
            <div key={task.id} className={styles.taskRow}>
              <button
                className={styles.completeBtn}
                onClick={() => handleComplete(task.id)}
                disabled={completing.has(task.id)}
                title="Mark done"
              >
                {completing.has(task.id) ? "…" : "○"}
              </button>
              <div style={{ flex: 1, minWidth: 0 }}>
                <p style={{ fontSize: 13, fontWeight: 500, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                  {task.title}
                </p>
                {task.due_at && (
                  <p style={{ fontSize: 11, color: new Date(task.due_at) < new Date() ? "var(--accent-red)" : "var(--text-muted)", marginTop: 2 }}>
                    Due {new Date(task.due_at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}
                  </p>
                )}
              </div>
              <span style={{ color: priorityColor[task.priority], fontSize: 14, flexShrink: 0 }}>
                {priorityDot[task.priority]}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
