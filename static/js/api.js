export async function getProducts() {
  const response = await fetch('/api/products');
  if (!response.ok) throw new Error('Could not load products.');
  return response.json();
}

export async function getOffers() {
  const response = await fetch('/api/offers');
  if (!response.ok) throw new Error('Could not load offers.');
  return response.json();
}

export async function askBrewBuddy(message) {
  const response = await fetch('/api/chat', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || 'Brew Buddy is unavailable right now.');
  return payload;
}

export async function createSupportTicket(orderId, message) {
  const response = await fetch('/api/support/tickets', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ order_id: orderId, message }),
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || 'Could not create a support ticket.');
  return payload;
}
