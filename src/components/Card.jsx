/**
 * Card.jsx — Reusable Card Container
 *
 * A simple wrapper that applies a consistent white-card style
 * (rounded corners, border, padding, shadow) to whatever content you put inside.
 *
 * Props:
 *   children  — any JSX/content to render inside the card
 *   className — extra CSS classes (optional, appended after the base card class)
 *   size      — 'sm' for a compact card, 'md' (default) for the standard card
 *   ...props  — any other HTML <div> attributes (e.g. onClick, id)
 *
 * Example usage:
 *   <Card>Hello World</Card>
 *   <Card size="sm" className="hover:shadow-lg">Small card</Card>
 */

import React from 'react';

export default function Card({ children, className = '', size = 'md', ...props }) {
  // Choose the CSS class based on the size prop.
  // 'card' and 'card-sm' are custom utility classes defined in index.css
  const cls = size === 'sm' ? 'card-sm' : 'card';

  return (
    // Spread ...props so callers can pass things like onClick, id, data-* etc.
    <div className={`${cls} ${className}`} {...props}>
      {children}
    </div>
  );
}
