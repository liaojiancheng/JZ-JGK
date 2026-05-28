/* ===== 若依风格后台 JS 框架 ===== */

// 页签管理
const App = {
  tabs: [],
  activeTab: null,
  menuMap: {},
  token: localStorage.getItem('token') || '',

  init() {
    this.token = localStorage.getItem('token') || '';
    if (!this.token && !location.pathname.includes('/login')) {
      location.href = '/login';
      return;
    }
    this.bindEvents();
    this.openTab({ id: 'dashboard', title: '首页', url: '/page/dashboard', icon: '📊' });
  },

  bindEvents() {
    document.querySelector('.collapse-btn')?.addEventListener('click', () => {
      document.querySelector('.sidebar').classList.toggle('collapsed');
    });
    document.querySelector('.logout')?.addEventListener('click', () => {
      localStorage.clear();
      location.href = '/login';
    });
  },

  async api(url, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...options.headers };
    if (this.token) headers['Authorization'] = `Bearer ${this.token}`;
    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) { localStorage.clear(); location.href = '/login'; return; }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  },

  openTab(tab) {
    const exist = this.tabs.find(t => t.id === tab.id);
    if (exist) {
      this.activeTab = exist.id;
    } else {
      this.tabs.push(tab);
      this.activeTab = tab.id;
    }
    this.renderTabs();
    this.loadContent(tab);
    this.highlightMenu(tab.id);
  },

  closeTab(tabId, e) {
    e.stopPropagation();
    const idx = this.tabs.findIndex(t => t.id === tabId);
    if (idx < 0) return;
    this.tabs.splice(idx, 1);
    if (this.activeTab === tabId) {
      this.activeTab = this.tabs.length ? this.tabs[this.tabs.length - 1].id : null;
      if (this.activeTab) {
        const t = this.tabs.find(t => t.id === this.activeTab);
        t && this.loadContent(t);
      }
    }
    this.renderTabs();
  },

  renderTabs() {
    const bar = document.querySelector('.tabs-bar');
    if (!bar) return;
    bar.innerHTML = this.tabs.map(t => `
      <div class="tab-item ${t.id === this.activeTab ? 'active' : ''}" onclick="App.openTab({id:'${t.id}',title:'${t.title}',url:'${t.url}',icon:'${t.icon || ''}'})">
        ${t.icon || ''} ${t.title}
        ${t.id !== 'dashboard' ? `<span class="close" onclick="App.closeTab('${t.id}', event)">×</span>` : ''}
      </div>
    `).join('');
  },

  async loadContent(tab) {
    const area = document.getElementById('contentArea');
    if (!area) return;
    // 更新面包屑
    const bc = document.querySelector('.breadcrumb');
    if (bc) bc.innerHTML = `<span>首页</span> / <span>${tab.title}</span>`;

    try {
      const res = await fetch(tab.url);
      area.innerHTML = await res.text();
      // 触发页面初始化
      if (typeof pageInit === 'function') pageInit();
    } catch (e) {
      area.innerHTML = `<div class="empty"><p>页面加载失败</p></div>`;
    }
  },

  highlightMenu(id) {
    document.querySelectorAll('.menu-item').forEach(m => m.classList.remove('active'));
    const el = document.querySelector(`[data-page="${id}"]`);
    if (el) el.classList.add('active');
  },

  // 工具方法
  showModal(title, content, onConfirm) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
      <div class="modal-box">
        <div class="modal-header"><h4>${title}</h4><span style="cursor:pointer;font-size:20px" onclick="this.closest('.modal-overlay').remove()">×</span></div>
        <div class="modal-body">${content}</div>
        <div class="modal-footer">
          <button class="btn" onclick="this.closest('.modal-overlay').remove()">取消</button>
          <button class="btn btn-primary" id="modalConfirm">确定</button>
        </div>
      </div>`;
    document.body.appendChild(overlay);
    document.getElementById('modalConfirm').addEventListener('click', () => {
      if (onConfirm) onConfirm();
      overlay.remove();
    });
  },

  closeModal() {
    document.querySelector('.modal-overlay')?.remove();
  }
};

document.addEventListener('DOMContentLoaded', () => App.init());
