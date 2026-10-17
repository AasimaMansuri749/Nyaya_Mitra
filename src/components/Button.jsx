import React from 'react';

/**
 * Button variants: 'primary' | 'secondary' | 'accent' | 'ghost'
 * Size: 'sm' | 'md' | 'lg'
 */
export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  className = '',
  ...props
}) {
  const base = 'btn-' + variant;
  const sizes = {
    sm: 'text-sm px-4 py-2',
    md: '',
    lg: 'text-lg px-8 py-4',
  };
  return (
    <button className={`${base} ${sizes[size]} ${className}`} {...props}>
      {children}
    </button>
  );
}
