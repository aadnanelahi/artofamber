import React from 'react';
import { cn, getStatusColor } from '../../lib/utils';

const Badge = ({ children, status, className, ...props }) => {
  return (
    <span
      className={cn(
        'inline-flex items-center px-2.5 py-0.5 rounded-md text-xs font-medium border',
        status ? getStatusColor(status) : 'bg-stone-100 text-stone-700 border-stone-200',
        className
      )}
      {...props}
    >
      {children}
    </span>
  );
};

export default Badge;
