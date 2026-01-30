// Configuration
const API_BASE_URL = 'http://localhost:8000';

// État global
let queriesHistory = [];
let currentSettings = {};
let charts = {};

// Initialisation
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    loadDashboard();
    loadSettings();
    initSettingsListeners();
    
    // Charger la date du jour par défaut
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('date-to').value = today;
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    document.getElementById('date-from').value = weekAgo.toISOString().split('T')[0];
});

// Navigation
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            // Retirer active de tous
            navItems.forEach(i => i.classList.remove('active'));
            document.querySelectorAll('.admin-section').forEach(s => s.classList.remove('active'));
            
            // Activer le sélectionné
            item.classList.add('active');
            const section = item.getAttribute('data-section');
            document.getElementById(section).classList.add('active');
            
            // Charger les données de la section
            loadSectionData(section);
        });
    });
}

function loadSectionData(section) {
    switch(section) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'ingestion':
            loadIngestionStats();
            loadDocuments();
            break;
        case 'settings':
            // Déjà chargé
            break;
        case 'analytics':
            loadAnalytics();
            break;
        case 'knowledge':
            loadKnowledgeStats();
            break;
    }
}

// Dashboard
async function loadDashboard() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/dashboard`);
        const data = await response.json();
        
        // Mettre à jour les KPIs
        document.getElementById('total-docs').textContent = data.total_documents || 0;
        document.getElementById('total-queries').textContent = data.total_queries || 0;
        document.getElementById('avg-time').textContent = `${(data.avg_response_time || 0).toFixed(2)}s`;
        document.getElementById('reliability').textContent = `${(data.avg_reliability || 0).toFixed(0)}%`;
        
        // Activité récente
        displayRecentActivity(data.recent_activity || []);
        
        // Charts
        if (data.queries_by_day) {
            renderQueriesChart(data.queries_by_day);
        }
        if (data.response_times) {
            renderResponseTimeChart(data.response_times);
        }
        
    } catch (error) {
        console.error('Erreur chargement dashboard:', error);
        showToast('Erreur de connexion au serveur', 'error');
    }
}

function displayRecentActivity(activities) {
    const container = document.getElementById('recent-activity');
    
    if (activities.length === 0) {
        container.innerHTML = '<p>Aucune activité récente</p>';
        return;
    }
    
    container.innerHTML = activities.map(activity => `
        <div class="activity-item">
            <strong>${activity.type}</strong>: ${activity.description}
            <div class="activity-time">${formatDate(activity.timestamp)}</div>
        </div>
    `).join('');
}

function renderQueriesChart(data) {
    const ctx = document.getElementById('queriesChart');
    
    if (charts.queries) {
        charts.queries.destroy();
    }
    
    charts.queries = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [{
                label: 'Requêtes',
                data: data.values,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function renderResponseTimeChart(data) {
    const ctx = document.getElementById('responseTimeChart');
    
    if (charts.responseTime) {
        charts.responseTime.destroy();
    }
    
    charts.responseTime = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{
                label: 'Temps (secondes)',
                data: data.values,
                backgroundColor: '#764ba2'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

async function refreshDashboard() {
    showToast('Actualisation en cours...', 'info');
    await loadDashboard();
    showToast('Dashboard actualisé', 'success');
}

// Ingestion
async function loadIngestionStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        const data = await response.json();
        
        const extraction = data.extraction_stats || {};
        const total = extraction.ocr_count + extraction.vision_count + extraction.hybrid_count;
        
        // Mettre à jour les compteurs
        document.getElementById('ocr-count').textContent = extraction.ocr_count || 0;
        document.getElementById('vision-count').textContent = extraction.vision_count || 0;
        document.getElementById('hybrid-count').textContent = extraction.hybrid_count || 0;
        
        // Mettre à jour les barres
        if (total > 0) {
            document.getElementById('ocr-bar').style.width = `${(extraction.ocr_count / total * 100)}%`;
            document.getElementById('vision-bar').style.width = `${(extraction.vision_count / total * 100)}%`;
            document.getElementById('hybrid-bar').style.width = `${(extraction.hybrid_count / total * 100)}%`;
        }
        
    } catch (error) {
        console.error('Erreur chargement stats:', error);
    }
}

async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/documents`);
        const documents = await response.json();
        
        displayDocuments(documents);
        
    } catch (error) {
        console.error('Erreur chargement documents:', error);
    }
}

function displayDocuments(documents) {
    const tbody = document.getElementById('documents-list');
    
    if (documents.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5">Aucun document indexé</td></tr>';
        return;
    }
    
    tbody.innerHTML = documents.map(doc => `
        <tr>
            <td>${doc.source}</td>
            <td>
                <span class="badge badge-${doc.method}">
                    ${doc.method.toUpperCase()}
                </span>
            </td>
            <td>${doc.chunks || '-'}</td>
            <td>${formatDate(doc.created_at)}</td>
            <td>
                <button onclick="viewDocument('${doc.id}')" class="btn-sm">👁️</button>
                <button onclick="deleteDocument('${doc.id}')" class="btn-sm btn-danger">🗑️</button>
            </td>
        </tr>
    `).join('');
}

async function uploadBulk() {
    const fileInput = document.getElementById('bulkFiles');
    const files = fileInput.files;
    
    if (files.length === 0) {
        showToast('Veuillez sélectionner des fichiers', 'error');
        return;
    }
    
    const progressDiv = document.getElementById('upload-progress');
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    
    progressDiv.style.display = 'block';
    
    let completed = 0;
    const total = files.length;
    
    for (let i = 0; i < files.length; i++) {
        try {
            const formData = new FormData();
            formData.append('file', files[i]);
            
            await fetch(`${API_BASE_URL}/ingest/file`, {
                method: 'POST',
                body: formData
            });
            
            completed++;
            const progress = (completed / total * 100);
            progressFill.style.width = `${progress}%`;
            progressText.textContent = `${completed} / ${total} fichiers traités`;
            
        } catch (error) {
            console.error(`Erreur upload ${files[i].name}:`, error);
        }
    }
    
    showToast(`${completed} fichiers uploadés avec succès`, 'success');
    setTimeout(() => {
        progressDiv.style.display = 'none';
        fileInput.value = '';
        loadDocuments();
        loadIngestionStats();
    }, 2000);
}

async function viewDocument(id) {
    // Implémenter la vue détaillée du document
    alert(`Voir document: ${id}`);
}

async function deleteDocument(id) {
    if (!confirm('Êtes-vous sûr de vouloir supprimer ce document?')) {
        return;
    }
    
    try {
        await fetch(`${API_BASE_URL}/admin/documents/${id}`, {
            method: 'DELETE'
        });
        
        showToast('Document supprimé', 'success');
        loadDocuments();
        
    } catch (error) {
        console.error('Erreur suppression:', error);
        showToast('Erreur lors de la suppression', 'error');
    }
}

// Settings
function initSettingsListeners() {
    // Chunk size
    document.getElementById('chunk-size').addEventListener('input', (e) => {
        document.querySelector('#chunk-size + .setting-value').textContent = `${e.target.value} mots`;
        updateChunksEstimate();
    });
    
    // Chunk overlap
    document.getElementById('chunk-overlap').addEventListener('input', (e) => {
        document.querySelector('#chunk-overlap + .setting-value').textContent = `${e.target.value} mots`;
        updateChunksEstimate();
    });
    
    // N results
    document.getElementById('n-results').addEventListener('input', (e) => {
        document.querySelector('#n-results + .setting-value').textContent = `${e.target.value} documents`;
    });
    
    // Similarity threshold
    document.getElementById('similarity-threshold').addEventListener('input', (e) => {
        document.querySelector('#similarity-threshold + .setting-value').textContent = parseFloat(e.target.value).toFixed(2);
    });
    
    // Temperature
    document.getElementById('llm-temperature').addEventListener('input', (e) => {
        document.querySelector('#llm-temperature + .setting-value').textContent = parseFloat(e.target.value).toFixed(1);
    });
    
    // Max tokens
    document.getElementById('llm-max-tokens').addEventListener('input', (e) => {
        document.querySelector('#llm-max-tokens + .setting-value').textContent = `${e.target.value} tokens`;
    });
    
    // Text density threshold
    document.getElementById('text-density-threshold').addEventListener('input', (e) => {
        const pct = (parseFloat(e.target.value) * 100).toFixed(0);
        document.querySelector('#text-density-threshold + .setting-value').textContent = `${pct}%`;
    });
    
    // Visual complexity threshold
    document.getElementById('visual-complexity-threshold').addEventListener('input', (e) => {
        const pct = (parseFloat(e.target.value) * 100).toFixed(0);
        document.querySelector('#visual-complexity-threshold + .setting-value').textContent = `${pct}%`;
    });
    
    // Max file size
    document.getElementById('max-file-size').addEventListener('input', (e) => {
        document.querySelector('#max-file-size + .setting-value').textContent = `${e.target.value} MB`;
    });
}

function updateChunksEstimate() {
    const chunkSize = parseInt(document.getElementById('chunk-size').value);
    const overlap = parseInt(document.getElementById('chunk-overlap').value);
    
    // Exemple avec 1000 mots
    const textLength = 1000;
    const effectiveChunkSize = chunkSize - overlap;
    const chunks = Math.ceil(textLength / effectiveChunkSize);
    
    document.getElementById('chunks-estimate').textContent = `~${chunks}`;
}

async function loadSettings() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/settings`);
        const settings = await response.json();
        
        currentSettings = settings;
        applySettings(settings);
        
    } catch (error) {
        console.error('Erreur chargement settings:', error);
        // Utiliser les valeurs par défaut
    }
}

function applySettings(settings) {
    if (settings.chunk_size) {
        document.getElementById('chunk-size').value = settings.chunk_size;
    }
    if (settings.chunk_overlap) {
        document.getElementById('chunk-overlap').value = settings.chunk_overlap;
    }
    if (settings.n_results) {
        document.getElementById('n-results').value = settings.n_results;
    }
    // ... autres paramètres
    
    // Déclencher les événements pour mettre à jour les affichages
    document.getElementById('chunk-size').dispatchEvent(new Event('input'));
    document.getElementById('chunk-overlap').dispatchEvent(new Event('input'));
}

async function saveSettings() {
    const settings = {
        chunk_size: parseInt(document.getElementById('chunk-size').value),
        chunk_overlap: parseInt(document.getElementById('chunk-overlap').value),
        n_results: parseInt(document.getElementById('n-results').value),
        similarity_threshold: parseFloat(document.getElementById('similarity-threshold').value),
        rerank_results: document.getElementById('rerank-results').checked,
        embedding_model: document.getElementById('embedding-model').value,
        llm_model: document.getElementById('llm-model').value,
        llm_temperature: parseFloat(document.getElementById('llm-temperature').value),
        llm_max_tokens: parseInt(document.getElementById('llm-max-tokens').value),
        text_density_threshold: parseFloat(document.getElementById('text-density-threshold').value),
        visual_complexity_threshold: parseFloat(document.getElementById('visual-complexity-threshold').value),
        force_method: document.getElementById('force-method').value,
        cache_enabled: document.getElementById('cache-enabled').checked,
        log_level: document.getElementById('log-level').value,
        max_file_size: parseInt(document.getElementById('max-file-size').value)
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/settings`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(settings)
        });
        
        if (response.ok) {
            showToast('Paramètres sauvegardés avec succès', 'success');
            currentSettings = settings;
        } else {
            throw new Error('Erreur sauvegarde');
        }
        
    } catch (error) {
        console.error('Erreur sauvegarde settings:', error);
        showToast('Erreur lors de la sauvegarde', 'error');
    }
}

function resetSettings() {
    if (!confirm('Réinitialiser tous les paramètres aux valeurs par défaut?')) {
        return;
    }
    
    // Valeurs par défaut
    document.getElementById('chunk-size').value = 500;
    document.getElementById('chunk-overlap').value = 50;
    document.getElementById('n-results').value = 3;
    document.getElementById('similarity-threshold').value = 0.5;
    document.getElementById('rerank-results').checked = true;
    document.getElementById('llm-temperature').value = 0.3;
    document.getElementById('llm-max-tokens').value = 1000;
    document.getElementById('text-density-threshold').value = 0.3;
    document.getElementById('visual-complexity-threshold').value = 0.5;
    document.getElementById('force-method').value = 'auto';
    document.getElementById('cache-enabled').checked = false;
    document.getElementById('max-file-size').value = 5;
    
    // Déclencher les événements
    document.querySelectorAll('.setting-item input, .setting-item select').forEach(el => {
        el.dispatchEvent(new Event('input'));
    });
    
    showToast('Paramètres réinitialisés', 'success');
}

function exportSettings() {
    const dataStr = JSON.stringify(currentSettings, null, 2);
    const dataBlob = new Blob([dataStr], {type: 'application/json'});
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'rag-settings.json';
    link.click();
    URL.revokeObjectURL(url);
    
    showToast('Configuration exportée', 'success');
}

// Utilitaires
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('fr-FR');
}

function showToast(message, type = 'info') {
    // Réutiliser le système de toast du frontend principal
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    toast.style.position = 'fixed';
    toast.style.bottom = '20px';
    toast.style.right = '20px';
    toast.style.padding = '15px 25px';
    toast.style.borderRadius = '8px';
    toast.style.background = type === 'success' ? '#27ae60' : type === 'error' ? '#e74c3c' : '#3498db';
    toast.style.color = 'white';
    toast.style.zIndex = '10000';
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// Analytics & KPIs
async function loadAnalytics() {
    try {
        const dateFrom = document.getElementById('date-from').value;
        const dateTo = document.getElementById('date-to').value;
        
        const response = await fetch(`${API_BASE_URL}/admin/analytics?from=${dateFrom}&to=${dateTo}`);
        const data = await response.json();
        
        queriesHistory = data.queries || [];
        
        // Afficher les requêtes
        displayQueriesTable(queriesHistory);
        
        // Calculer et afficher les métriques
        calculateMetrics(queriesHistory);
        
    } catch (error) {
        console.error('Erreur chargement analytics:', error);
        showToast('Erreur de chargement des analytics', 'error');
    }
}

function displayQueriesTable(queries) {
    const tbody = document.getElementById('queries-list');
    
    if (queries.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7">Aucune requête pour cette période</td></tr>';
        return;
    }
    
    tbody.innerHTML = queries.map(q => {
        const reliabilityClass = getReliabilityClass(q.reliability);
        const reliabilityBadge = `<span class="reliability-badge ${reliabilityClass}">${q.reliability}%</span>`;
        
        return `
            <tr>
                <td>${formatDate(q.timestamp)}</td>
                <td class="question-cell" title="${q.question}">${truncate(q.question, 50)}</td>
                <td>${q.response_time.toFixed(2)}s</td>
                <td>${q.tokens_used || '-'}</td>
                <td>${reliabilityBadge}</td>
                <td>${q.sources_count || 0} sources</td>
                <td>
                    <button onclick="viewQueryDetails('${q.id}')" class="btn-sm">👁️</button>
                </td>
            </tr>
        `;
    }).join('');
}

function getReliabilityClass(score) {
    if (score >= 80) return 'reliability-high';
    if (score >= 50) return 'reliability-medium';
    return 'reliability-low';
}

function calculateMetrics(queries) {
    if (queries.length === 0) {
        document.getElementById('min-time').textContent = '-';
        document.getElementById('max-time').textContent = '-';
        document.getElementById('median-time').textContent = '-';
        document.getElementById('total-tokens').textContent = '-';
        document.getElementById('avg-tokens').textContent = '-';
        document.getElementById('max-tokens').textContent = '-';
        document.getElementById('avg-reliability').textContent = '-';
        document.getElementById('excellent-count').textContent = '-';
        document.getElementById('poor-count').textContent = '-';
        return;
    }
    
    // Temps de réponse
    const times = queries.map(q => q.response_time).sort((a, b) => a - b);
    document.getElementById('min-time').textContent = `${times[0].toFixed(2)}s`;
    document.getElementById('max-time').textContent = `${times[times.length - 1].toFixed(2)}s`;
    document.getElementById('median-time').textContent = `${times[Math.floor(times.length / 2)].toFixed(2)}s`;
    
    // Tokens
    const tokens = queries.filter(q => q.tokens_used).map(q => q.tokens_used);
    if (tokens.length > 0) {
        const totalTokens = tokens.reduce((a, b) => a + b, 0);
        const avgTokens = totalTokens / tokens.length;
        const maxTokens = Math.max(...tokens);
        
        document.getElementById('total-tokens').textContent = totalTokens.toLocaleString();
        document.getElementById('avg-tokens').textContent = avgTokens.toFixed(0);
        document.getElementById('max-tokens').textContent = maxTokens.toLocaleString();
    }
    
    // Fiabilité
    const reliabilities = queries.map(q => q.reliability);
    const avgReliability = reliabilities.reduce((a, b) => a + b, 0) / reliabilities.length;
    const excellentCount = reliabilities.filter(r => r >= 80).length;
    const poorCount = reliabilities.filter(r => r < 50).length;
    
    document.getElementById('avg-reliability').textContent = `${avgReliability.toFixed(0)}%`;
    document.getElementById('excellent-count').textContent = excellentCount;
    document.getElementById('poor-count').textContent = poorCount;
}

function filterByDate() {
    loadAnalytics();
}

async function viewQueryDetails(id) {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/queries/${id}`);
        const query = await response.json();
        
        // Créer une modale pour afficher les détails
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.innerHTML = `
            <div class="modal-content">
                <span class="close" onclick="this.parentElement.parentElement.remove()">&times;</span>
                <h2>📊 Détails de la requête</h2>
                
                <div class="detail-section">
                    <h3>Question</h3>
                    <p>${query.question}</p>
                </div>
                
                <div class="detail-section">
                    <h3>Réponse</h3>
                    <p>${query.answer}</p>
                </div>
                
                <div class="detail-grid">
                    <div>
                        <strong>⏱️ Temps de réponse:</strong> ${query.response_time.toFixed(2)}s
                    </div>
                    <div>
                        <strong>🎫 Tokens utilisés:</strong> ${query.tokens_used || '-'}
                    </div>
                    <div>
                        <strong>🎯 Fiabilité:</strong> ${query.reliability}%
                    </div>
                    <div>
                        <strong>📅 Date:</strong> ${formatDate(query.timestamp)}
                    </div>
                </div>
                
                <div class="detail-section">
                    <h3>📚 Sources utilisées</h3>
                    <ul>
                        ${(query.sources || []).map(s => `<li>${s}</li>`).join('')}
                    </ul>
                </div>
                
                ${query.context ? `
                    <div class="detail-section">
                        <h3>📄 Contexte RAG</h3>
                        <pre>${query.context}</pre>
                    </div>
                ` : ''}
            </div>
        `;
        
        document.body.appendChild(modal);
        modal.style.display = 'block';
        
    } catch (error) {
        console.error('Erreur chargement détails:', error);
        showToast('Erreur lors du chargement des détails', 'error');
    }
}

// Knowledge Base
async function loadKnowledgeStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/knowledge/stats`);
        const stats = await response.json();
        
        document.getElementById('db-size').textContent = formatBytes(stats.size_bytes || 0);
        document.getElementById('vectors-count').textContent = (stats.vectors_count || 0).toLocaleString();
        document.getElementById('vector-dim').textContent = stats.dimensions || 384;
        
    } catch (error) {
        console.error('Erreur stats knowledge:', error);
    }
}

async function optimizeDatabase() {
    if (!confirm('Optimiser la base de données? Cela peut prendre quelques minutes.')) {
        return;
    }
    
    showToast('Optimisation en cours...', 'info');
    
    try {
        await fetch(`${API_BASE_URL}/admin/knowledge/optimize`, {
            method: 'POST'
        });
        
        showToast('Base de données optimisée', 'success');
        loadKnowledgeStats();
        
    } catch (error) {
        console.error('Erreur optimisation:', error);
        showToast('Erreur lors de l\'optimisation', 'error');
    }
}

async function rebuildIndex() {
    if (!confirm('Reconstruire l\'index? Tous les documents seront réindexés.')) {
        return;
    }
    
    showToast('Reconstruction de l\'index...', 'info');
    
    try {
        await fetch(`${API_BASE_URL}/admin/knowledge/rebuild`, {
            method: 'POST'
        });
        
        showToast('Index reconstruit avec succès', 'success');
        loadKnowledgeStats();
        
    } catch (error) {
        console.error('Erreur reconstruction:', error);
        showToast('Erreur lors de la reconstruction', 'error');
    }
}

async function exportKnowledge() {
    showToast('Export en cours...', 'info');
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/knowledge/export`);
        const blob = await response.blob();
        
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `knowledge-base-${Date.now()}.json`;
        link.click();
        URL.revokeObjectURL(url);
        
        showToast('Base de connaissances exportée', 'success');
        
    } catch (error) {
        console.error('Erreur export:', error);
        showToast('Erreur lors de l\'export', 'error');
    }
}

async function clearKnowledge() {
    if (!confirm('⚠️ ATTENTION: Vider la base de connaissances? Cette action est irréversible!')) {
        return;
    }
    
    if (!confirm('Êtes-vous vraiment sûr? Tous les documents seront supprimés.')) {
        return;
    }
    
    try {
        await fetch(`${API_BASE_URL}/reset`, {
            method: 'DELETE'
        });
        
        showToast('Base de connaissances vidée', 'success');
        loadKnowledgeStats();
        loadDashboard();
        
    } catch (error) {
        console.error('Erreur clear:', error);
        showToast('Erreur lors du vidage', 'error');
    }
}

// Helpers
function truncate(str, length) {
    if (!str) return '-';
    return str.length > length ? str.substring(0, length) + '...' : str;
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

// Modal CSS (ajouter dynamiquement)
const modalStyle = document.createElement('style');
modalStyle.textContent = `
.modal {
    display: none;
    position: fixed;
    z-index: 1000;
    left: 0;
    top: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0,0,0,0.5);
    overflow: auto;
}

.modal-content {
    background-color: #fefefe;
    margin: 5% auto;
    padding: 30px;
    border-radius: 12px;
    width: 80%;
    max-width: 800px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}

.close {
    color: #aaa;
    float: right;
    font-size: 28px;
    font-weight: bold;
    cursor: pointer;
}

.close:hover {
    color: #000;
}

.detail-section {
    margin: 20px 0;
    padding: 15px;
    background: #f8f9fa;
    border-radius: 8px;
}

.detail-section h3 {
    margin-bottom: 10px;
    color: #2c3e50;
}

.detail-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 15px;
    margin: 20px 0;
}

.detail-grid > div {
    padding: 15px;
    background: #f8f9fa;
    border-radius: 8px;
}

.detail-section pre {
    background: #2c3e50;
    color: #ecf0f1;
    padding: 15px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 0.9em;
}

.btn-sm {
    padding: 5px 10px;
    background: #667eea;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.9em;
}

.btn-sm:hover {
    background: #5568d3;
}

.btn-sm.btn-danger {
    background: #e74c3c;
}

.btn-sm.btn-danger:hover {
    background: #c0392b;
}

.question-cell {
    max-width: 300px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.badge {
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 0.85em;
    font-weight: 600;
}

.badge-ocr {
    background: #3498db;
    color: white;
}

.badge-vision {
    background: #9b59b6;
    color: white;
}

.badge-hybrid {
    background: #e74c3c;
    color: white;
}
`;
document.head.appendChild(modalStyle);
