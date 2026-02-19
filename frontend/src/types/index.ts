// User type definition
export interface User {
  id: string;
  email: string;
  name?: string;
  createdAt: string;
  updatedAt: string;
}

// Task type definition - Extended with advanced features
export interface Task {
  id: string;
  title: string;
  description?: string;
  completed: boolean;
  priority: number; // 0=Low, 1=Medium, 2=High, 3=Urgent
  dueDate?: string;
  userId: string;
  createdAt: string;
  updatedAt: string;
  tags?: Tag[];
  recurrenceRule?: RecurrenceRule;
  reminders?: Reminder[];
}

// Tag type definition
export interface Tag {
  id: string;
  name: string;
  color: string;
  taskCount?: number;
  createdAt: string;
}

// Recurrence Rule type
export interface RecurrenceRule {
  id: string;
  frequency: 'DAILY' | 'WEEKLY' | 'MONTHLY' | 'YEARLY';
  interval: number;
  daysOfWeek?: number[];
  dayOfMonth?: number;
  monthOfYear?: number;
  endDate?: string;
}

// Reminder type
export interface Reminder {
  id: string;
  datetime: string;
  deliveryMethod: 'in_app' | 'email';
  message?: string;
  isSent: boolean;
}

// API Response types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
}

export interface AuthResponse {
  success: boolean;
  user?: User;
  token?: string;
  message?: string;
  error?: string;
}

// Form data types
export interface LoginFormData {
  email: string;
  password: string;
}

export interface SignupFormData {
  email: string;
  password: string;
  name?: string;
}

export interface TaskFormData {
  title: string;
  description?: string;
  priority?: number;
  dueDate?: string;
  tagIds?: string[];
  recurrence?: {
    frequency: string;
    interval: number;
    daysOfWeek?: number[];
    dayOfMonth?: number;
    monthOfYear?: number;
    endDate?: string;
  };
  reminder?: {
    datetime: string;
    deliveryMethod: 'in_app' | 'email';
    message?: string;
  };
}

// Filter and sort types
export interface TaskFilters {
  priority?: number;
  tagId?: string;
  completed?: boolean;
  dueDateFrom?: string;
  dueDateTo?: string;
  search?: string;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
  page?: number;
  pageSize?: number;
}