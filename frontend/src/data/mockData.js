export const tickets = [
  { id: 'RX-2048', customer: 'Aarav Mehta', initials: 'AM', subject: 'Order delivery delayed by 5 days', category: 'Delivery', priority: 'Critical', sentiment: 'Frustrated', status: 'Open', channel: 'Chat', time: '4 min ago', color: 'violet' },
  { id: 'RX-2047', customer: 'Priya Sharma', initials: 'PS', subject: 'Unable to complete online payment', category: 'Payments', priority: 'High', sentiment: 'Negative', status: 'In progress', channel: 'Email', time: '18 min ago', color: 'orange' },
  { id: 'RX-2046', customer: 'Kabir Patel', initials: 'KP', subject: 'Product received with damaged packaging', category: 'Product quality', priority: 'High', sentiment: 'Negative', status: 'Open', channel: 'Web', time: '32 min ago', color: 'blue' },
  { id: 'RX-2045', customer: 'Ananya Rao', initials: 'AR', subject: 'Request to update billing information', category: 'Account', priority: 'Low', sentiment: 'Neutral', status: 'Resolved', channel: 'Chat', time: '1 hr ago', color: 'pink' },
  { id: 'RX-2044', customer: 'Rohan Desai', initials: 'RD', subject: 'Refund status for returned item', category: 'Refund', priority: 'Medium', sentiment: 'Neutral', status: 'In progress', channel: 'Email', time: '2 hrs ago', color: 'green' },
];
export const trend = [
  { day: 'Mon', complaints: 42, resolved: 34 }, { day: 'Tue', complaints: 55, resolved: 43 },
  { day: 'Wed', complaints: 48, resolved: 40 }, { day: 'Thu', complaints: 70, resolved: 55 },
  { day: 'Fri', complaints: 61, resolved: 54 }, { day: 'Sat', complaints: 82, resolved: 68 },
  { day: 'Sun', complaints: 64, resolved: 57 },
];
export const weaknesses = [
  { name: 'Delivery delays', count: 128, percent: 82, change: '+18%', tone: 'purple' },
  { name: 'Payment failures', count: 86, percent: 61, change: '+9%', tone: 'orange' },
  { name: 'Product quality', count: 64, percent: 46, change: '-4%', tone: 'blue' },
  { name: 'Slow support response', count: 49, percent: 35, change: '+12%', tone: 'pink' },
];
