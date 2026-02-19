'use client';

import React, { useState } from 'react';
import { useTasks } from '../../hooks/useTasks';
import { useAuth } from '../../hooks/useAuth';
import { TaskList } from '../../components/tasks/TaskList';
import { CreateTaskForm } from '../../components/tasks/CreateTaskForm';
import { TaskFilters } from '../../components/tasks/TaskFilters';
import { TaskSort } from '../../components/tasks/TaskSort';
import { SearchBar } from '../../components/tasks/SearchBar';
import { TagManager } from '../../components/tasks/TagManager';
import { LoadingSpinner } from '../../components/ui/LoadingSpinner';
import { Button } from '../../components/ui/Button';
import { Task, Tag, TaskFilters as TaskFiltersType } from '../../types';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { apiClient } from '../../services/api';

const DashboardPage = () => {
  const router = useRouter();
  const { user, logout } = useAuth();
  const {
    tasks,
    loading,
    error,
    createTask,
    updateTask,
    deleteTask,
    toggleTaskCompletion,
    fetchTags
  } = useTasks();

  const [formLoading, setFormLoading] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [showTags, setShowTags] = useState(false);
  const [tags, setTags] = useState<Tag[]>([]);
  const [filters, setFilters] = useState<TaskFiltersType>({
    sortBy: 'created_at',
    sortOrder: 'desc',
    page: 1,
    pageSize: 20
  });

  React.useEffect(() => {
    if (user) {
      fetchTags(user.id).then(setTags);
    }
  }, [user, fetchTags]);

  const handleCreateTask = async (data: Partial<Task>) => {
    setFormLoading(true);
    try {
      await createTask(data);
    } finally {
      setFormLoading(false);
    }
  };

  const handleToggleCompletion = async (id: string) => {
    await toggleTaskCompletion(id);
  };

  const handleDeleteTask = async (id: string) => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      await deleteTask(id);
    }
  };

  const handleUpdateTask = async (id: string, data: Partial<Task>) => {
    await updateTask(id, data);
  };

  const handleSearch = (query: string) => {
    setFilters(prev => ({ ...prev, search: query }));
  };

  const handleCreateTag = async (name: string, color: string) => {
    if (!user) return;
    try {
      const response = await apiClient.post(`/${user.id}/tags`, { name, color });
      setTags(prev => [...prev, response.data]);
    } catch (error) {
      console.error('Failed to create tag:', error);
    }
  };

  const handleDeleteTag = async (tagId: string) => {
    if (!user) return;
    try {
      await apiClient.delete(`/${user.id}/tags/${tagId}`);
      setTags(prev => prev.filter(tag => tag.id !== tagId));
    } catch (error) {
      console.error('Failed to delete tag:', error);
    }
  };

  if (loading && tasks.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-white to-indigo-50 relative overflow-hidden">
      {/* Decorative Background Elements */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
        <div className="absolute top-40 left-20 w-96 h-96 bg-purple-300 rounded-full mix-blend-multiply filter blur-xl opacity-10 animate-float"></div>
        <div className="absolute bottom-40 right-20 w-96 h-96 bg-indigo-300 rounded-full mix-blend-multiply filter blur-xl opacity-10 animate-float" style={{ animationDelay: '2s' }}></div>
      </div>

      {/* Header */}
      <header className="glass border-b border-purple-100 relative z-10 animate-slideDown">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div>
              <h1 className="text-3xl font-bold gradient-text mb-1">My Tasks</h1>
              <p className="text-gray-600">Manage your tasks and stay productive</p>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/chat">
                <Button variant="primary" size="sm" className="group">
                  <svg className="w-4 h-4 mr-2 group-hover:rotate-12 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                  </svg>
                  AI Chat
                </Button>
              </Link>
              <div className="hidden sm:flex items-center space-x-3 px-4 py-2 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-lg border border-purple-200">
                <div className="w-10 h-10 rounded-full bg-gradient-to-r from-purple-600 to-indigo-600 flex items-center justify-center text-white font-bold">
                  {user?.email?.charAt(0).toUpperCase()}
                </div>
                <div>
                  <p className="text-sm font-semibold text-gray-900">{user?.email?.split('@')[0]}</p>
                  <p className="text-xs text-gray-600">{user?.email}</p>
                </div>
              </div>
              <Button variant="outline" onClick={logout} size="sm">
                Logout
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto py-8 sm:px-6 lg:px-8 relative z-10">
        <div className="px-4 sm:px-0 space-y-6">
          {/* Control Bar */}
          <div className="bg-white rounded-2xl shadow-xl border border-purple-100 p-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex-1 min-w-[200px]">
                <SearchBar onSearch={handleSearch} placeholder="Search tasks..." />
              </div>
              <div className="flex items-center space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setShowFilters(!showFilters)}
                  className={showFilters ? 'bg-purple-50 border-purple-300' : ''}
                >
                  <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                  </svg>
                  Filters
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setShowTags(!showTags)}
                  className={showTags ? 'bg-purple-50 border-purple-300' : ''}
                >
                  <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
                  </svg>
                  Tags
                </Button>
                <TaskSort
                  sortBy={filters.sortBy || 'created_at'}
                  sortOrder={filters.sortOrder || 'desc'}
                  onSortByChange={(sortBy) => setFilters(prev => ({ ...prev, sortBy }))}
                  onSortOrderChange={(sortOrder) => setFilters(prev => ({ ...prev, sortOrder }))}
                />
              </div>
            </div>

            {/* Filters Panel */}
            {showFilters && (
              <div className="mt-4 pt-4 border-t border-gray-100 animate-slideUp">
                <TaskFilters
                  priority={filters.priority}
                  tagId={filters.tagId}
                  completed={filters.completed}
                  onPriorityChange={(priority) => setFilters(prev => ({ ...prev, priority }))}
                  onTagChange={(tagId) => setFilters(prev => ({ ...prev, tagId }))}
                  onCompletedChange={(completed) => setFilters(prev => ({ ...prev, completed }))}
                  onClearFilters={() => setFilters({ sortBy: 'created_at', sortOrder: 'desc', page: 1, pageSize: 20 })}
                  tags={tags}
                />
              </div>
            )}

            {/* Tags Panel */}
            {showTags && (
              <div className="mt-4 pt-4 border-t border-gray-100 animate-slideUp">
                <TagManager
                  tags={tags}
                  onCreateTag={handleCreateTag}
                  onDeleteTag={handleDeleteTag}
                  onTagClick={(tagId) => setFilters(prev => ({ ...prev, tagId }))}
                />
              </div>
            )}
          </div>

          {/* Create Task Section */}
          <div className="bg-white rounded-2xl shadow-xl border border-purple-100 p-6 sm:p-8">
            <div className="flex items-center mb-6">
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center mr-4 shadow-lg">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">Create New Task</h2>
                <p className="text-sm text-gray-600">Add a new task with priority, due date, and tags</p>
              </div>
            </div>
            <CreateTaskForm
              onSubmit={handleCreateTask}
              loading={formLoading}
              error={error || undefined}
              tags={tags}
            />
          </div>

          {/* Tasks List Section */}
          <div className="bg-white rounded-2xl shadow-xl border border-purple-100 overflow-hidden">
            <div className="px-6 py-5 sm:px-8 border-b border-purple-100 bg-gradient-to-r from-purple-50 to-indigo-50">
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center mr-3 shadow-lg">
                    <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                    </svg>
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-gray-900">Your Tasks</h3>
                    <p className="text-sm text-gray-600">{tasks.length} {tasks.length === 1 ? 'task' : 'tasks'} total</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-semibold">
                    {tasks.filter(t => t.completed).length} completed
                  </span>
                  <span className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm font-semibold">
                    {tasks.filter(t => !t.completed).length} pending
                  </span>
                </div>
              </div>
            </div>
            <div className="px-6 py-6 sm:p-8">
              <TaskList
                tasks={tasks}
                loading={loading}
                error={error}
                onToggleCompletion={handleToggleCompletion}
                onDelete={handleDeleteTask}
                onUpdate={handleUpdateTask}
              />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default DashboardPage;
