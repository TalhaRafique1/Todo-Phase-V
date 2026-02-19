/**
 * Tags Hook
 * Manage tag operations
 */

import { useState, useEffect, useCallback } from 'react';
import { apiClient } from '../services/api';

interface Tag {
  id: string;
  user_id: string;
  name: string;
  color: string;
  task_count?: number;
  created_at: string;
}

export const useTags = () => {
  const [tags, setTags] = useState<Tag[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTags = useCallback(async (userId: string) => {
    if (!userId) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await apiClient.get(`/${userId}/tags`);
      setTags(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch tags');
      console.error('Failed to fetch tags:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  const createTag = useCallback(async (userId: string, name: string, color: string) => {
    try {
      const response = await apiClient.post(`/${userId}/tags`, { name, color });
      setTags(prev => [...prev, response.data]);
      return response.data;
    } catch (err: any) {
      const message = err.response?.data?.detail || 'Failed to create tag';
      setError(message);
      throw new Error(message);
    }
  }, []);

  const deleteTag = useCallback(async (userId: string, tagId: string) => {
    try {
      await apiClient.delete(`/${userId}/tags/${tagId}`);
      setTags(prev => prev.filter(tag => tag.id !== tagId));
    } catch (err: any) {
      const message = err.response?.data?.detail || 'Failed to delete tag';
      setError(message);
      throw new Error(message);
    }
  }, []);

  const updateTag = useCallback(async (userId: string, tagId: string, updates: Partial<Tag>) => {
    try {
      const response = await apiClient.put(`/${userId}/tags/${tagId}`, updates);
      setTags(prev => prev.map(tag => tag.id === tagId ? response.data : tag));
      return response.data;
    } catch (err: any) {
      const message = err.response?.data?.detail || 'Failed to update tag';
      setError(message);
      throw new Error(message);
    }
  }, []);

  return {
    tags,
    loading,
    error,
    fetchTags,
    createTag,
    deleteTag,
    updateTag
  };
};
