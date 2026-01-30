// Configuration
const API_BASE_URL = 'http://localhost:8000';

// État de l'application
let isLoading = false;

// Initialisation
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    
    // Auto-scroll pour les messages
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.scrollTop = chatMessages.scrollHeight;
});

// Gestion des messages
async function sendMessage() {
    const input = document.getElementById('userInput');
    const question = input.value.trim();
    
    if (!question || isLoading) return;
    
    // Afficher le message utilisateur
    addMessage(question, 'user');
    input.value = '';
    
    // Désactiver l'input pendant le traitement
    setLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question })
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Afficher la réponse du bot avec KPIs
        addMessage(data.answer, 'bot', data.sources, data.kpis);
        
    } catch (error) {
        console.error('Erreur:', error);
        addMessage(
            "Désolé, une erreur s'est produite. Assurez-vous que le backend est démarré (port 8000) et qu'Ollama est en cours d'exécution.",
            'bot'
        );
        showToast('Erreur de connexion au serveur', 'error');
    } finally {
        setLoading(false);
    }
}

function addMessage(text, sender, sources = [], kpis = null) {
    const chatMessages = document.getElementById('chatMessages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const textP = document.createElement('p');
    textP.textContent = text;
    contentDiv.appendChild(textP);
    
    // Ajouter les sources si présentes
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = `<strong>📚 Sources:</strong> ${sources.join(', ')}`;
        contentDiv.appendChild(sourcesDiv);
    }
    
    // Ajouter les KPIs si présents (pour les réponses du bot)
    if (kpis && sender === 'bot') {
        const kpisDiv = document.createElement('div');
        kpisDiv.className = 'message-kpis';
        
        const responseTimeClass = kpis.response_time_category || 'acceptable';
        const confidenceClass = kpis.confidence_level || 'fiable';
        
        kpisDiv.innerHTML = `
            <div class="kpi-row">
                <span class="kpi-item kpi-${responseTimeClass}">⚡ ${kpis.response_time_ms}ms</span>
                <span class="kpi-item kpi-${confidenceClass}">🎯 ${(kpis.confidence_score * 100).toFixed(0)}%</span>
                <span class="kpi-item">🎫 ${kpis.tokens_used} tokens</span>
                <span class="kpi-item">📚 ${kpis.num_sources} sources</span>
            </div>
        `;
        contentDiv.appendChild(kpisDiv);
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Auto-scroll
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function clearChat() {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = `
        <div class="message bot-message">
            <div class="message-content">
                <p>👋 Conversation effacée. Posez-moi vos questions !</p>
            </div>
        </div>
    `;
}

function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Gestion des fichiers
async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) {
        showToast('Veuillez sélectionner un fichier', 'error');
        return;
    }
    
    showLoadingOverlay(true);
    
    try {
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_BASE_URL}/ingest/file`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        
        showToast(`✅ ${file.name} ajouté avec succès (${data.chunks} chunks)`, 'success');
        fileInput.value = '';
        
        // Recharger les stats
        await loadStats();
        
    } catch (error) {
        console.error('Erreur:', error);
        showToast('❌ Erreur lors de l\'upload du fichier', 'error');
    } finally {
        showLoadingOverlay(false);
    }
}

// Ajout de texte manuel
async function addText() {
    const textarea = document.getElementById('manualText');
    const text = textarea.value.trim();
    
    if (!text) {
        showToast('Veuillez entrer du texte', 'error');
        return;
    }
    
    showLoadingOverlay(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/ingest/text?source=manual&content=${encodeURIComponent(text)}`, {
            method: 'POST',
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        showToast('✅ Texte ajouté avec succès', 'success');
        textarea.value = '';
        
        // Recharger les stats
        await loadStats();
        
    } catch (error) {
        console.error('Erreur:', error);
        showToast('❌ Erreur lors de l\'ajout du texte', 'error');
    } finally {
        showLoadingOverlay(false);
    }
}

// Charger des données d'exemple
async function loadExample() {
    const exampleText = `
# Entreprise TechInnovate

## À propos de nous
TechInnovate est une entreprise de développement logiciel fondée en 2020. Nous sommes spécialisés dans les solutions d'intelligence artificielle et le cloud computing.

## Notre équipe
- Marie Dupont - CEO
- Jean Martin - CTO
- Sophie Bernard - Directrice Marketing
- Pierre Leroy - Responsable Développement

## Services
Nous proposons trois services principaux:
1. Développement d'applications web et mobile
2. Solutions d'intelligence artificielle sur mesure
3. Consulting en transformation digitale

## Contact
Email: contact@techinnovate.fr
Téléphone: +33 1 23 45 67 89
Adresse: 123 Avenue de l'Innovation, 75001 Paris

## Horaires d'ouverture
Du lundi au vendredi: 9h00 - 18h00
Fermé le week-end et jours fériés
    `;
    
    showLoadingOverlay(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/ingest/text?source=example&content=${encodeURIComponent(exampleText)}`, {
            method: 'POST',
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        showToast('✅ Données d\'exemple chargées', 'success');
        await loadStats();
        
        // Suggérer une question
        setTimeout(() => {
            addMessage(
                "Les données d'exemple ont été chargées ! Essayez de poser des questions comme:\n\n• Qui est le CEO de TechInnovate?\n• Quels sont les services proposés?\n• Quels sont les horaires d'ouverture?",
                'bot'
            );
        }, 500);
        
    } catch (error) {
        console.error('Erreur:', error);
        showToast('❌ Erreur lors du chargement des exemples', 'error');
    } finally {
        showLoadingOverlay(false);
    }
}

// Statistiques
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        
        document.getElementById('doc-count').textContent = data.total_documents || 0;
        document.getElementById('model-name').textContent = data.model || '-';
        
    } catch (error) {
        console.error('Erreur lors du chargement des stats:', error);
        document.getElementById('doc-count').textContent = '?';
        document.getElementById('model-name').textContent = 'Erreur';
    }
}

// Réinitialiser la base de données
async function resetDatabase() {
    if (!confirm('⚠️ Êtes-vous sûr de vouloir supprimer tous les documents?')) {
        return;
    }
    
    showLoadingOverlay(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/reset`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP: ${response.status}`);
        }
        
        showToast('✅ Base de données réinitialisée', 'success');
        await loadStats();
        clearChat();
        
    } catch (error) {
        console.error('Erreur:', error);
        showToast('❌ Erreur lors de la réinitialisation', 'error');
    } finally {
        showLoadingOverlay(false);
    }
}

// Utilitaires UI
function setLoading(loading) {
    isLoading = loading;
    const sendBtn = document.getElementById('sendBtn');
    const userInput = document.getElementById('userInput');
    
    sendBtn.disabled = loading;
    userInput.disabled = loading;
    
    if (loading) {
        sendBtn.textContent = '⏳';
    } else {
        sendBtn.textContent = '➤';
    }
}

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function showLoadingOverlay(show) {
    const overlay = document.getElementById('loadingOverlay');
    overlay.style.display = show ? 'flex' : 'none';
}
