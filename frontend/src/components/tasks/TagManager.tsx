/**
 * Tag Manager Component
 * Create, edit, and manage tags
 */

import React, { useState } from 'react';

interface Tag {
  id: string;
  name: string;
  color: string;
  taskCount?: number;
}

interface TagManagerProps {
  tags: Tag[];
  onCreateTag: (name: string, color: string) => Promise<void>;
  onDeleteTag: (tagId: string) => Promise<void>;
  onTagClick?: (tagId: string) => void;
}

export const TagManager: React.FC<TagManagerProps> = ({
  tags,
  onCreateTag,
  onDeleteTag,
  onTagClick
}) => {
  const [isCreating, setIsCreating] = useState(false);
  const [newTagName, setNewTagName] = useState('');
  const [newTagColor, setNewTagColor] = useState('#3B82F6');

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTagName.trim()) return;

    try {
      await onCreateTag(newTagName.trim(), newTagColor);
      setNewTagName('');
      setNewTagColor('#3B82F6');
      setIsCreating(false);
    } catch (error) {
      console.error('Failed to create tag:', error);
    }
  };

  const handleDelete = async (tagId: string) => {
    if (confirm('Are you sure you want to delete this tag? This will remove it from all tasks.')) {
      try {
        await onDeleteTag(tagId);
      } catch (error) {
        console.error('Failed to delete tag:', error);
      }
    }
  };

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Tags</h3>
        <button
          onClick={() => setIsCreating(!isCreating)}
          className="text-sm text-blue-600 hover:text-blue-800 font-medium"
        >
          {isCreating ? 'Cancel' : '+ New Tag'}
        </button>
      </div>

      {isCreating && (
        <form onSubmit={handleCreate} className="mb-4 p-3 bg-gray-50 rounded-lg space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tag Name
            </label>
            <input
              type="text"
              value={newTagName}
              onChange={(e) => setNewTagName(e.target.value)}
              placeholder="e.g., Work, Personal"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              maxLength={50}
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Color
            </label>
            <div className="flex items-center space-x-2">
              <input
                type="color"
                value={newTagColor}
                onChange={(e) => setNewTagColor(e.target.value)}
                className="h-10 w-10 rounded border border-gray-300 cursor-pointer"
              />
              <input
                type="text"
                value={newTagColor}
                onChange={(e) => setNewTagColor(e.target.value)}
                className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm font-mono"
                pattern="#[0-9A-Fa-f]{6}"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={!newTagName.trim()}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Create Tag
          </button>
        </form>
      )}

      <div className="space-y-2">
        {tags.map((tag) => (
          <div
            key={tag.id}
            className="flex items-center justify-between p-2 rounded-md hover:bg-gray-50 cursor-pointer"
            onClick={() => onTagClick?.(tag.id)}
          >
            <div className="flex items-center space-x-3">
              <div
                className="w-4 h-4 rounded-full"
                style={{ backgroundColor: tag.color }}
              />
              <span className="text-sm font-medium text-gray-900">{tag.name}</span>
              {tag.taskCount !== undefined && (
                <span className="text-xs text-gray-500">({tag.taskCount})</span>
              )}
            </div>
            <button
              onClick={(e) => {
                e.stopPropagation();
                handleDelete(tag.id);
              }}
              className="text-gray-400 hover:text-red-600 p-1"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        ))}

        {tags.length === 0 && (
          <p className="text-sm text-gray-500 text-center py-4">
            No tags yet. Create your first tag to organize tasks.
          </p>
        )}
      </div>
    </div>
  );
};
