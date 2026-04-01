const userId = localStorage.getItem('nexus_user_id') || (localStorage.setItem('nexus_user_id', crypto.randomUUID()), localStorage.getItem('nexus_user_id'));

const state = {
  all: [],
  filter: 'all',
  lastMessage: '',
};

const promptInput = document.getElementById('promptInput');
const discoverBtn = document.getElementById('discoverBtn');
const narrativeEl = document.getElementById('narrative');
const gridEl = document.getElementById('recommendationGrid');
const errorWrapEl = document.getElementById('errorWrap');
const errorMsgEl = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');
const resultsAreaEl = document.getElementById('resultsArea');

const suggestionChips = Array.from(document.querySelectorAll('.suggestion-chip'));
const filterPills = Array.from(document.querySelectorAll('.filter-pill'));

function setLoading(loading) {
  discoverBtn.disabled = loading;
  discoverBtn.textContent = loading ? 'Discovering...' : 'Discover';
}

function renderSkeletons() {
  gridEl.innerHTML = '';
  for (let i = 0; i < 5; i += 1) {
    const sk = document.createElement('div');
    sk.className = 'skeleton';
    gridEl.appendChild(sk);
  }
}

function showError(message) {
  errorMsgEl.textContent = message;
  errorWrapEl.style.display = 'block';
}

function hideError() {
  errorWrapEl.style.display = 'none';
  errorMsgEl.textContent = '';
}

function getDomainClass(domain) {
  return `domain-${String(domain || '').toLowerCase()}`;
}

function prettyDomain(domain) {
  const val = String(domain || '').toLowerCase();
  if (!val) return 'Unknown';
  return val.charAt(0).toUpperCase() + val.slice(1);
}

async function sendFeedback(itemId, type, button) {
  try {
    await fetch('/api/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        item_id: itemId,
        feedback_type: type,
      }),
    });
    button.classList.add('sent');
    setTimeout(() => button.classList.remove('sent'), 900);
  } catch (_) {
    button.classList.add('sent');
    setTimeout(() => button.classList.remove('sent'), 900);
  }
}

function renderRecommendations() {
  const filter = state.filter;
  const items = filter === 'all' ? state.all : state.all.filter((it) => String(it.domain).toLowerCase() === filter);

  gridEl.innerHTML = '';
  if (!items.length) {
    showError('No items match this filter yet. Try another one.');
    return;
  }
  hideError();

  items.forEach((item) => {
    const card = document.createElement('article');
    card.className = 'card';

    const thumbHtml = item.thumbnail
      ? `<img src="${item.thumbnail}" alt="${item.title}">`
      : `<div class="thumb-placeholder">${prettyDomain(item.domain)}</div>`;

    card.innerHTML = `
      <div class="thumb-wrap">
        ${thumbHtml}
        <span class="domain-pill ${getDomainClass(item.domain)}">${prettyDomain(item.domain)}</span>
      </div>
      <div class="card-body">
        <h3 class="card-title">${item.title || 'Untitled'}</h3>
        <p class="card-desc">${item.description || 'No description available.'}</p>
        <p class="card-reason">${item.reason || 'Selected for your current request.'}</p>
        <div class="card-foot">
          <a class="open-link" href="${item.url || '#'}" target="_blank" rel="noopener">Open -></a>
          <div class="actions">
            <button class="action-btn" data-feedback="like" title="Like">+</button>
            <button class="action-btn" data-feedback="dislike" title="Dislike">-</button>
            <button class="action-btn" data-feedback="save" title="Save">*</button>
          </div>
        </div>
      </div>
    `;

    const buttons = card.querySelectorAll('.action-btn');
    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        const type = btn.getAttribute('data-feedback');
        sendFeedback(item.id, type, btn);
      });
    });

    gridEl.appendChild(card);
  });
}

async function getRecommendations(message) {
  state.lastMessage = message;
  hideError();
  narrativeEl.style.display = 'none';
  setLoading(true);
  renderSkeletons();

  try {
    const response = await fetch('/api/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        message,
        session_id: crypto.randomUUID(),
      }),
    });

    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || 'Recommendation failed.');
    }

    const data = await response.json();
    state.all = Array.isArray(data.recommendations) ? data.recommendations : [];

    narrativeEl.textContent = data.set_narrative || 'Recommendations prepared across multiple domains.';
    narrativeEl.style.display = 'block';

    renderRecommendations();
    resultsAreaEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (err) {
    gridEl.innerHTML = '';
    showError(err.message || 'Something went wrong while fetching recommendations.');
  } finally {
    setLoading(false);
  }
}

function submitFromInput() {
  const message = promptInput.value.trim();
  if (!message) {
    showError('Please enter a request first.');
    return;
  }
  getRecommendations(message);
}

discoverBtn.addEventListener('click', submitFromInput);
promptInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    submitFromInput();
  }
});

suggestionChips.forEach((chip) => {
  chip.addEventListener('click', () => {
    const prompt = chip.getAttribute('data-suggestion') || '';
    promptInput.value = prompt;
    getRecommendations(prompt);
  });
});

filterPills.forEach((pill) => {
  pill.addEventListener('click', () => {
    filterPills.forEach((p) => p.classList.remove('active'));
    pill.classList.add('active');
    state.filter = pill.getAttribute('data-domain') || 'all';
    renderRecommendations();
  });
});

retryBtn.addEventListener('click', () => {
  if (state.lastMessage) {
    getRecommendations(state.lastMessage);
  }
});
