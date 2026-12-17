import { createChat } from 'https://cdn.jsdelivr.net/npm/@n8n/chat/dist/chat.bundle.es.js';

const webhookUrl = 'https://IP-N8N-CON-GUIONES.sslip.io/webhook/cd042cea-207e-4f7f-b6ad-8caebbf2b3b5/chat';

function iniciarChatNova() {
  if (document.getElementById('n8n-chat')) return;
  const contenedor = document.createElement('div');
  contenedor.id = 'n8n-chat';
  document.body.appendChild(contenedor);

  createChat({
    webhookUrl,
    target: '#n8n-chat',
    mode: 'window',
    showWelcomeScreen: false,
    defaultLanguage: 'es',
    chatInputKey: 'chatInput',
    chatSessionKey: 'sessionId',
    loadPreviousSession: false,
    initialMessages: [
      'Hola, ¿qué producto buscas?',
    ],
    i18n: {
      es: {
        title: 'Asistente Nova Store',
        subtitle: 'Precios, tallas y stock',
        footer: '',
        getStarted: 'Iniciar conversación',
        inputPlaceholder: 'Escribe tu consulta...'
      }
    }
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', iniciarChatNova, { once: true });
} else {
  iniciarChatNova();
}
