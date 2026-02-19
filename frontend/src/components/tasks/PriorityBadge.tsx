/**
 * Priority Badge Component
 * Displays task priority with color-coded badge
 */

interface PriorityBadgeProps {
  priority: number;
  size?: 'sm' | 'md' | 'lg';
}

export const PriorityBadge: React.FC<PriorityBadgeProps> = ({ priority, size = 'md' }) => {
  const getPriorityLabel = (priority: number) => {
    switch (priority) {
      case 0: return 'Low';
      case 1: return 'Medium';
      case 2: return 'High';
      case 3: return 'Urgent';
      default: return 'Medium';
    }
  };

  const getPriorityColor = (priority: number) => {
    switch (priority) {
      case 0: return 'bg-gray-100 text-gray-700 border-gray-300';
      case 1: return 'bg-blue-100 text-blue-700 border-blue-300';
      case 2: return 'bg-orange-100 text-orange-700 border-orange-300';
      case 3: return 'bg-red-100 text-red-700 border-red-300 animate-pulse';
      default: return 'bg-blue-100 text-blue-700 border-blue-300';
    }
  };

  const getSizeClasses = (size: string) => {
    switch (size) {
      case 'sm': return 'px-2 py-0.5 text-xs';
      case 'md': return 'px-3 py-1 text-sm';
      case 'lg': return 'px-4 py-1.5 text-base';
      default: return 'px-3 py-1 text-sm';
    }
  };

  return (
    <span className={`inline-flex items-center font-medium rounded-full border ${getPriorityColor(priority)} ${getSizeClasses(size)}`}>
      {priority === 3 && (
        <svg className="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
        </svg>
      )}
      {getPriorityLabel(priority)}
    </span>
  );
};
