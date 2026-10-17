import React from 'react';

/**
 * Card component — wraps content in a rounded-lg card with soft border
 * size: 'sm' | 'md' (default md)
 */
export default function Card({ children, className = '', size = 'md', ...props }) {
  const cls = size === 'sm' ? 'card-sm' : 'card';
  return (
    <div className={`${cls} ${className}`} {...props}>
      {children}
    </div>
  );
}
