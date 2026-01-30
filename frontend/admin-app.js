// Configuration
const API_BASE_URL = 'http://localhost:8000';

// État global
let currentConfig = {};
window.vectorItems = []; // Stockage pour la modale

// Initialisation
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    loadMetrics();
    loadRecentQueries();
    setupRangeInputs();
});

// === TABS ===
function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    
    document.getElementById(`tab-${tabName}`).classList.add('active');
    if (event) event.target.classList.add('active');
    
    if (tabName === 'metrics') loadMetrics();
    if (tabName === 'queries') loadRecentQueries();
    if (tabName === 'vector-db') loadVectorData();
}

// === BASE VECTORIELLE (INSPECT) ===
async function loadVectorData() {
    const list = document.getElementById('vector-list');
    if (!list) return;
    list.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px;">⏳ Chargement de la base de connaissances...</td></tr>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/inspect`);
        const data = await response.json();
        window.vectorItems = data.items; // Sauvegarde pour la modale
        
        if (data.items.length === 0) {
            list.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px;">La base est vide.</td></tr>';
            return;
        }

        list.innerHTML = data.items.map((item, index) => `
            <tr style="border-bottom: 1px solid #eee;">
                <td style="padding: 12px;"><strong>${item.filename}</strong></td>
                <td style="padding: 12px;">
                    <span class="badge" style="background: ${item.method.includes('vision') ? '#667eea' : '#48bb78'}; color: white; padding: 3px 8px; border-radius: 5px; font-size: 11px;">
                        ${item.method}
                    </span>
                </td>
                <td style="padding: 12px; color: #e53e3e; font-weight: bold;">${item.subject}</td>
                <td style="padding: 12px;">
                    <button onclick="openDetails(${index})" class="btn-sm" style="background:#667eea; color:white; border:none; border-radius:4px; padding:4px 8px; cursor:pointer; margin-right:8px;">
                        🔍 Détails
                    </button>
                    <span style="font-size: 12px; color: #666;">${item.content.substring(0, 60)}...</span>
                </td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Erreur:', error);
        list.innerHTML = '<tr><td colspan="4" style="color:red; text-align:center;">❌ Erreur de connexion au serveur.</td></tr>';
    }
}

// Gestion de la modale de détails
function openDetails(index) {
    const item = window.vectorItems[index];
    const modal = document.getElementById('details-modal');
    const content = document.getElementById('modal-content');
    const title = document.getElementById('modal-title');

    if (modal && content) {
        title.innerText = `Source : ${item.filename} | Sujet : ${item.subject}`;
        content.innerText = item.content; // Affiche tout le texte OCR
        modal.style.display = "block";
    }
}

function closeModal() {
    document.getElementById('details-modal').style.display = "none";
}

// Fermer au clic extérieur
window.onclick = function(event) {
    const modal = document.getElementById('details-modal');
    if (event.target == modal) closeModal();
}

// === CONFIGURATION ===
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE_URL}/config`);
        if (!response.ok) throw new Error('Erreur chargement config');
        currentConfig = await response.json();
        displayConfig(currentConfig);
    } catch (error) {
        showToast('Erreur lors du chargement de la configuration', 'error');
    }
}

function displayConfig(config) {
    if (document.getElementById('chunk_size')) {
        document.getElementById('chunk_size').value = config.chunking?.chunk_size || 500;
        document.getElementById('chunk_overlap').value = config.chunking?.chunk_overlap || 50;
        document.getElementById('chunk_strategy').value = config.chunking?.strategy || 'fixed';
        document.getElementById('n_results').value = config.search?.n_results || 3;
        document.getElementById('similarity_threshold').value = config.search?.similarity_threshold || 0.5;
        document.getElementById('similarity_value').textContent = config.search?.similarity_threshold || 0.5;
        document.getElementById('llm_model').value = config.llm?.model || 'llama3.2';
        document.getElementById('temperature').value = config.llm?.temperature || 0.1;
        document.getElementById('temperature_value').textContent = config.llm?.temperature || 0.1;
        document.getElementById('max_tokens').value = config.llm?.max_tokens || 1000;
        document.getElementById('timeout').value = config.llm?.timeout || 60;
        document.getElementById('detection_enabled').checked = config.detection?.enabled !== false;
        document.getElementById('text_density_threshold').value = config.detection?.text_density_threshold || 0.3;
        document.getElementById('text_density_value').textContent = config.detection?.text_density_threshold || 0.3;
    }
}

function setupRangeInputs() {
    const mappings = {
        'similarity_threshold': 'similarity_value',
        'temperature': 'temperature_value',
        'text_density_threshold': 'text_density_value'
    };
    Object.entries(mappings).forEach(([input, label]) => {
        const el = document.getElementById(input);
        if (el) el.addEventListener('input', (e) => {
            document.getElementById(label).textContent = e.target.value;
        });
    });
}

async function saveConfig(section, values) {
    try {
        const response = await fetch(`${API_BASE_URL}/config/${section}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(values)
        });
        if (!response.ok) throw new Error('Erreur sauvegarde');
        showToast('✅ Configuration sauvegardée', 'success');
        loadConfig();
    } catch (error) {
        showToast(`❌ ${error.message}`, 'error');
    }
}

// === MÉTRIQUES & HISTORIQUE ===
async function loadMetrics() {
    try {
        const response = await fetch(`${API_BASE_URL}/metrics/summary?last_n=100`);
        const metrics = await response.json();
        
        document.getElementById('kpi-avg-response').textContent = metrics.avg_response_time_ms ? `${metrics.avg_response_time_ms}ms` : '--';
        document.getElementById('kpi-avg-confidence').textContent = metrics.avg_confidence ? `${(metrics.avg_confidence * 100).toFixed(0)}%` : '--';
        document.getElementById('kpi-total-tokens').textContent = metrics.total_tokens ? metrics.total_tokens.toLocaleString() : '--';
        document.getElementById('kpi-success-rate').textContent = metrics.success_rate ? `${metrics.success_rate}%` : '--';
    } catch (error) {
        console.error('Erreur métriques:', error);
    }
}

async function loadRecentQueries() {
    const limit = document.getElementById('query-limit')?.value || 10;
    try {
        const response = await fetch(`${API_BASE_URL}/metrics/recent?limit=${limit}`);
        const data = await response.json();
        const queriesList = document.getElementById('queries-list');
        
        if (!data.queries || data.queries.length === 0) {
            queriesList.innerHTML = '<p style="text-align:center; padding:40px;">Aucune requête enregistrée</p>';
            return;
        }

        queriesList.innerHTML = data.queries.map(q => `
            <div class="query-card" style="border:1px solid #eee; margin-bottom:10px; padding:15px; border-radius:8px; background:white;">
                <div style="display:flex; justify-content:space-between; margin-bottom:10px;">
                    <strong>Q: ${escapeHtml(q.question)}</strong>
                    <small>${formatTimestamp(q.timestamp)}</small>
                </div>
                <div style="font-size:0.9em; color:#4a5568; margin-bottom:10px;">R: ${escapeHtml(q.answer.substring(0, 150))}...</div>
                <div style="display:flex; gap:10px; font-size:0.8em;">
                    <span>⚡ ${q.response_time_ms}ms</span>
                    <span>🎯 ${(q.confidence_score * 100).toFixed(0)}%</span>
                    <span>📚 ${q.num_sources} sources</span>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Erreur historique:', error);
    }
}

// === UTILITAIRES ===
function refreshAll() {
    loadConfig(); loadMetrics(); loadRecentQueries(); loadVectorData();
    showToast('🔄 Données actualisées', 'success');
}

function showToast(message, type = 'info') {
    const toast = document.getElementById('admin-toast');
    if (toast) {
        toast.textContent = message;
        toast.className = `toast ${type} show`;
        setTimeout(() => toast.classList.remove('show'), 3000);
    }
}

function formatTimestamp(ts) {
    return new Date(ts).toLocaleString('fr-FR');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}