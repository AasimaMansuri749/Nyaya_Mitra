/**
 * main.jsx — Entry Point of the React Application
 *
 * This is the very first file that runs when the app starts.
 * It finds the <div id="root"> in index.html and mounts (renders) our
 * entire React app inside it.
 *
 * React.StrictMode is a development helper that highlights potential
 * problems in the app (it does NOT affect the production build).
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'   // The root component that holds all pages
import './index.css'          // Global styles (Tailwind + custom CSS classes)

// Find the HTML element with id="root" and render our React app into it
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
