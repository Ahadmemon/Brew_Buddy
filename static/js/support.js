const orderResults = document.querySelector('#order-results');
const ticketList = document.querySelector('#ticket-list');
const resolvedTicketList = document.querySelector('#resolved-ticket-list');
const flagList = document.querySelector('#flag-list');
const orderQuery = document.querySelector('#order-query');
let searchDebounce;
let activeSearch;

document.addEventListener('click', (event) => {
  const link = event.target.closest('a[href]');
  if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const destination = new URL(link.href, window.location.href);
  if (destination.origin !== window.location.origin || destination.pathname === window.location.pathname || link.target || link.hasAttribute('download')) return;
  event.preventDefault();
  document.documentElement.classList.add('is-leaving');
  const delay = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 180;
  window.setTimeout(() => window.location.assign(destination.href), delay);
});

window.addEventListener('pageshow', () => document.documentElement.classList.remove('is-leaving'));

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function dateLabel(value) {
  const parsed = new Date(value);
  return Number.isNaN(parsed.valueOf()) ? value : parsed.toLocaleString();
}

async function requestJSON(url, options = {}) {
  const response = await fetch(url, options);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || 'The support service could not complete that request.');
  return payload;
}

function renderOrders(orders) {
  orderResults.replaceChildren();
  if (!orders.length) {
    orderResults.append(element('p', 'support-empty', 'No matches found. Try another part of the name, phone, order ID, or AWB.'));
    return;
  }
  const customers = new Map();
  orders.forEach((order) => {
    if (!customers.has(order.customer_phone)) customers.set(order.customer_phone, []);
    customers.get(order.customer_phone).push(order);
  });
  customers.forEach((customerOrders) => {
    const first = customerOrders[0];
    orderResults.append(element('h3', 'support-result-title', `${first.customer_name} · ${first.customer_phone}`));
    const table = element('div', 'table-responsive');
    const rows = element('table', 'table support-order-table');
    const head = element('thead');
    const headerRow = element('tr');
    ['Order', 'Placed', 'Status', 'Courier / AWB', 'Items', 'Total'].forEach((label) => headerRow.append(element('th', '', label)));
    head.append(headerRow);
    const body = element('tbody');
    customerOrders.forEach((order) => {
      const row = element('tr');
      [order.order_id, dateLabel(order.created_at), order.status, [order.courier, order.awb].filter(Boolean).join(' · ') || 'Not shipped', order.items, `₹${Number(order.total).toLocaleString('en-IN')}`].forEach((value) => row.append(element('td', '', value)));
      body.append(row);
    });
    rows.append(head, body); table.append(rows); orderResults.append(table);
  });
}

function renderTickets(tickets, resolved = false) {
  const list = resolved ? resolvedTicketList : ticketList;
  document.querySelector(resolved ? '#resolved-ticket-count' : '#ticket-count').textContent = String(tickets.length);
  list.replaceChildren();
  if (!tickets.length) {
    list.append(element('p', 'support-empty', resolved ? 'No resolved tickets yet.' : 'No open tickets right now.'));
    return;
  }
  tickets.forEach((ticket) => {
    const card = element('article', `support-ticket${ticket.multiple_open_tickets ? ' has-ticket-flag' : ''}`);
    const top = element('div', 'support-ticket-top');
    const title = element('div');
    title.append(element('h3', '', `${ticket.ticket_id} · ${ticket.latest_order?.customer_name || ticket.customer_phone}`));
    title.append(element('p', 'support-ticket-meta', `${ticket.channel} · ${dateLabel(ticket.created_at)} · ${ticket.customer_phone}`));
    top.append(title);
    if (resolved) top.append(element('span', 'support-flag-pill', 'Resolved'));
    else if (ticket.multiple_open_tickets) top.append(element('span', 'support-flag-pill', 'Multiple open tickets'));
    card.append(top);
    card.append(element('p', 'support-customer-message', `Customer: ${ticket.message}`));
    const requested = ticket.requested_order;
    const latest = ticket.latest_order;
    card.append(element('p', 'support-latest-order', requested ? `Ticket order ${requested.order_id}: ${requested.status}${requested.awb ? ` · ${requested.courier} ${requested.awb}` : ''}` : 'No matching order recorded on this ticket.'));
    if (latest && latest.order_id !== requested?.order_id) card.append(element('p', 'support-latest-order', `Latest customer order: ${latest.order_id} · ${latest.status}`));
    const actions = element('div', 'support-ticket-actions');
    if (!resolved) {
      const label = element('label', 'support-reply-label', 'Suggested reply (editable)');
      const textarea = element('textarea', 'form-control support-reply');
      textarea.value = ticket.suggested_reply;
      textarea.setAttribute('aria-label', `Editable suggested reply for ${ticket.ticket_id}`);
      label.append(textarea); card.append(label);
      const copy = element('button', 'btn btn-outline-forest', 'Copy reply'); copy.type = 'button';
      copy.addEventListener('click', async () => {
        try { await navigator.clipboard.writeText(textarea.value); copy.textContent = 'Copied'; }
        catch { textarea.focus(); textarea.select(); copy.textContent = 'Select and copy'; }
      });
      actions.append(copy);
    }
    const toggle = element('button', resolved ? 'btn btn-outline-forest' : 'btn btn-forest', resolved ? 'Mark not resolved' : 'Mark resolved'); toggle.type = 'button';
    toggle.addEventListener('click', async () => {
      const action = resolved ? 'reopen' : 'resolve';
      const confirmation = resolved
        ? `Reopen ticket ${ticket.ticket_id}? It will return to the open queue.`
        : `Mark ticket ${ticket.ticket_id} as resolved? You can reopen it later if this was a mistake.`;
      if (!window.confirm(confirmation)) return;
      toggle.disabled = true;
      try { await requestJSON(`/api/support/tickets/${encodeURIComponent(ticket.ticket_id)}/${action}`, { method: 'POST' }); await refreshSupport(); }
      catch (error) { toggle.disabled = false; window.alert(error.message); }
    });
    actions.append(toggle); card.append(actions); list.append(card);
  });
}

function renderFlags(orders) {
  document.querySelector('#flag-count').textContent = String(orders.length);
  flagList.replaceChildren();
  if (!orders.length) {
    flagList.append(element('p', 'support-empty', 'No delayed shipments are currently flagged.'));
    return;
  }
  orders.slice(0, 20).forEach((order) => {
    const row = element('div', 'support-flag-row');
    row.append(element('strong', '', `${order.order_id} · ${order.customer_name}`));
    row.append(element('span', '', `${order.created_at} · ${order.courier} ${order.awb}`));
    flagList.append(row);
  });
}

async function refreshSupport() {
  const data = await requestJSON('/api/support/tickets');
  renderTickets(data.tickets);
  renderTickets(data.resolved_tickets, true);
  renderFlags(data.flagged_orders);
}

async function searchOrders(query) {
  const normalizedQuery = query.trim();
  if (normalizedQuery.length < 2) {
    if (activeSearch) activeSearch.abort();
    orderResults.replaceChildren(element('p', 'support-empty', 'Type at least 2 characters to search.'));
    return;
  }
  if (activeSearch) activeSearch.abort();
  const controller = new AbortController();
  activeSearch = controller;
  orderResults.replaceChildren(element('p', 'support-empty', 'Searching orders…'));
  try {
    const data = await requestJSON(`/api/support/orders?query=${encodeURIComponent(normalizedQuery)}`, { signal: controller.signal });
    if (activeSearch === controller) renderOrders(data.orders);
  } catch (error) {
    if (error.name !== 'AbortError' && activeSearch === controller) {
      orderResults.replaceChildren(element('p', 'support-error', error.message));
    }
  }
}

orderQuery.addEventListener('input', () => {
  window.clearTimeout(searchDebounce);
  const query = orderQuery.value.trim();
  if (query.length < 2) {
    searchOrders(query);
    return;
  }
  searchDebounce = window.setTimeout(() => searchOrders(query), 280);
});

document.querySelector('#order-search').addEventListener('submit', (event) => {
  event.preventDefault();
  window.clearTimeout(searchDebounce);
  searchOrders(orderQuery.value);
});

document.querySelector('#refresh-support').addEventListener('click', async () => {
  try { await refreshSupport(); }
  catch (error) { ticketList.replaceChildren(element('p', 'support-error', error.message)); }
});

refreshSupport().catch((error) => {
  ticketList.replaceChildren(element('p', 'support-error', error.message));
});
