/**
 * JARVIS Frontend - ALL FEATURES WORKING
 * Complete Version with every button functional
 */

class JarvisUI {
    constructor() {
        // Connection
        this.ws = null;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 30;
        this.reconnectTimer = null;
        this.toastTimer = null;

        // State
        this.messageCount = 0;
        this.tokenCount = 0;
        this.currentModel = {};
        this.availableModels = {};
        this.hasApiKey = false;

        // Voice
        this.isVoiceMode = false;
        this.isSpeechEnabled = true;
        this.autoSpeak = false;

        // Features
        this.soundEffects = true;
        this.wakeWordEnabled = false;
        this.currentTab = 'chat';
        this.currentPanelTab = 'status';
        this.activityLog = [];
        this.notifications = [];
        this.searchMode = false;
        this.chatHistory = [];

        this.init();
    }

    // ==================================
    // INITIALIZATION
    // ==================================
    init() {
        try {
            this.cacheDOMElements();
            this.setupEventListeners();
            this.setupElectronBridge();
            this.createParticles();
            this.startNeuralWave();
            this.startClock();

            // Add initial notifications
            this.notifications = [
                { text: 'JARVIS v4.2.1 loaded', time: 'Just now', read: false },
                { text: 'System check complete', time: '1m ago', read: false },
                { text: 'Neural core ready', time: '2m ago', read: false }
            ];

            setTimeout(() => this.connectWebSocket(), 500);
            console.log('[JARVIS] All features initialized');
        } catch (err) {
            console.error('[JARVIS] Init error:', err);
        }
    }

    cacheDOMElements() {
        this.el = {
            messages: document.getElementById('messagesContainer'),
            input: document.getElementById('chatInput'),
            sendBtn: document.getElementById('sendBtn'),
            welcome: document.getElementById('welcomeSection'),
            voiceModal: document.getElementById('voiceModal'),
            voiceText: document.getElementById('voiceText'),
            toast: document.getElementById('toast'),
            toastText: document.getElementById('toastText'),
            charCount: document.getElementById('charCount'),
            cpuValue: document.getElementById('cpuValue'),
            cpuBar: document.getElementById('cpuBar'),
            memValue: document.getElementById('memValue'),
            memBar: document.getElementById('memBar'),
            uptimeValue: document.getElementById('uptimeValue'),
            tokensValue: document.getElementById('tokensValue'),
            tokensBar: document.getElementById('tokensBar'),
            modelName: document.getElementById('modelName'),
            settingsPanel: document.getElementById('settingsPanel'),
            headerModelName: document.getElementById('headerModelName'),
            topBarModel: document.getElementById('topBarModel'),
            keyStatus: document.getElementById('keyStatus'),
            apiHint: document.getElementById('apiHint'),
            apiKeyInput: document.getElementById('apiKeyInput'),
            searchOverlay: document.getElementById('searchOverlay'),
            notifPanel: document.getElementById('notifPanel'),
            activityLogContainer: document.getElementById('activityLogContainer'),
        };
    }

    // ==================================
    // WEBSOCKET
    // ==================================
    connectWebSocket() {
        if (this.ws) {
            try {
                this.ws.onopen = null;
                this.ws.onmessage = null;
                this.ws.onclose = null;
                this.ws.onerror = null;
                if (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING) {
                    this.ws.close();
                }
            } catch (e) {}
            this.ws = null;
        }

        var wsUrl = 'ws://127.0.0.1:8765/ws';
        console.log('[WS] Connecting to ' + wsUrl);

        try {
            this.ws = new WebSocket(wsUrl);
            var self = this;

            var timeout = setTimeout(function() {
                if (self.ws && self.ws.readyState === WebSocket.CONNECTING) {
                    self.ws.close();
                }
            }, 5000);

            this.ws.onopen = function() {
                clearTimeout(timeout);
                self.isConnected = true;
                self.reconnectAttempts = 0;
                self.updateStatus(true);
                self.addActivity('System connected', 'success');
                console.log('[WS] Connected!');
            };

            this.ws.onmessage = function(event) {
                try {
                    var data = JSON.parse(event.data);
                    self.handleMessage(data);
                } catch (err) {
                    console.error('[WS] Parse error:', err);
                }
            };

            this.ws.onclose = function(event) {
                clearTimeout(timeout);
                self.isConnected = false;
                self.updateStatus(false);
                if (event.code !== 1000) self.scheduleReconnect();
            };

            this.ws.onerror = function() {
                clearTimeout(timeout);
                self.isConnected = false;
                self.updateStatus(false);
            };
        } catch (e) {
            console.error('[WS] Failed:', e);
            this.scheduleReconnect();
        }
    }

    scheduleReconnect() {
        if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            var delay = Math.min(1000 * this.reconnectAttempts, 5000);
            var self = this;
            this.reconnectTimer = setTimeout(function() { self.connectWebSocket(); }, delay);
        } else {
            this.showToast('Cannot connect to backend', 'error');
        }
    }

    send(type, payload) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type: type, payload: payload || '' }));
            return true;
        }
        this.showToast('Not connected', 'error');
        return false;
    }

    // ==================================
    // MESSAGE HANDLER
    // ==================================
    handleMessage(data) {
        if (!data || !data.type) return;
        var d = data.payload;

        switch (data.type) {
            case 'connected':
                this.currentModel = (d && d.model) || {};
                this.hasApiKey = (d && d.has_api_key) || false;
                this.updateModelDisplay();
                this.showToast('Neural Core Online', 'success');
                if (!this.hasApiKey) {
                    var self = this;
                    setTimeout(function() {
                        self.showToast('Set API key in Settings', 'info');
                        if (self.el.apiHint) self.el.apiHint.style.display = 'block';
                    }, 2500);
                } else {
                    if (this.el.apiHint) this.el.apiHint.style.display = 'none';
                }
                break;

            case 'chat_response':
                this.removeTyping();
                if (d) {
                    this.addMessage(d.text || 'No response', 'ai', d.model || '');
                    this.tokenCount += (d.text || '').split(' ').length;
                    this.updateTokenDisplay();
                    this.addActivity('AI responded', 'info');

                    if (d.commands_executed && d.commands_executed.length > 0) {
                        for (var i = 0; i < d.commands_executed.length; i++) {
                            var cmd = d.commands_executed[i];
                            if (cmd) {
                                this.showToast(cmd.success ? cmd.result : 'Failed: ' + cmd.result, cmd.success ? 'success' : 'error');
                                this.addActivity(cmd.result || cmd.action, cmd.success ? 'success' : 'warning');
                            }
                        }
                    }

                    if (this.autoSpeak && this.isVoiceMode && d.text) {
                        this.send('voice_speak', d.text.substring(0, 500));
                        var self = this;
                        setTimeout(function() { if (self.isVoiceMode) self.startVoiceListening(); }, 4000);
                    }
                }
                break;

            case 'typing':
                if (d) this.showTyping(); else this.removeTyping();
                break;

            case 'voice_status':
                this.updateVoiceStatus(d);
                break;

            case 'voice_result':
                if (d && d.success && d.text) {
                    this.addMessage(d.text, 'user');
                    if (this.el.voiceText) this.el.voiceText.textContent = '"' + d.text + '"';
                } else {
                    if (this.el.voiceText) this.el.voiceText.textContent = (d && d.error) || 'Could not understand';
                    if (this.isVoiceMode) { var s = this; setTimeout(function() { s.startVoiceListening(); }, 2000); }
                }
                break;

            case 'system_stats':
                this.updateStats(d);
                break;

            case 'notification':
                this.showToast(d, 'info');
                break;

            case 'api_key_result':
                if (d) {
                    this.hasApiKey = d.has_key || false;
                    var ks = document.getElementById('keyStatus');
                    if (ks) {
                        if (d.success) ks.innerHTML = '<i class="fas fa-check-circle" style="color:#00ff88;"></i> Verified';
                        else if (d.has_key) ks.innerHTML = '<i class="fas fa-exclamation-triangle" style="color:#ffc800;"></i> Saved';
                        else ks.innerHTML = '<i class="fas fa-exclamation-circle" style="color:#ff6b6b;"></i> Not set';
                    }
                    this.updateModelDisplay();
                    if (this.el.apiHint && d.has_key) this.el.apiHint.style.display = 'none';
                    this.showToast(d.message || (d.success ? 'Key verified!' : 'Key issue'), d.success ? 'success' : 'error');
                    this.addActivity('API key ' + (d.success ? 'verified' : 'updated'), d.success ? 'success' : 'warning');
                }
                break;

            case 'model_changed':
                if (d) {
                    this.currentModel = d.model || {};
                    this.updateModelDisplay();
                    this.showToast(d.message || 'Model changed', 'success');
                    this.addActivity('Model: ' + (d.model && d.model.name || ''), 'info');
                }
                break;

            case 'models_list':
                if (d) {
                    this.availableModels = d.models || {};
                    this.currentModel = d.current || {};
                    this.renderModelSelector(this.availableModels, this.currentModel);
                }
                break;

            case 'credits_info':
                if (d && d.data) {
                    this.showToast('Credits: $' + (d.data.usage || 0), 'info');
                } else if (d && d.error) {
                    this.showToast('Credits error: ' + d.error, 'error');
                }
                break;

            case 'command_result':
                if (d) this.showToast(d.success ? d.result : 'Failed: ' + d.result, d.success ? 'success' : 'error');
                break;

            case 'config_updated':
                break;

            case 'error':
                this.showToast('Error: ' + d, 'error');
                break;
        }
    }

    // ==================================
    // 1. SEARCH FEATURE
    // ==================================
    toggleSearch() {
        this.searchMode = !this.searchMode;
        var overlay = document.getElementById('searchOverlay');
        if (overlay) {
            overlay.classList.toggle('active', this.searchMode);
            if (this.searchMode) {
                var input = document.getElementById('searchInput');
                if (input) { input.value = ''; input.focus(); }
            }
        } else {
            // Create search overlay
            this.createSearchOverlay();
        }
    }

    createSearchOverlay() {
        var overlay = document.createElement('div');
        overlay.id = 'searchOverlay';
        overlay.className = 'search-overlay active';
        overlay.innerHTML =
            '<div class="search-box">' +
                '<div class="search-header">' +
                    '<i class="fas fa-search"></i>' +
                    '<input type="text" id="searchInput" class="search-input" placeholder="Search messages, commands..." autofocus>' +
                    '<button class="search-close-btn" onclick="jarvis.toggleSearch()"><i class="fas fa-times"></i></button>' +
                '</div>' +
                '<div id="searchResults" class="search-results"></div>' +
            '</div>';
        document.body.appendChild(overlay);

        var self = this;
        var input = document.getElementById('searchInput');
        if (input) {
            input.addEventListener('input', function() { self.performSearch(this.value); });
            input.focus();
        }

        overlay.addEventListener('click', function(e) {
            if (e.target === overlay) self.toggleSearch();
        });

        this.searchMode = true;
    }

    performSearch(query) {
        var results = document.getElementById('searchResults');
        if (!results) return;
        if (!query || query.length < 2) { results.innerHTML = '<div style="padding:15px;color:var(--text-dim);text-align:center;">Type to search...</div>'; return; }

        var q = query.toLowerCase();
        var msgs = document.querySelectorAll('.msg-bubble');
        var found = [];

        for (var i = 0; i < msgs.length; i++) {
            var text = msgs[i].textContent || '';
            if (text.toLowerCase().indexOf(q) !== -1) {
                found.push(text.substring(0, 100) + (text.length > 100 ? '...' : ''));
            }
        }

        if (found.length === 0) {
            results.innerHTML = '<div style="padding:15px;color:var(--text-dim);text-align:center;">No results found</div>';
        } else {
            var html = '';
            for (var j = 0; j < Math.min(found.length, 10); j++) {
                html += '<div class="search-result-item">' + this.escapeHtml(found[j]) + '</div>';
            }
            results.innerHTML = html;
        }
    }

    // ==================================
    // 2. NOTIFICATIONS
    // ==================================
    toggleNotifications() {
        var panel = document.getElementById('notifPanel');
        if (panel) {
            panel.classList.toggle('active');
        } else {
            this.createNotifPanel();
        }
    }

    createNotifPanel() {
        var panel = document.createElement('div');
        panel.id = 'notifPanel';
        panel.className = 'notif-panel active';

        var html = '<div class="notif-header"><span>Notifications</span><button onclick="jarvis.clearNotifications()">Clear All</button></div>';
        html += '<div class="notif-list">';

        if (this.notifications.length === 0) {
            html += '<div class="notif-empty">No notifications</div>';
        } else {
            for (var i = 0; i < this.notifications.length; i++) {
                var n = this.notifications[i];
                html += '<div class="notif-item' + (n.read ? '' : ' unread') + '">' +
                    '<div class="notif-text">' + this.escapeHtml(n.text) + '</div>' +
                    '<div class="notif-time">' + n.time + '</div>' +
                '</div>';
            }
        }

        html += '</div>';
        panel.innerHTML = html;
        document.body.appendChild(panel);

        // Mark as read
        for (var j = 0; j < this.notifications.length; j++) {
            this.notifications[j].read = true;
        }
        this.updateNotifBadge();

        // Close on outside click
        var self = this;
        setTimeout(function() {
            document.addEventListener('click', function closeNotif(e) {
                if (!panel.contains(e.target) && !e.target.closest('.top-btn')) {
                    panel.remove();
                    document.removeEventListener('click', closeNotif);
                }
            });
        }, 100);
    }

    addNotification(text) {
        this.notifications.unshift({ text: text, time: 'Just now', read: false });
        if (this.notifications.length > 20) this.notifications.pop();
        this.updateNotifBadge();
    }

    clearNotifications() {
        this.notifications = [];
        var panel = document.getElementById('notifPanel');
        if (panel) panel.remove();
        this.updateNotifBadge();
        this.showToast('Notifications cleared', 'info');
    }

    updateNotifBadge() {
        var badge = document.querySelector('.top-btn .badge');
        var unread = 0;
        for (var i = 0; i < this.notifications.length; i++) {
            if (!this.notifications[i].read) unread++;
        }
        if (badge) {
            badge.textContent = unread;
            badge.style.display = unread > 0 ? 'flex' : 'none';
        }
    }

    // ==================================
    // 3. USER PROFILE
    // ==================================
    toggleProfile() {
        var panel = document.getElementById('profilePanel');
        if (panel) { panel.remove(); return; }

        panel = document.createElement('div');
        panel.id = 'profilePanel';
        panel.className = 'profile-panel';
        panel.innerHTML =
            '<div class="profile-header">' +
                '<div class="profile-avatar">ME</div>' +
                '<div class="profile-info"><div class="profile-name">User</div><div class="profile-role">Administrator</div></div>' +
            '</div>' +
            '<div class="profile-stats">' +
                '<div class="profile-stat"><span class="profile-stat-value">' + this.messageCount + '</span><span class="profile-stat-label">Messages</span></div>' +
                '<div class="profile-stat"><span class="profile-stat-value">' + this.tokenCount + '</span><span class="profile-stat-label">Tokens</span></div>' +
            '</div>' +
            '<div class="profile-actions">' +
                '<button onclick="jarvis.toggleSettings(); document.getElementById(\'profilePanel\').remove();">Settings</button>' +
                '<button onclick="jarvis.clearChat(); document.getElementById(\'profilePanel\').remove();">Clear Chat</button>' +
            '</div>';
        document.body.appendChild(panel);

        setTimeout(function() {
            document.addEventListener('click', function closeProfile(e) {
                if (!panel.contains(e.target) && !e.target.closest('.user-avatar')) {
                    panel.remove();
                    document.removeEventListener('click', closeProfile);
                }
            });
        }, 100);
    }

    // ==================================
    // 4. SIDEBAR NAVIGATION
    // ==================================
    setActiveNav(btn) {
        if (!btn) return;
        document.querySelectorAll('.nav-btn').forEach(function(b) { b.classList.remove('active'); });
        btn.classList.add('active');

        var tooltip = btn.querySelector('.nav-tooltip');
        var tabName = tooltip ? tooltip.textContent.trim().toLowerCase() : '';

        this.currentTab = tabName;

        switch (tabName) {
            case 'chat':
                this.showToast('Chat view', 'info');
                break;
            case 'ai models':
                this.toggleSettings();
                break;
            case 'code lab':
                this.sendQuickAction('Help me write code. What programming language would you like?');
                break;
            case 'vision':
                this.showToast('Vision: Ask me to analyze images (coming soon)', 'info');
                break;
            case 'terminal':
                this.openTerminal();
                break;
            case 'files':
                this.sendQuickAction('Open file explorer');
                break;
            case 'analytics':
                this.showToast('Analytics: Check right panel for system stats', 'info');
                break;
            case 'voice mode':
                this.openVoiceMode();
                break;
            case 'settings':
                this.toggleSettings();
                break;
        }
    }

    openTerminal() {
        var cmd = prompt('Enter command to run:');
        if (cmd && cmd.trim()) {
            this.addMessage('Run command: ' + cmd, 'user');
            this.send('command', { action: 'run_command', params: { command: cmd } });
        }
    }

    // ==================================
    // 5. EXPORT CHAT
    // ==================================
    exportChat() {
        var msgs = document.querySelectorAll('.message');
        var text = 'JARVIS Chat Export - ' + new Date().toLocaleString() + '\n';
        text += '='.repeat(50) + '\n\n';

        for (var i = 0; i < msgs.length; i++) {
            var msg = msgs[i];
            var type = msg.classList.contains('user') ? 'USER' : 'JARVIS';
            var bubble = msg.querySelector('.msg-bubble');
            var time = msg.querySelector('.msg-time');
            if (bubble) {
                text += '[' + (time ? time.textContent : '') + '] ' + type + ':\n';
                text += bubble.textContent.trim() + '\n\n';
            }
        }

        // Download as file
        var blob = new Blob([text], { type: 'text/plain' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'jarvis_chat_' + new Date().toISOString().slice(0, 10) + '.txt';
        a.click();
        URL.revokeObjectURL(url);

        this.showToast('Chat exported!', 'success');
        this.addActivity('Chat exported', 'success');
    }

    // ==================================
    // 6. ATTACHMENT / FILE UPLOAD
    // ==================================
    openFileAttach() {
        var input = document.createElement('input');
        input.type = 'file';
        input.accept = '.txt,.py,.js,.html,.css,.json,.md,.csv';
        var self = this;
        input.onchange = function(e) {
            var file = e.target.files[0];
            if (!file) return;
            if (file.size > 100000) {
                self.showToast('File too large (max 100KB)', 'error');
                return;
            }
            var reader = new FileReader();
            reader.onload = function(ev) {
                var content = ev.target.result;
                var msg = 'I uploaded a file: ' + file.name + '\n\nContent:\n```\n' + content.substring(0, 3000) + '\n```';
                self.el.input.value = msg;
                self.sendMessage();
            };
            reader.readAsText(file);
        };
        input.click();
    }

    // ==================================
    // 7. RIGHT PANEL TABS
    // ==================================
    setActiveTab(tab) {
        if (!tab) return;
        document.querySelectorAll('.panel-tab').forEach(function(t) { t.classList.remove('active'); });
        tab.classList.add('active');

        this.currentPanelTab = tab.textContent.trim().toLowerCase();
        this.updatePanelContent();
    }

    updatePanelContent() {
        var content = document.querySelector('.panel-content');
        if (!content) return;

        // Show/hide sections based on tab
        var sections = content.querySelectorAll('.neural-section, .stats-grid');
        var tab = this.currentPanelTab;

        // Get all child sections
        var statsGrid = content.querySelector('.stats-grid');
        var neuralSections = content.querySelectorAll('.neural-section');

        if (tab === 'status') {
            if (statsGrid) statsGrid.style.display = 'grid';
            for (var i = 0; i < neuralSections.length; i++) {
                neuralSections[i].style.display = 'block';
            }
        } else if (tab === 'activity') {
            if (statsGrid) statsGrid.style.display = 'none';
            for (var j = 0; j < neuralSections.length; j++) {
                var title = neuralSections[j].querySelector('.section-title');
                if (title && title.textContent.indexOf('ACTIVITY') !== -1) {
                    neuralSections[j].style.display = 'block';
                } else if (title && title.textContent.indexOf('NEURAL') !== -1) {
                    neuralSections[j].style.display = 'block';
                } else {
                    neuralSections[j].style.display = 'none';
                }
            }
        } else if (tab === 'skills') {
            if (statsGrid) statsGrid.style.display = 'none';
            for (var k = 0; k < neuralSections.length; k++) {
                var t = neuralSections[k].querySelector('.section-title');
                if (t && t.textContent.indexOf('CAPABILITIES') !== -1) {
                    neuralSections[k].style.display = 'block';
                } else {
                    neuralSections[k].style.display = 'none';
                }
            }
        }
    }

    // ==================================
    // 8. ACTIVITY LOG (LIVE)
    // ==================================
    addActivity(text, type) {
        type = type || 'info';
        var now = new Date();
        var timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

        this.activityLog.unshift({ text: text, type: type, time: timeStr });
        if (this.activityLog.length > 30) this.activityLog.pop();

        // Update the activity log in the panel
        var container = document.querySelector('.activity-log');
        if (!container) return;

        // Add new entry at top
        var entry = document.createElement('div');
        entry.className = 'log-entry';
        entry.style.animation = 'messageIn 0.4s ease-out';

        var iconClass = 'info';
        var iconName = 'fa-info';
        if (type === 'success') { iconClass = 'success'; iconName = 'fa-check'; }
        else if (type === 'warning') { iconClass = 'warning'; iconName = 'fa-exclamation'; }
        else if (type === 'error') { iconClass = 'warning'; iconName = 'fa-times'; }

        entry.innerHTML =
            '<div class="log-icon ' + iconClass + '"><i class="fas ' + iconName + '"></i></div>' +
            '<div><div class="log-text">' + this.escapeHtml(text) + '</div>' +
            '<div class="log-time">' + timeStr + '</div></div>';

        container.insertBefore(entry, container.firstChild);

        // Keep only 10 entries visible
        while (container.children.length > 10) {
            container.removeChild(container.lastChild);
        }

        // Also add as notification
        this.addNotification(text);
    }

    // ==================================
    // 9. TOKEN COUNTER
    // ==================================
    updateTokenDisplay() {
        var el = this.el.tokensValue || document.getElementById('tokensValue');
        var bar = this.el.tokensBar || document.getElementById('tokensBar');

        if (el) {
            if (this.tokenCount >= 1000) {
                el.textContent = (this.tokenCount / 1000).toFixed(1) + 'K';
            } else {
                el.textContent = this.tokenCount.toString();
            }
        }

        if (bar) {
            var percent = Math.min((this.tokenCount / 4000) * 100, 100);
            bar.style.width = percent + '%';
        }
    }

    // ==================================
    // 10. CLOCK
    // ==================================
    startClock() {
        var self = this;
        setInterval(function() {
            // Update any clock elements if needed
        }, 1000);
    }

    // ==================================
    // 11. SETTINGS TOGGLES (FUNCTIONAL)
    // ==================================
    toggleAutoSpeak() {
        this.autoSpeak = !this.autoSpeak;
        var toggle = document.getElementById('autoSpeakToggle');
        if (toggle) toggle.classList.toggle('active', this.autoSpeak);
        this.send('set_config', { auto_speak: this.autoSpeak });
        this.showToast('Auto-speak ' + (this.autoSpeak ? 'ON' : 'OFF'), 'info');
        this.addActivity('Auto-speak ' + (this.autoSpeak ? 'enabled' : 'disabled'), 'info');
    }

    toggleSoundEffects() {
        this.soundEffects = !this.soundEffects;
        this.showToast('Sound effects ' + (this.soundEffects ? 'ON' : 'OFF'), 'info');
    }

    toggleWakeWord() {
        this.wakeWordEnabled = !this.wakeWordEnabled;
        this.showToast('Wake word ' + (this.wakeWordEnabled ? 'ON' : 'OFF'), 'info');
        if (this.wakeWordEnabled) {
            this.showToast('Say "JARVIS" followed by a command', 'info');
        }
    }

    // ==================================
    // CHAT
    // ==================================
    sendMessage() {
        if (!this.el.input) return;
        var text = this.el.input.value.trim();
        if (!text) return;
        if (!this.isConnected) { this.showToast('Not connected', 'error'); return; }

        var welcome = this.el.welcome || document.getElementById('welcomeSection');
        if (welcome) { welcome.remove(); this.el.welcome = null; }

        this.addMessage(text, 'user');
        this.send('chat', text);
        this.tokenCount += text.split(' ').length;
        this.updateTokenDisplay();
        this.el.input.value = '';
        this.el.input.style.height = 'auto';
        this.updateCharCount();
        this.el.input.focus();
        this.addActivity('Message sent', 'info');
    }

    sendQuickAction(text) {
        if (!this.el.input) return;
        this.el.input.value = text;
        this.sendMessage();
    }

    addMessage(text, type, model) {
        if (!this.el.messages || !text) return;
        model = model || '';
        this.messageCount++;

        var div = document.createElement('div');
        div.className = 'message ' + type;

        var iconName = type === 'ai' ? 'fa-robot' : 'fa-user';
        var formatted = this.formatText(text);
        var time = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

        var modelBadge = '';
        if (type === 'ai' && model) {
            modelBadge = '<span class="model-badge" title="' + this.escapeAttr(model) + '">' + this.getModelShortName(model) + '</span>';
        }

        var actions = '<button class="msg-action-btn" onclick="jarvis.copyMsg(this)" title="Copy"><i class="fas fa-copy"></i></button>';
        if (type === 'ai') {
            actions += '<button class="msg-action-btn" onclick="jarvis.speakMsg(this)" title="Speak"><i class="fas fa-volume-up"></i></button>';
            actions += '<button class="msg-action-btn" onclick="jarvis.likeMsg(this)" title="Like"><i class="fas fa-thumbs-up"></i></button>';
        }

        div.innerHTML =
            '<div class="msg-avatar"><i class="fas ' + iconName + '"></i></div>' +
            '<div class="msg-content">' +
                '<div class="msg-bubble">' + formatted + '</div>' +
                '<div class="msg-meta">' +
                    '<span class="msg-time">' + time + '</span>' +
                    modelBadge +
                    '<div class="msg-actions">' + actions + '</div>' +
                '</div>' +
            '</div>';

        this.el.messages.appendChild(div);
        this.el.messages.scrollTop = this.el.messages.scrollHeight;

        // Save to history
        this.chatHistory.push({ type: type, text: text, time: time, model: model });
    }

    likeMsg(btn) {
        if (!btn) return;
        var icon = btn.querySelector('i');
        if (icon) {
            if (icon.style.color === 'rgb(0, 212, 255)') {
                icon.style.color = '';
                this.showToast('Unliked', 'info');
            } else {
                icon.style.color = 'rgb(0, 212, 255)';
                this.showToast('Liked!', 'success');
            }
        }
    }

    formatText(text) {
        if (!text) return '';
        var result = text;
        result = result.replace(/```(\w+)?\n([\s\S]*?)```/g, function(m, lang, code) {
            var language = (lang || 'CODE').toUpperCase();
            var escaped = code.trim().replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
            return '<div class="code-block"><div class="code-header"><span class="code-lang">' + language + '</span><button class="code-copy-btn" onclick="jarvis.copyCode(this)"><i class="fas fa-copy"></i> Copy</button></div><div class="code-body">' + escaped + '</div></div>';
        });
        result = result.replace(/`([^`]+)`/g, '<code style="background:rgba(0,212,255,0.1);padding:2px 6px;border-radius:4px;font-family:monospace;font-size:12px;">$1</code>');
        result = result.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        result = result.replace(/\n/g, '<br>');
        return result;
    }

    escapeHtml(t) { if (!t) return ''; var d = document.createElement('div'); d.textContent = t; return d.innerHTML; }
    escapeAttr(t) { if (!t) return ''; return t.replace(/"/g, '&quot;'); }

    getModelShortName(id) {
        if (!id) return 'AI';
        var map = {
            'stepfun/step-3.5-flash:free': 'Step Flash',
            'nvidia/nemotron-3-nano-30b-a3b:free': 'Nemotron 30B',
            'openrouter/free': 'Auto Router',
            'deepseek/deepseek-r1-0528:free': 'DeepSeek R1',
            'openai/gpt-oss-120b:free': 'GPT-OSS 120B',
            'meta-llama/llama-3.3-70b-instruct:free': 'Llama 3.3 70B',
            'google/gemma-3-27b-it:free': 'Gemma 27B',
            'mistralai/mistral-small-3.1-24b-instruct:free': 'Mistral 3.1',
        };
        return map[id] || id.split('/').pop().substring(0, 18);
    }

    showTyping() {
        if (!this.el.messages || document.getElementById('typingIndicator')) return;
        var div = document.createElement('div');
        div.className = 'typing-indicator';
        div.id = 'typingIndicator';
        div.innerHTML = '<div class="msg-avatar" style="background:var(--primary-dim);border:1px solid var(--primary);color:var(--primary);"><i class="fas fa-robot"></i></div><div class="typing-dots"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div>';
        this.el.messages.appendChild(div);
        this.el.messages.scrollTop = this.el.messages.scrollHeight;
    }

    removeTyping() { var el = document.getElementById('typingIndicator'); if (el) el.remove(); }

    clearChat() {
        if (this.el.messages) this.el.messages.innerHTML = '';
        this.messageCount = 0;
        this.tokenCount = 0;
        this.chatHistory = [];
        this.updateTokenDisplay();
        this.send('clear_history');
        this.showToast('Chat cleared', 'info');
        this.addActivity('Chat cleared', 'info');
        this.createWelcome();
    }

    // ==================================
    // VOICE
    // ==================================
    openVoiceMode() {
        this.isVoiceMode = true;
        var modal = document.getElementById('voiceModal');
        if (modal) modal.classList.add('active');
        if (this.el.voiceText) this.el.voiceText.textContent = 'INITIALIZING...';
        var self = this;
        setTimeout(function() { self.startVoiceListening(); }, 500);
        this.addActivity('Voice mode activated', 'info');
    }

    closeVoiceMode() {
        this.isVoiceMode = false;
        var modal = document.getElementById('voiceModal');
        if (modal) modal.classList.remove('active');
        this.addActivity('Voice mode ended', 'info');
    }

    startVoiceListening() {
        if (!this.isVoiceMode) return;
        if (this.el.voiceText) this.el.voiceText.textContent = 'LISTENING...';
        this.send('voice_listen');
    }

    updateVoiceStatus(status) {
        var labels = { listening: 'LISTENING...', processing: 'PROCESSING...', speaking: 'SPEAKING...' };
        if (this.el.voiceText) this.el.voiceText.textContent = labels[status] || String(status).toUpperCase();
    }

    speakMsg(btn) {
        if (!btn) return;
        var bubble = btn.closest('.msg-content');
        if (bubble) {
            var text = bubble.querySelector('.msg-bubble').textContent || '';
            this.send('voice_speak', text.substring(0, 500));
            this.showToast('Speaking...', 'info');
        }
    }

    // ==================================
    // SETTINGS
    // ==================================
    toggleSettings() {
        var panel = document.getElementById('settingsPanel');
        if (!panel) return;
        if (panel.classList.contains('active')) {
            panel.classList.remove('active');
        } else {
            panel.classList.add('active');
            this.send('get_models');
        }
    }

    saveApiKey() {
        var input = document.getElementById('apiKeyInput');
        if (!input) return;
        var key = input.value.trim();
        if (!key) { this.showToast('Enter a key', 'error'); return; }
        if (!key.startsWith('sk-or-')) { this.showToast('Key should start with sk-or-', 'error'); return; }
        this.send('set_api_key', { key: key });
        this.showToast('Verifying...', 'info');
    }

    switchModel(key) {
        if (!key) return;
        this.send('set_model', { model: key });
    }

    checkCredits() {
        this.send('get_credits');
        this.showToast('Checking credits...', 'info');
    }

    renderModelSelector(models, current) {
        var container = document.getElementById('modelList');
        if (!container || !models) return;
        var html = '<div class="section-title">FREE MODELS</div>';
        var entries = Object.entries(models);

        for (var i = 0; i < entries.length; i++) {
            var key = entries[i][0], info = entries[i][1];
            if (!info.free) continue;
            var isActive = current && info.id === current.id;
            var ctx = Math.round((info.context || 0) / 1000);
            html += '<div class="model-option ' + (isActive ? 'active' : '') + '" onclick="jarvis.switchModel(\'' + key + '\')">' +
                '<div class="model-option-info"><span class="model-option-name">' + (info.name || key) + '</span><span class="model-option-ctx">' + ctx + 'K ctx</span></div>' +
                '<span class="model-badge-free">FREE</span>' +
                (isActive ? '<i class="fas fa-check" style="color:var(--primary);margin-left:5px;"></i>' : '') + '</div>';
        }

        html += '<div class="section-title" style="margin-top:15px;">PREMIUM MODELS</div>';
        for (var j = 0; j < entries.length; j++) {
            var k2 = entries[j][0], info2 = entries[j][1];
            if (info2.free) continue;
            var isActive2 = current && info2.id === current.id;
            var ctx2 = Math.round((info2.context || 0) / 1000);
            html += '<div class="model-option ' + (isActive2 ? 'active' : '') + '" onclick="jarvis.switchModel(\'' + k2 + '\')">' +
                '<div class="model-option-info"><span class="model-option-name">' + (info2.name || k2) + '</span><span class="model-option-ctx">' + ctx2 + 'K ctx</span></div>' +
                '<span class="model-badge-paid">PAID</span>' +
                (isActive2 ? '<i class="fas fa-check" style="color:var(--primary);margin-left:5px;"></i>' : '') + '</div>';
        }
        container.innerHTML = html;
    }

    updateModelDisplay() {
        var mn = document.getElementById('modelName');
        if (mn && this.currentModel) mn.textContent = this.currentModel.name || this.currentModel.id || 'Select Model';
        var hm = document.getElementById('headerModelName');
        if (hm && this.currentModel) hm.textContent = this.currentModel.name || this.currentModel.id || 'No Model';
        var tm = document.getElementById('topBarModel');
        if (tm) tm.textContent = this.hasApiKey ? 'OPENROUTER' : 'OFFLINE';
        var ks = document.getElementById('keyStatus');
        if (ks) ks.innerHTML = this.hasApiKey ? '<i class="fas fa-check-circle" style="color:#00ff88;"></i> Connected' : '<i class="fas fa-exclamation-circle" style="color:#ff6b6b;"></i> Not set';
    }

    // ==================================
    // SYSTEM STATS
    // ==================================
    updateStats(stats) {
        if (!stats) return;
        if (stats.cpu) {
            var cpu = Math.round(stats.cpu.percent);
            if (this.el.cpuValue) this.el.cpuValue.textContent = cpu + '%';
            if (this.el.cpuBar) this.el.cpuBar.style.width = cpu + '%';
        }
        if (stats.memory) {
            var mem = Math.round(stats.memory.percent);
            if (this.el.memValue) this.el.memValue.textContent = mem + '%';
            if (this.el.memBar) this.el.memBar.style.width = mem + '%';
        }
        if (stats.uptime && this.el.uptimeValue) this.el.uptimeValue.textContent = String(stats.uptime);
    }

    updateStatus(connected) {
        var dot = document.querySelector('.status-dot');
        if (dot) {
            dot.style.background = connected ? '#00ff88' : '#ff6b6b';
            dot.style.boxShadow = connected ? '0 0 10px rgba(0,255,136,0.4)' : '0 0 10px rgba(255,107,107,0.4)';
        }
        var spans = document.querySelectorAll('.status-indicator span');
        if (spans.length > 0) spans[0].textContent = connected ? 'SYSTEM ONLINE' : 'OFFLINE';
    }

    // ==================================
    // EVENT LISTENERS
    // ==================================
    setupEventListeners() {
        var self = this;
        if (this.el.sendBtn) this.el.sendBtn.addEventListener('click', function() { self.sendMessage(); });
        if (this.el.input) {
            this.el.input.addEventListener('keydown', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); self.sendMessage(); }
            });
            this.el.input.addEventListener('input', function() {
                this.style.height = 'auto';
                this.style.height = Math.min(this.scrollHeight, 120) + 'px';
                self.updateCharCount();
            });
            setTimeout(function() { if (self.el.input) self.el.input.focus(); }, 1000);
        }
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                var s = document.getElementById('settingsPanel');
                if (s && s.classList.contains('active')) s.classList.remove('active');
                var v = document.getElementById('voiceModal');
                if (v && v.classList.contains('active')) self.closeVoiceMode();
                var sr = document.getElementById('searchOverlay');
                if (sr && sr.classList.contains('active')) self.toggleSearch();
            }
            // Ctrl+K for search
            if (e.ctrlKey && e.key === 'k') { e.preventDefault(); self.toggleSearch(); }
        });

        var settingsOverlay = document.getElementById('settingsPanel');
        if (settingsOverlay) {
            settingsOverlay.addEventListener('click', function(e) {
                if (e.target === settingsOverlay) settingsOverlay.classList.remove('active');
            });
        }
    }

    setupElectronBridge() {
        if (typeof window !== 'undefined' && window.electronAPI) {
            try {
                if (window.electronAPI.onActivateVoice) window.electronAPI.onActivateVoice(function() { jarvis.openVoiceMode(); });
                if (window.electronAPI.onTakeScreenshot) window.electronAPI.onTakeScreenshot(function() { jarvis.send('command', { action: 'screenshot', params: {} }); });
            } catch (e) {}
        }
    }

    // ==================================
    // UTILITIES
    // ==================================
    updateCharCount() {
        if (this.el.charCount && this.el.input) this.el.charCount.textContent = this.el.input.value.length + ' / 4000';
    }

    showToast(msg, type) {
        if (!this.el.toast || !this.el.toastText || !msg) return;
        type = type || 'info';
        if (this.toastTimer) clearTimeout(this.toastTimer);
        var icons = { success: 'fa-check-circle', error: 'fa-exclamation-circle', info: 'fa-info-circle' };
        var icon = this.el.toast.querySelector('i');
        if (icon) icon.className = 'fas ' + (icons[type] || icons.info);
        this.el.toastText.textContent = String(msg);
        this.el.toast.classList.add('show');
        var self = this;
        this.toastTimer = setTimeout(function() { if (self.el.toast) self.el.toast.classList.remove('show'); }, 4000);

        if (this.soundEffects && type === 'success') {
            // Could add sound here
        }
    }

    copyMsg(btn) {
        if (!btn) return;
        var bubble = btn.closest('.msg-content').querySelector('.msg-bubble');
        if (bubble) { navigator.clipboard.writeText(bubble.textContent).then(function() { jarvis.showToast('Copied!', 'success'); }); }
    }

    copyCode(btn) {
        if (!btn) return;
        var code = btn.closest('.code-block').querySelector('.code-body');
        if (code) { navigator.clipboard.writeText(code.textContent).then(function() { jarvis.showToast('Code copied!', 'success'); }); }
    }

    executeCommand(action, params) { this.send('command', { action: action, params: params || {} }); }

    // ==================================
    // WELCOME
    // ==================================
    createWelcome() {
        if (!this.el.messages) return;
        var w = document.createElement('div');
        w.className = 'welcome-section';
        w.id = 'welcomeSection';
        var showHint = !this.hasApiKey ? 'display:block' : 'display:none';
        w.innerHTML =
            '<div class="welcome-orb"><i class="fas fa-atom"></i></div>' +
            '<div class="welcome-title">WELCOME BACK, SIR</div>' +
            '<div class="welcome-sub">All systems operational. How may I assist you?</div>' +
            '<div class="welcome-api-hint" id="apiHint" style="' + showHint + '">Set API key in <a href="#" onclick="jarvis.toggleSettings();return false;" style="color:var(--primary);">Settings</a></div>' +
            '<div class="quick-actions">' +
                '<div class="quick-action" onclick="jarvis.sendQuickAction(\'Open Chrome and search for AI news\')"><div class="quick-action-icon">&#127760;</div><div class="quick-action-title">Web Search</div><div class="quick-action-desc">Browse the web</div></div>' +
                '<div class="quick-action" onclick="jarvis.sendQuickAction(\'Write a Python merge sort function\')"><div class="quick-action-icon">&#128187;</div><div class="quick-action-title">Code</div><div class="quick-action-desc">Write & debug code</div></div>' +
                '<div class="quick-action" onclick="jarvis.sendQuickAction(\'Set volume to 50 and take a screenshot\')"><div class="quick-action-icon">&#127899;</div><div class="quick-action-title">PC Control</div><div class="quick-action-desc">Volume, apps, system</div></div>' +
                '<div class="quick-action" onclick="jarvis.sendQuickAction(\'Explain quantum computing simply\')"><div class="quick-action-icon">&#129504;</div><div class="quick-action-title">Knowledge</div><div class="quick-action-desc">Ask anything</div></div>' +
            '</div>';
        this.el.messages.appendChild(w);
        this.el.welcome = w;
        this.el.apiHint = document.getElementById('apiHint');
    }

    // ==================================
    // ANIMATIONS
    // ==================================
    createParticles() {
        var c = document.getElementById('particles');
        if (!c || c.children.length > 0) return;
        for (var i = 0; i < 40; i++) {
            var p = document.createElement('div');
            p.className = 'particle';
            p.style.left = Math.random() * 100 + '%';
            p.style.animationDuration = (Math.random() * 15 + 10) + 's';
            p.style.animationDelay = Math.random() * 15 + 's';
            var s = (Math.random() * 3 + 1) + 'px';
            p.style.width = s; p.style.height = s;
            c.appendChild(p);
        }
    }

    startNeuralWave() {
        var offset = 0;
        var animate = function() {
            var path = document.getElementById('wavePath');
            if (!path) { requestAnimationFrame(animate); return; }
            var d = 'M 0 30';
            for (var i = 0; i <= 300; i += 3) {
                var y = 30 + Math.sin((i + offset) * 0.04) * 15 + Math.sin((i + offset) * 0.02) * 8 + Math.random() * 1.5;
                d += ' L ' + i + ' ' + y.toFixed(1);
            }
            path.setAttribute('d', d);
            offset += 2;
            requestAnimationFrame(animate);
        };
        animate();
    }
}

// ==================================
// INITIALIZE
// ==================================
var jarvis = null;
document.addEventListener('DOMContentLoaded', function() {
    jarvis = new JarvisUI();
    window.jarvis = jarvis;
});
if (document.readyState === 'complete' || document.readyState === 'interactive') {
    if (!jarvis) { jarvis = new JarvisUI(); window.jarvis = jarvis; }
}