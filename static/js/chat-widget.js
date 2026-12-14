import { askBrewBuddy, createSupportTicket } from './api.js';

export function mountChatWidget() {
  const toggle = document.querySelector('#chat-toggle');
  const panel = document.querySelector('#chat-panel');
  const close = document.querySelector('#chat-close');
  const form = document.querySelector('#chat-form');
  const input = document.querySelector('#chat-input');
  const messages = document.querySelector('#chat-messages');
  let waitingForOrderId = false;
  let supportIssue = '';
  const setOpen = (open) => { panel.hidden = !open; toggle.setAttribute('aria-expanded', String(open)); if (open) input.focus(); };
  toggle.setAttribute('aria-expanded', 'false');
  toggle.addEventListener('click', () => setOpen(panel.hidden));
  close.addEventListener('click', () => setOpen(false));

  const addMessage = (text, role) => {
    const node = document.createElement('div');
    node.className = `message ${role === 'user' ? 'user-message' : 'bot-message'}`;
    node.textContent = text;
    messages.append(node);
    messages.scrollTop = messages.scrollHeight;
    return node;
  };

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question) return;
    addMessage(question, 'user'); input.value = ''; input.disabled = true;
    const pending = addMessage('Let me check that for you…', 'bot');
    try {
      if (waitingForOrderId) {
        const result = await createSupportTicket(question, supportIssue);
        waitingForOrderId = false;
        supportIssue = '';
        pending.textContent = `${result.message} Ticket ${result.ticket.ticket_id} is open for ${result.ticket.order_id}. Our support team can review it on the local support dashboard.`;
      } else if (/\b(support|human|agent|representative|connect me|talk to someone|where is my order|track my order|order status|order (?:is )?(?:missing|late|delayed|not arrived|hasn't arrived))\b/i.test(question)) {
        supportIssue = question;
        waitingForOrderId = true;
        pending.textContent = 'I can open a support ticket for you. Please send your order ID (for example, DB10231).';
      } else {
        const result = await askBrewBuddy(question);
        pending.textContent = result.answer;
        if (/\b(order number|order ID)\b/i.test(result.answer) && /\b(support|connect|hand over)\b/i.test(result.answer)) {
          supportIssue = question;
          waitingForOrderId = true;
        }
      }
    } catch (error) {
      pending.textContent = error.message;
    } finally {
      input.disabled = false; input.focus();
    }
  });
}
