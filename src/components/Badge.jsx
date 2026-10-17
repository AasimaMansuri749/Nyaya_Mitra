import React from 'react';

/**
 * Badge variants: 'primary' | 'accent' | 'info' | 'muted'
 */
export default function Badge({ children, variant = 'primary', className = '' }) {
  return (
    <span className={`badge badge-${variant} ${className}`}>
      {children}
    </span>
  );
}
