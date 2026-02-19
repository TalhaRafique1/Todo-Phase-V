import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { RecurrenceConfig } from './RecurrenceConfig';
import { ReminderConfig } from './ReminderConfig';
import { Tag } from '@/types';

const taskSchema = z.object({
  title: z.string().min(1, 'Title is required').max(255, 'Title must be less than 255 characters'),
  description: z.string().optional(),
  priority: z.number().min(0).max(3).default(1),
  dueDate: z.string().optional(),
  tagIds: z.array(z.string()).optional(),
  recurrence: z.object({
    frequency: z.enum(['DAILY', 'WEEKLY', 'MONTHLY', 'YEARLY']).optional(),
    interval: z.number().min(1).default(1),
    daysOfWeek: z.array(z.number()).optional(),
    dayOfMonth: z.number().min(1).max(31).optional(),
    monthOfYear: z.number().min(1).max(12).optional(),
    endDate: z.string().optional(),
  }).optional(),
  reminder: z.object({
    datetime: z.string().optional(),
    deliveryMethod: z.enum(['in_app', 'email']).default('in_app'),
    message: z.string().optional(),
  }).optional(),
});

type TaskFormData = z.infer<typeof taskSchema>;

interface CreateTaskFormProps {
  onSubmit: (data: TaskFormData) => void;
  loading?: boolean;
  error?: string;
  tags?: Tag[];
}

export const CreateTaskForm: React.FC<CreateTaskFormProps> = ({ onSubmit, loading, error, tags = [] }) => {
  const [showRecurrence, setShowRecurrence] = useState(false);
  const [showReminder, setShowReminder] = useState(false);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
    watch,
    setValue,
  } = useForm<TaskFormData>({
    resolver: zodResolver(taskSchema),
    defaultValues: {
      priority: 1,
      tagIds: [],
    },
  });

  const onFormSubmit = (data: TaskFormData) => {
    onSubmit({
      ...data,
      tagIds: selectedTags,
    });
    reset();
    setSelectedTags([]);
    setShowRecurrence(false);
    setShowReminder(false);
  };

  const toggleTag = (tagId: string) => {
    setSelectedTags(prev =>
      prev.includes(tagId)
        ? prev.filter(id => id !== tagId)
        : [...prev, tagId]
    );
  };

  return (
    <form onSubmit={handleSubmit(onFormSubmit)}>
      <div className="space-y-4">
        {/* Title and Description */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <Input
              label="Task Title *"
              placeholder="What needs to be done?"
              {...register('title')}
              error={errors.title?.message}
            />
          </div>
          <div>
            <Input
              label="Description (Optional)"
              placeholder="Add details..."
              {...register('description')}
            />
          </div>
        </div>

        {/* Priority */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Priority
          </label>
          <div className="grid grid-cols-4 gap-2">
            {[
              { value: 0, label: 'Low', color: 'bg-gray-100 hover:bg-gray-200 border-gray-300' },
              { value: 1, label: 'Medium', color: 'bg-blue-100 hover:bg-blue-200 border-blue-300' },
              { value: 2, label: 'High', color: 'bg-orange-100 hover:bg-orange-200 border-orange-300' },
              { value: 3, label: 'Urgent', color: 'bg-red-100 hover:bg-red-200 border-red-300' },
            ].map((option) => (
              <button
                key={option.value}
                type="button"
                onClick={() => setValue('priority', option.value)}
                className={`p-3 rounded-lg border-2 font-medium transition-all ${
                  watch('priority') === option.value
                    ? `${option.color} border-current ring-2 ring-offset-2 ring-purple-500`
                    : 'bg-white border-gray-200 hover:border-gray-300'
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
          {errors.priority && (
            <p className="mt-1 text-sm text-red-600">{errors.priority.message}</p>
          )}
        </div>

        {/* Due Date */}
        <div>
          <Input
            label="Due Date (Optional)"
            type="datetime-local"
            {...register('dueDate')}
            error={errors.dueDate?.message}
          />
        </div>

        {/* Tags */}
        {tags.length > 0 && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Tags
            </label>
            <div className="flex flex-wrap gap-2">
              {tags.map((tag) => (
                <button
                  key={tag.id}
                  type="button"
                  onClick={() => toggleTag(tag.id)}
                  className={`px-3 py-1.5 rounded-full text-sm font-medium transition-all ${
                    selectedTags.includes(tag.id)
                      ? 'ring-2 ring-offset-2 ring-purple-500'
                      : 'opacity-70 hover:opacity-100'
                  }`}
                  style={{
                    backgroundColor: selectedTags.includes(tag.id) ? tag.color : `${tag.color}20`,
                    color: selectedTags.includes(tag.id) ? '#fff' : tag.color,
                    border: `2px solid ${tag.color}`,
                  }}
                >
                  {tag.name}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Recurrence Toggle */}
        <div>
          <button
            type="button"
            onClick={() => setShowRecurrence(!showRecurrence)}
            className="text-sm text-purple-600 hover:text-purple-800 font-medium flex items-center"
          >
            <svg className={`w-4 h-4 mr-1 transition-transform ${showRecurrence ? 'rotate-90' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
            {showRecurrence ? 'Hide' : 'Add'} Recurrence Settings
          </button>
          {showRecurrence && (
            <div className="mt-3 animate-slideUp">
              <RecurrenceConfig
                frequency={watch('recurrence')?.frequency}
                interval={watch('recurrence')?.interval}
                daysOfWeek={watch('recurrence')?.daysOfWeek}
                dayOfMonth={watch('recurrence')?.dayOfMonth}
                monthOfYear={watch('recurrence')?.monthOfYear}
                endDate={watch('recurrence')?.endDate}
                onFrequencyChange={(freq) => setValue('recurrence', { ...watch('recurrence'), frequency: freq as any })}
                onIntervalChange={(interval) => setValue('recurrence', { ...watch('recurrence'), interval })}
                onDaysOfWeekChange={(days) => setValue('recurrence', { ...watch('recurrence'), daysOfWeek: days })}
                onDayOfMonthChange={(day) => setValue('recurrence', { ...watch('recurrence'), dayOfMonth: day })}
                onMonthOfYearChange={(month) => setValue('recurrence', { ...watch('recurrence'), monthOfYear: month })}
                onEndDateChange={(date) => setValue('recurrence', { ...watch('recurrence'), endDate: date })}
              />
            </div>
          )}
        </div>

        {/* Reminder Toggle */}
        <div>
          <button
            type="button"
            onClick={() => setShowReminder(!showReminder)}
            className="text-sm text-purple-600 hover:text-purple-800 font-medium flex items-center"
          >
            <svg className={`w-4 h-4 mr-1 transition-transform ${showReminder ? 'rotate-90' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
            {showReminder ? 'Hide' : 'Add'} Reminder Settings
          </button>
          {showReminder && (
            <div className="mt-3 animate-slideUp">
              <ReminderConfig
                datetime={watch('reminder')?.datetime}
                deliveryMethod={watch('reminder')?.deliveryMethod}
                message={watch('reminder')?.message}
                onDateTimeChange={(datetime) => setValue('reminder', { ...watch('reminder'), datetime })}
                onDeliveryMethodChange={(method) => setValue('reminder', { ...watch('reminder'), deliveryMethod: method })}
                onMessageChange={(message) => setValue('reminder', { ...watch('reminder'), message })}
              />
            </div>
          )}
        </div>

        {/* Submit Button */}
        <div className="flex items-center justify-end space-x-3 pt-4 border-t border-gray-100">
          <Button
            type="button"
            variant="outline"
            onClick={() => reset()}
          >
            Clear
          </Button>
          <Button
            type="submit"
            loading={loading}
            size="lg"
            className="bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700"
          >
            {loading ? 'Creating...' : 'Create Task'}
          </Button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm flex items-start animate-slideDown">
          <svg className="w-5 h-5 mr-2 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
          </svg>
          <span>{error}</span>
        </div>
      )}
    </form>
  );
};
