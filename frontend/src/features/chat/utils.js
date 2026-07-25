// Chat feature utility helper functions

/**
 * Format timestamp for message presentation.
 * @param {string|Date} timestamp
 * @returns {string}
 */
export const formatMessageTime = (timestamp) => {
  if (!timestamp) return '';
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

/**
 * Group messages by date.
 * @param {Array} messages
 * @returns {Object}
 */
export const groupMessagesByDate = (messages) => {
  return messages.reduce((groups, message) => {
    const date = new Date(message.createdAt).toLocaleDateString();
    if (!groups[date]) {
      groups[date] = [];
    }
    groups[date].push(message);
    return groups;
  }, {});
};
