/**
 * Reminder Configuration Component
 * Configure task reminder settings
 */

import React from 'react';

interface ReminderConfigProps {
  datetime?: string;
  deliveryMethod?: 'in_app' | 'email';
  message?: string;
  onDateTimeChange: (datetime: string) => void;
  onDeliveryMethodChange: (method: 'in_app' | 'email') => void;
  onMessageChange: (message: string) => void;
}

export const ReminderConfig: React.FC<ReminderConfigProps> = ({
  datetime,
  deliveryMethod = 'in_app',
  message,
  onDateTimeChange,
  onDeliveryMethodChange,
  onMessageChange
}) => {
  return (
    <div className="space-y-4 p-4 bg-gray-50 rounded-lg">
      <h4 className="font-medium text-gray-900">Reminder Settings</h4>

      {/* Reminder DateTime */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Remind me at
        </label>
        <input
          type="datetime-local"
          value={datetime || ''}
          onChange={(e) => onDateTimeChange(e.target.value)}
          className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <p className="mt-1 text-xs text-gray-500">Set a specific date and time for the reminder</p>
      </div>

      {/* Delivery Method */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Delivery method
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="radio"
              name="deliveryMethod"
              value="in_app"
              checked={deliveryMethod === 'in_app'}
              onChange={(e) => onDeliveryMethodChange(e.target.value as 'in_app' | 'email')}
              className="h-4 w-4 text-blue-600 border-gray-300 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-700">In-app notification</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="deliveryMethod"
              value="email"
              checked={deliveryMethod === 'email'}
              onChange={(e) => onDeliveryMethodChange(e.target.value as 'in_app' | 'email')}
              className="h-4 w-4 text-blue-600 border-gray-300 focus:ring-blue-500"
            />
            <span className="ml-2 text-sm text-gray-700">Email (coming soon)</span>
          </label>
        </div>
      </div>

      {/* Custom Message */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Custom message (optional)
        </label>
        <input
          type="text"
          value={message || ''}
          onChange={(e) => onMessageChange(e.target.value)}
          placeholder="e.g., Don't forget to..."
          maxLength={255}
          className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <p className="mt-1 text-xs text-gray-500">Max 255 characters</p>
      </div>
    </div>
  );
};
