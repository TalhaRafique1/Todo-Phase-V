/**
 * Recurrence Configuration Component
 * Configure recurring task settings
 */

import React from 'react';

interface RecurrenceConfigProps {
  frequency?: string;
  interval?: number;
  daysOfWeek?: number[];
  dayOfMonth?: number;
  monthOfYear?: number;
  endDate?: string;
  onFrequencyChange: (frequency: string) => void;
  onIntervalChange: (interval: number) => void;
  onDaysOfWeekChange: (days: number[]) => void;
  onDayOfMonthChange: (day: number | undefined) => void;
  onMonthOfYearChange: (month: number | undefined) => void;
  onEndDateChange: (date: string | undefined) => void;
}

export const RecurrenceConfig: React.FC<RecurrenceConfigProps> = ({
  frequency,
  interval = 1,
  daysOfWeek = [],
  dayOfMonth,
  monthOfYear,
  endDate,
  onFrequencyChange,
  onIntervalChange,
  onDaysOfWeekChange,
  onDayOfMonthChange,
  onMonthOfYearChange,
  onEndDateChange
}) => {
  const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const monthNames = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];

  const toggleDayOfWeek = (day: number) => {
    const newDays = daysOfWeek.includes(day)
      ? daysOfWeek.filter(d => d !== day)
      : [...daysOfWeek, day];
    onDaysOfWeekChange(newDays);
  };

  return (
    <div className="space-y-4 p-4 bg-gray-50 rounded-lg">
      <h4 className="font-medium text-gray-900">Recurrence Settings</h4>

      {/* Frequency */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Repeat
        </label>
        <select
          value={frequency || ''}
          onChange={(e) => onFrequencyChange(e.target.value)}
          className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Does not repeat</option>
          <option value="DAILY">Daily</option>
          <option value="WEEKLY">Weekly</option>
          <option value="MONTHLY">Monthly</option>
          <option value="YEARLY">Yearly</option>
        </select>
      </div>

      {frequency && (
        <>
          {/* Interval */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Every
            </label>
            <div className="flex items-center space-x-2">
              <input
                type="number"
                min="1"
                max="365"
                value={interval}
                onChange={(e) => onIntervalChange(Number(e.target.value))}
                className="w-20 rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-600">
                {frequency === 'DAILY' && interval === 1 && 'day'}
                {frequency === 'DAILY' && interval > 1 && 'days'}
                {frequency === 'WEEKLY' && interval === 1 && 'week'}
                {frequency === 'WEEKLY' && interval > 1 && 'weeks'}
                {frequency === 'MONTHLY' && interval === 1 && 'month'}
                {frequency === 'MONTHLY' && interval > 1 && 'months'}
                {frequency === 'YEARLY' && interval === 1 && 'year'}
                {frequency === 'YEARLY' && interval > 1 && 'years'}
              </span>
            </div>
          </div>

          {/* Weekly: Days of week */}
          {frequency === 'WEEKLY' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                On
              </label>
              <div className="flex space-x-2">
                {dayNames.map((name, index) => (
                  <button
                    key={index}
                    type="button"
                    onClick={() => toggleDayOfWeek(index)}
                    className={`w-10 h-10 rounded-full text-sm font-medium transition-colors ${
                      daysOfWeek.includes(index)
                        ? 'bg-blue-600 text-white'
                        : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
                    }`}
                  >
                    {name.charAt(0)}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Monthly: Day of month */}
          {frequency === 'MONTHLY' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                On day
              </label>
              <select
                value={dayOfMonth || ''}
                onChange={(e) => onDayOfMonthChange(e.target.value ? Number(e.target.value) : undefined)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Same day as created</option>
                {Array.from({ length: 31 }, (_, i) => i + 1).map(day => (
                  <option key={day} value={day}>
                    Day {day}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* Yearly: Month */}
          {frequency === 'YEARLY' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                In
              </label>
              <select
                value={monthOfYear || ''}
                onChange={(e) => onMonthOfYearChange(e.target.value ? Number(e.target.value) : undefined)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Same month as created</option>
                {monthNames.map((name, index) => (
                  <option key={index} value={index + 1}>
                    {name}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* End date */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              End recurrence
            </label>
            <input
              type="date"
              value={endDate || ''}
              onChange={(e) => onEndDateChange(e.target.value || undefined)}
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="mt-1 text-xs text-gray-500">Leave empty for no end date</p>
          </div>
        </>
      )}
    </div>
  );
};
