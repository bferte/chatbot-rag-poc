# 🔧 Guide d'intégration Drupal

Ce guide explique comment intégrer le chatbot RAG dans votre site Drupal.

## Architecture d'intégration

```
┌──────────────────┐
│  Site Drupal     │
│                  │
│  ┌────────────┐  │      ┌─────────────┐
│  │  Module    │◄─┼──────┤  Backend    │
│  │  Chatbot   │  │ API  │  FastAPI    │
│  └────────────┘  │      │  + RAG      │
│                  │      └─────────────┘
│  ┌────────────┐  │
│  │  Block     │  │
│  │  Widget    │  │
│  └────────────┘  │
└──────────────────┘
```

## Option 1: Intégration Simple (Iframe)

### Avantages
- Très rapide à mettre en place
- Aucun code Drupal nécessaire
- Fonctionne avec n'importe quelle version de Drupal

### Étapes

1. **Héberger le frontend**
   ```bash
   # Copiez le frontend sur votre serveur
   scp -r frontend/* user@server:/var/www/chatbot/
   ```

2. **Créer un block Drupal**
   - Allez dans Structure > Block layout
   - Cliquez "Add custom block"
   - Type: Basic
   - Contenu:
   ```html
   <iframe 
     src="https://votre-domaine.com/chatbot/" 
     width="100%" 
     height="600px"
     style="border: none; border-radius: 10px;"
   ></iframe>
   ```

3. **Placer le block**
   - Placez le block dans la région de votre choix
   - Configuration > Block visibility (optionnel)

## Option 2: Module Drupal Custom (Recommandé)

### Structure du module

```
chatbot_rag/
├── chatbot_rag.info.yml
├── chatbot_rag.module
├── chatbot_rag.routing.yml
├── chatbot_rag.libraries.yml
├── js/
│   └── chatbot.js
├── css/
│   └── chatbot.css
└── src/
    ├── Controller/
    │   └── ChatbotController.php
    └── Plugin/
        └── Block/
            └── ChatbotBlock.php
```

### Fichiers du module

#### chatbot_rag.info.yml
```yaml
name: Chatbot RAG
type: module
description: 'Intégration du chatbot RAG avec recherche sémantique'
core_version_requirement: ^9 || ^10
package: Custom
dependencies:
  - drupal:block
```

#### chatbot_rag.routing.yml
```yaml
chatbot_rag.query:
  path: '/chatbot/query'
  defaults:
    _controller: '\Drupal\chatbot_rag\Controller\ChatbotController::query'
  methods: [POST]
  requirements:
    _permission: 'access content'

chatbot_rag.ingest:
  path: '/chatbot/ingest'
  defaults:
    _controller: '\Drupal\chatbot_rag\Controller\ChatbotController::ingest'
  methods: [POST]
  requirements:
    _permission: 'administer chatbot'
```

#### chatbot_rag.libraries.yml
```yaml
chatbot:
  version: 1.x
  js:
    js/chatbot.js: {}
  css:
    theme:
      css/chatbot.css: {}
  dependencies:
    - core/jquery
    - core/drupal
```

#### src/Plugin/Block/ChatbotBlock.php
```php
<?php

namespace Drupal\chatbot_rag\Plugin\Block;

use Drupal\Core\Block\BlockBase;

/**
 * Provides a 'Chatbot RAG' Block.
 *
 * @Block(
 *   id = "chatbot_rag_block",
 *   admin_label = @Translation("Chatbot RAG"),
 *   category = @Translation("Custom"),
 * )
 */
class ChatbotBlock extends BlockBase {

  /**
   * {@inheritdoc}
   */
  public function build() {
    return [
      '#theme' => 'chatbot_rag_widget',
      '#attached' => [
        'library' => [
          'chatbot_rag/chatbot',
        ],
        'drupalSettings' => [
          'chatbot_rag' => [
            'api_endpoint' => \Drupal::request()->getSchemeAndHttpHost() . '/chatbot/query',
          ],
        ],
      ],
    ];
  }

}
```

#### src/Controller/ChatbotController.php
```php
<?php

namespace Drupal\chatbot_rag\Controller;

use Drupal\Core\Controller\ControllerBase;
use Symfony\Component\HttpFoundation\JsonResponse;
use Symfony\Component\HttpFoundation\Request;
use GuzzleHttp\Client;

/**
 * Controller for Chatbot RAG endpoints.
 */
class ChatbotController extends ControllerBase {

  /**
   * Backend RAG API URL.
   */
  const RAG_API_URL = 'http://localhost:8000';

  /**
   * Handle chat query.
   */
  public function query(Request $request) {
    $data = json_decode($request->getContent(), TRUE);
    $question = $data['question'] ?? '';

    if (empty($question)) {
      return new JsonResponse(['error' => 'Question is required'], 400);
    }

    try {
      $client = new Client();
      $response = $client->post(self::RAG_API_URL . '/chat', [
        'json' => ['question' => $question],
        'timeout' => 30,
      ]);

      $result = json_decode($response->getBody(), TRUE);
      return new JsonResponse($result);

    } catch (\Exception $e) {
      \Drupal::logger('chatbot_rag')->error('Error: @message', [
        '@message' => $e->getMessage(),
      ]);
      return new JsonResponse([
        'error' => 'Service temporarily unavailable'
      ], 503);
    }
  }

  /**
   * Ingest Drupal content into RAG.
   */
  public function ingest(Request $request) {
    $data = json_decode($request->getContent(), TRUE);
    $content = $data['content'] ?? '';
    $source = $data['source'] ?? 'drupal';

    if (empty($content)) {
      return new JsonResponse(['error' => 'Content is required'], 400);
    }

    try {
      $client = new Client();
      $response = $client->post(self::RAG_API_URL . '/ingest/text', [
        'query' => [
          'content' => $content,
          'source' => $source,
        ],
      ]);

      $result = json_decode($response->getBody(), TRUE);
      return new JsonResponse($result);

    } catch (\Exception $e) {
      \Drupal::logger('chatbot_rag')->error('Error: @message', [
        '@message' => $e->getMessage(),
      ]);
      return new JsonResponse([
        'error' => 'Failed to ingest content'
      ], 500);
    }
  }

}
```

#### templates/chatbot-rag-widget.html.twig
```twig
<div id="chatbot-rag-widget" class="chatbot-widget">
  <button id="chatbot-toggle" class="chatbot-toggle">
    💬
  </button>
  
  <div id="chatbot-container" class="chatbot-container" style="display: none;">
    <div class="chatbot-header">
      <h3>Assistant IA</h3>
      <button id="chatbot-close" class="chatbot-close">×</button>
    </div>
    
    <div id="chatbot-messages" class="chatbot-messages">
      <div class="message bot-message">
        <div class="message-content">
          Bonjour ! Comment puis-je vous aider ?
        </div>
      </div>
    </div>
    
    <div class="chatbot-input">
      <input type="text" id="chatbot-input" placeholder="Posez votre question...">
      <button id="chatbot-send">➤</button>
    </div>
  </div>
</div>
```

#### js/chatbot.js
```javascript
(function ($, Drupal, drupalSettings) {
  'use strict';

  Drupal.behaviors.chatbotRag = {
    attach: function (context, settings) {
      const apiEndpoint = drupalSettings.chatbot_rag.api_endpoint;
      
      $('#chatbot-toggle', context).once('chatbot-toggle').click(function() {
        $('#chatbot-container').toggle();
      });

      $('#chatbot-close', context).once('chatbot-close').click(function() {
        $('#chatbot-container').hide();
      });

      $('#chatbot-send', context).once('chatbot-send').click(function() {
        sendMessage();
      });

      $('#chatbot-input', context).once('chatbot-input').keypress(function(e) {
        if (e.which === 13) {
          sendMessage();
        }
      });

      function sendMessage() {
        const input = $('#chatbot-input');
        const question = input.val().trim();
        
        if (!question) return;

        addMessage(question, 'user');
        input.val('');

        $.ajax({
          url: apiEndpoint,
          method: 'POST',
          contentType: 'application/json',
          data: JSON.stringify({ question: question }),
          success: function(response) {
            addMessage(response.answer, 'bot');
          },
          error: function() {
            addMessage('Désolé, une erreur s\'est produite.', 'bot');
          }
        });
      }

      function addMessage(text, sender) {
        const messagesContainer = $('#chatbot-messages');
        const messageHtml = `
          <div class="message ${sender}-message">
            <div class="message-content">${text}</div>
          </div>
        `;
        messagesContainer.append(messageHtml);
        messagesContainer.scrollTop(messagesContainer[0].scrollHeight);
      }
    }
  };

})(jQuery, Drupal, drupalSettings);
```

## Option 3: Auto-indexation du contenu Drupal

### Script d'indexation automatique

Créez un fichier `scripts/drupal_indexer.php`:

```php
<?php

/**
 * Script pour indexer automatiquement le contenu Drupal dans le RAG
 * À exécuter via Drush ou Cron
 */

use Drupal\node\Entity\Node;
use GuzzleHttp\Client;

function indexDrupalContent() {
  $client = new Client();
  $ragApiUrl = 'http://localhost:8000/ingest/text';
  
  // Récupérer tous les articles publiés
  $nids = \Drupal::entityQuery('node')
    ->condition('type', 'article')
    ->condition('status', 1)
    ->execute();
  
  $nodes = Node::loadMultiple($nids);
  
  foreach ($nodes as $node) {
    $title = $node->getTitle();
    $body = $node->get('body')->value;
    $content = "$title\n\n$body";
    
    try {
      $client->post($ragApiUrl, [
        'query' => [
          'content' => strip_tags($content),
          'source' => 'drupal_' . $node->id(),
        ],
      ]);
      
      echo "Indexed: $title\n";
    } catch (\Exception $e) {
      echo "Error indexing $title: " . $e->getMessage() . "\n";
    }
  }
}

indexDrupalContent();
```

### Commande Drush

```bash
drush php:script scripts/drupal_indexer.php
```

### Cron automatique

Dans `chatbot_rag.module`:

```php
/**
 * Implements hook_cron().
 */
function chatbot_rag_cron() {
  // Indexer le nouveau contenu toutes les heures
  $last_run = \Drupal::state()->get('chatbot_rag.last_index', 0);
  $current_time = time();
  
  if ($current_time - $last_run > 3600) {
    chatbot_rag_index_new_content();
    \Drupal::state()->set('chatbot_rag.last_index', $current_time);
  }
}
```

## Déploiement en production

### 1. Backend RAG sur serveur dédié

```bash
# Serveur backend (par exemple: backend.exemple.com)
git clone <votre-repo>
cd chatbot-rag-poc/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Installer Ollama
curl https://ollama.ai/install.sh | sh
ollama pull llama3.2

# Lancer avec systemd
sudo nano /etc/systemd/system/rag-backend.service
```

#### Service systemd
```ini
[Unit]
Description=RAG Chatbot Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/chatbot-rag/backend
Environment="PATH=/var/www/chatbot-rag/backend/venv/bin"
ExecStart=/var/www/chatbot-rag/backend/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable rag-backend
sudo systemctl start rag-backend
```

### 2. Nginx reverse proxy

```nginx
server {
    listen 80;
    server_name backend.exemple.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. Mettre à jour l'URL dans Drupal

Dans `ChatbotController.php`:
```php
const RAG_API_URL = 'https://backend.exemple.com';
```

## Sécurité

### 1. Authentification API

Ajoutez un token d'authentification:

```python
# backend/app.py
from fastapi import Header, HTTPException

API_TOKEN = "votre_token_secret"

@app.post("/chat")
async def chat(query: Query, authorization: str = Header(None)):
    if authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")
    # ... reste du code
```

### 2. Rate limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, query: Query):
    # ... code
```

## Monitoring

### Logs

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('rag_chatbot.log'),
        logging.StreamHandler()
    ]
)
```

### Métriques

Utilisez Prometheus + Grafana pour surveiller:
- Nombre de requêtes
- Temps de réponse
- Erreurs
- Utilisation mémoire/CPU

## Support

Pour toute question sur l'intégration Drupal, consultez:
- Documentation Drupal: https://www.drupal.org/docs
- API Drupal: https://api.drupal.org
