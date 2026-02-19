/**
 * Task Filters Component
 * Provides filtering options for task list
 */

import React from 'react';

interface TaskFiltersProps {
  priority?: number;
  tagId?: string;
  completed?: boolean;
  dueDateFrom?: string;
  dueDateTo?: string;
  onPriorityChange: (priority: number | undefined) => void;
  onTagChange: (tagId: string | undefined) => void;
  onCompletedChange: (completed: boolean | undefined) => void;
  onDueDateFromChange: (date: string | undefined) => void;
  onDueDateToChange: (date: string | undefined) => void;
  onClearFilters: () => void;
  tags?: Array<{ id: string; name: string; color: string }>;
}

export const TaskFilters: React.FC<TaskFiltersProps> = ({
  priority,
  tagId,
  completed,
  dueDateFrom,
  dueDateTo,
  onPriorityChange,
  onTagChange,
  onCompletedChange,
  onDueDateFromChange,
  onDueDateToChange,
  onClearFilters,
  tags = []
}) => {
  const hasActiveFilters = priority !== undefined || tagId !== undefined || completed !== undefined || dueDateFrom || dueDateTo;

  return (
    <div className="bg-white rounded-lg shadow p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900">Filters</h3>
        {hasActiveFilters && (
          <button
            onClick={onClearFilters}
            className="text-sm text-red-600 hover:text-red-800 font-medium"
          >
            Clear all
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {/* Priority Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Priority
          </label>
          <select
            value={priority ?? ''}
            onChange={(e) => onPriorityChange(e.target.value ? Number(e.target.value) : undefined)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Priorities</option>
            <option value="0">Low</option>
            <option value="1">Medium</option>
            <option value="2">High</option>
            <option value="3">Urgent</option>
          </select>
        </div>

        {/* Tag Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Tag
          </label>
          <select
            value={tagId ?? ''}
            onChange={(e) => onTagChange(e.target.value || undefined)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Tags</option>
            {tags.map((tag) => (
              <option key={tag.id} value={tag.id}>
                {tag.name}
              </option>
            ))}
          </select>
        </div>

        {/* Status Filter */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Status
          </label>
          <select
            value={completed ?? ''}
            onChange={(e) => {
              const value = e.target.value;
              onCompletedChange(value === '' ? undefined : value === 'true');
            }}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All</option>
            <option value="false">Incomplete</option>
            <option value="true">Completed</option>
          </select>
        </div>

        {/* Due Date From */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Due Date From
          </label>
          <input
            type="date"
            value={dueDateFrom ?? ''}
            onChange={(e) => onDueDateFromChange(e.target.value || undefined)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Due Date To */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Due Date To
          </label>
          <input
            type="date"
            value={dueDateTo ?? ''}
            onChange={(e) => onDueDateToChange(e.target.value || undefined)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>
    </div>
  );
};
