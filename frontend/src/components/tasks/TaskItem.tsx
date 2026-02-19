'use client';

import React, { useState } from 'react';
import { Task } from '../../types';
import { Button } from '../ui/Button';
import { PriorityBadge } from './PriorityBadge';
import { EditTaskForm } from './EditTaskForm';

interface TaskItemProps {
  task: Task;
  onToggleCompletion: (id: string) => void;
  onDelete: (id: string) => void;
  onUpdate: (id: string, data: Partial<Task>) => void;
}

export const TaskItem: React.FC<TaskItemProps> = ({
  task,
  onToggleCompletion,
  onDelete,
  onUpdate,
}) => {
  const [isEditing, setIsEditing] = useState(false);

  const handleUpdate = (data: Partial<Task>) => {
    onUpdate(task.id, data);
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return null;
    const date = new Date(dateString);
    const now = new Date();
    const isOverdue = date < now && !task.completed;
    
    return (
      <span className={`flex items-center text-xs ${isOverdue ? 'text-red-600 font-medium' : 'text-gray-500'}`}>
        <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        {isOverdue && 'Overdue: '}
        {date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
      </span>
    );
  };

  return (
    <div className={`group relative rounded-xl border-2 transition-all duration-300 overflow-hidden ${
      task.completed
        ? 'bg-gradient-to-r from-green-50 to-emerald-50 border-green-200 hover:border-green-300'
        : 'bg-white border-purple-100 hover:border-purple-300 hover:shadow-lg'
    }`}>
      {/* Decorative corner element */}
      <div className={`absolute top-0 right-0 w-24 h-24 rounded-bl-full opacity-5 transition-opacity duration-300 ${
        task.completed
          ? 'bg-gradient-to-br from-green-400 to-emerald-400'
          : 'bg-gradient-to-br from-purple-400 to-indigo-400 group-hover:opacity-10'
      }`}></div>

      <div className="relative z-10 p-5">
        {isEditing ? (
          <EditTaskForm
            task={task}
            onSubmit={handleUpdate}
            onCancel={handleCancelEdit}
          />
        ) : (
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-start space-x-4 flex-1 min-w-0">
              {/* Custom Checkbox */}
              <button
                onClick={() => onToggleCompletion(task.id)}
                className={`mt-1 flex-shrink-0 w-6 h-6 rounded-lg border-2 transition-all duration-300 flex items-center justify-center ${
                  task.completed
                    ? 'bg-gradient-to-r from-green-500 to-emerald-500 border-green-500'
                    : 'border-purple-300 hover:border-purple-500 hover:bg-purple-50'
                }`}
              >
                {task.completed && (
                  <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                  </svg>
                )}
              </button>

              <div className="flex-1 min-w-0 space-y-2">
                {/* Title and Priority Row */}
                <div className="flex items-start justify-between gap-2">
                  <h3 className={`font-semibold text-lg transition-all duration-300 ${
                    task.completed
                      ? 'line-through text-gray-500'
                      : 'text-gray-900'
                  }`}>
                    {task.title}
                  </h3>
                  {task.priority !== undefined && task.priority !== 1 && (
                    <PriorityBadge priority={task.priority} size="sm" />
                  )}
                </div>

                {/* Description */}
                {task.description && (
                  <p className={`text-sm transition-all duration-300 ${
                    task.completed ? 'text-gray-400' : 'text-gray-600'
                  }`}>
                    {task.description}
                  </p>
                )}

                {/* Meta Row: Due Date and Tags */}
                <div className="flex items-center flex-wrap gap-3">
                  {/* Due Date */}
                  {task.dueDate && formatDate(task.dueDate)}

                  {/* Tags */}
                  {task.tags && task.tags.length > 0 && (
                    <div className="flex items-center flex-wrap gap-1">
                      {task.tags.map((tag) => (
                        <span
                          key={tag.id}
                          className="px-2 py-0.5 rounded-full text-xs font-medium"
                          style={{
                            backgroundColor: `${tag.color}20`,
                            color: tag.color,
                          }}
                        >
                          {tag.name}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setIsEditing(true)}
                className="text-blue-600 hover:text-blue-800 hover:bg-blue-50"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => onDelete(task.id)}
                className="text-red-600 hover:text-red-800 hover:bg-red-50"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
