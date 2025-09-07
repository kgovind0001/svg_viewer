/**
 * AI Assistant Module for EPICS Archiver Appliance Viewer
 * 
 * This module provides a professional AI chatbot interface that can be easily
 * customized and scaled for larger applications. It includes:
 * - Modular architecture for easy maintenance
 * - Professional chat interface with typing indicators
 * - Error handling and status management
 * - Context-aware responses based on current viewer state
 * - Extensible API integration
 */

// AI Assistant Configuration
const AIAssistantConfig = {
    // API Configuration - Update these URLs to point to your AI service
    apiEndpoint: '/api/ai/chat', // Default endpoint - customize as needed
    apiKey: null, // Set this if your API requires authentication
    timeout: 30000, // 30 seconds timeout
    
    // Chat Configuration
    maxMessageLength: 1000,
    maxChatHistory: 50, // Maximum messages to keep in memory
    typingDelay: 1000, // Delay before showing typing indicator (ms)
    
    // UI Configuration
    autoScroll: true,
    showTimestamps: true,
    enableMarkdown: true
};

/**
 * AI Assistant Service Module
 * Handles all API communication and data processing
 */
const AIAssistantService = {
    /**
     * Send a message to the AI API
     * @param {string} message - User message
     * @param {Object} context - Current viewer context
     * @returns {Promise} - API response
     */
    async sendMessage(message, context = {}) {
        const requestData = {
            message: message,
            context: {
                currentPVs: context.currentPVs || [],
                timeRange: context.timeRange || {},
                plotType: context.plotType || 'scatter',
                binSize: context.binSize || 0,
                timestamp: new Date().toISOString()
            }
        };

        const requestOptions = {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(AIAssistantConfig.apiKey && { 'Authorization': `Bearer ${AIAssistantConfig.apiKey}` })
            },
            body: JSON.stringify(requestData),
            timeout: AIAssistantConfig.timeout
        };

        try {
            const response = await fetch(AIAssistantConfig.apiEndpoint, requestOptions);
            
            if (!response.ok) {
                throw new Error(`API request failed: ${response.status} ${response.statusText}`);
            }
            
            const data = await response.json();
            return {
                success: true,
                data: data
            };
        } catch (error) {
            console.error('AI Assistant API Error:', error);
            return {
                success: false,
                error: error.message
            };
        }
    },

    /**
     * Get current viewer context for AI
     * @returns {Object} - Current viewer state
     */
    getViewerContext() {
        if (typeof viewerVars === 'undefined') {
            return {};
        }
        console.log("viewerVars",viewerVars)
        return {
            currentPVs: viewerVars.pvs || [],
            timeRange: {
                start: viewerVars.start ? viewerVars.start.toISOString() : null,
                end: viewerVars.end ? viewerVars.end.toISOString() : null
            },
            plotType: viewerVars.plotType === viewerVars.plotTypeEnum?.SCATTER_2D ? 'scatter' : '3d',
            binSize: viewerVars.binSize || 0,
            binningOperator: viewerVars.currentBinningOperator || 'lastSample',
            userFixedBinSize: viewerVars.userFixedBinSize || false
        };
    }
};

/**
 * AI Assistant UI Module
 * Handles all user interface interactions and display
 */
const AIAssistantUI = {
    /**
     * Add a message to the chat interface
     * @param {string} content - Message content
     * @param {string} type - Message type ('user' or 'assistant')
     * @param {boolean} isError - Whether this is an error message
     */
    addMessage(content, type = 'assistant', isError = false) {
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!messagesContainer) return;

        const messageDiv = document.createElement('div');
        messageDiv.className = `ai-message ai-${type}-message`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'ai-message-content';
        
        if (isError) {
            contentDiv.className += ' ai-error-message';
        }
        
        contentDiv.innerHTML = this.formatMessage(content, type);
        messageDiv.appendChild(contentDiv);
        
        if (AIAssistantConfig.showTimestamps) {
            const timeDiv = document.createElement('div');
            timeDiv.className = 'ai-message-time';
            timeDiv.textContent = this.getCurrentTime();
            messageDiv.appendChild(timeDiv);
        }
        
        messagesContainer.appendChild(messageDiv);
        
        // Auto-scroll to bottom
        if (AIAssistantConfig.autoScroll) {
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
        
        // Limit chat history
        this.limitChatHistory();
    },

    /**
     * Format message content based on type and configuration
     * @param {string} content - Raw message content
     * @param {string} type - Message type
     * @returns {string} - Formatted HTML content
     */
    formatMessage(content, type) {
        if (type === 'user') {
            return content;
        }
        
        // Basic markdown-like formatting for assistant messages
        if (AIAssistantConfig.enableMarkdown) {
            content = content
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\*(.*?)\*/g, '<em>$1</em>')
                .replace(/`(.*?)`/g, '<code>$1</code>')
                .replace(/\n/g, '<br>');
        }
        
        return content;
    },

    /**
     * Get current time formatted for display
     * @returns {string} - Formatted time string
     */
    getCurrentTime() {
        return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    },

    /**
     * Show typing indicator
     */
    showTypingIndicator() {
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!messagesContainer) return;

        const typingDiv = document.createElement('div');
        typingDiv.className = 'ai-message ai-assistant-message ai-typing-indicator show';
        typingDiv.id = 'aiTypingIndicator';
        
        typingDiv.innerHTML = `
            <div class="ai-message-content">
                <strong>AI Assistant:</strong> is typing
                <div class="ai-typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        
        messagesContainer.appendChild(typingDiv);
        
        if (AIAssistantConfig.autoScroll) {
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    },

    /**
     * Hide typing indicator
     */
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('aiTypingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    },

    /**
     * Update status message
     * @param {string} message - Status message
     * @param {string} type - Status type ('info', 'success', 'error')
     */
    updateStatus(message, type = 'info') {
        const statusElement = document.getElementById('aiChatStatus');
        if (!statusElement) return;

        statusElement.textContent = message;
        statusElement.className = `ai-chat-status ai-${type}-message`;
        
        // Clear status after 3 seconds
        setTimeout(() => {
            statusElement.textContent = '';
            statusElement.className = 'ai-chat-status';
        }, 3000);
    },

    /**
     * Limit chat history to prevent memory issues
     */
    limitChatHistory() {
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!messagesContainer) return;

        const messages = messagesContainer.querySelectorAll('.ai-message');
        if (messages.length > AIAssistantConfig.maxChatHistory) {
            const messagesToRemove = messages.length - AIAssistantConfig.maxChatHistory;
            for (let i = 0; i < messagesToRemove; i++) {
                messages[i].remove();
            }
        }
    },

    /**
     * Clear chat history
     */
    clearChat() {
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!messagesContainer) return;

        messagesContainer.innerHTML = `
            <div class="ai-message ai-assistant-message">
                <div class="ai-message-content">
                    <strong>AI Assistant:</strong> Hello! I'm here to help you with your EPICS Archiver Appliance data analysis. You can ask me questions about your PVs, data trends, or get help with using the viewer.
                </div>
                <div class="ai-message-time">Just now</div>
            </div>
        `;
    }
};

/**
 * Main AI Assistant Module
 * Orchestrates the entire AI assistant functionality
 */
const AIAssistant = {
    isInitialized: false,
    chatHistory: [],

    /**
     * Initialize the AI Assistant
     */
    init() {
        if (this.isInitialized) return;

        this.setupEventListeners();
        this.isInitialized = true;
        
        console.log('AI Assistant initialized successfully');
    },

    /**
     * Setup event listeners for the chat interface
     */
    setupEventListeners() {
        const chatInput = document.getElementById('aiChatInput');
        const sendButton = document.getElementById('aiSendButton');
        
        if (!chatInput || !sendButton) {
            console.error('AI Assistant: Required DOM elements not found');
            return;
        }

        // Send message on button click
        sendButton.addEventListener('click', () => {
            this.sendMessage();
        });

        // Send message on Enter key
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Handle input changes
        chatInput.addEventListener('input', (e) => {
            const message = e.target.value.trim();
            sendButton.disabled = message.length === 0 || message.length > AIAssistantConfig.maxMessageLength;
        });

        // Modal events
        $('#aiAssistantModal').on('shown.bs.modal', () => {
            chatInput.focus();
        });

        $('#aiAssistantModal').on('hidden.bs.modal', () => {
            chatInput.value = '';
            sendButton.disabled = false;
        });
    },

    /**
     * Send a message to the AI assistant
     */
    async sendMessage() {
        const chatInput = document.getElementById('aiChatInput');
        const sendButton = document.getElementById('aiSendButton');
        
        if (!chatInput || !sendButton) return;

        const message = chatInput.value.trim();
        if (!message || message.length > AIAssistantConfig.maxMessageLength) {
            AIAssistantUI.updateStatus('Message is too long or empty', 'error');
            return;
        }

        // Clear input and disable send button
        chatInput.value = '';
        sendButton.disabled = true;
        
        // Add user message to chat
        AIAssistantUI.addMessage(message, 'user');
        
        // Add to chat history
        this.chatHistory.push({
            role: 'user',
            content: message,
            timestamp: new Date().toISOString()
        });

        // Show typing indicator after delay
        const typingTimeout = setTimeout(() => {
            AIAssistantUI.showTypingIndicator();
        }, AIAssistantConfig.typingDelay);

        try {
            // Get current viewer context
            const context = AIAssistantService.getViewerContext();
            
            // Send message to AI service
            const response = await AIAssistantService.sendMessage(message, context);
            
            // Clear typing indicator
            clearTimeout(typingTimeout);
            AIAssistantUI.hideTypingIndicator();
            
            if (response.success) {
                // Add AI response to chat
                const aiResponse = response.data.response || response.data.message || 'I received your message but couldn\'t generate a response.';
                AIAssistantUI.addMessage(aiResponse, 'assistant');
                
                // Add to chat history
                this.chatHistory.push({
                    role: 'assistant',
                    content: aiResponse,
                    timestamp: new Date().toISOString()
                });
                
                AIAssistantUI.updateStatus('Response received', 'success');
            } else {
                // Handle error
                const errorMessage = response.error || 'Failed to get response from AI service';
                AIAssistantUI.addMessage(`Sorry, I encountered an error: ${errorMessage}`, 'assistant', true);
                AIAssistantUI.updateStatus('Error: ' + errorMessage, 'error');
            }
        } catch (error) {
            // Clear typing indicator
            clearTimeout(typingTimeout);
            AIAssistantUI.hideTypingIndicator();
            
            // Handle unexpected errors
            const errorMessage = 'An unexpected error occurred. Please try again.';
            AIAssistantUI.addMessage(errorMessage, 'assistant', true);
            AIAssistantUI.updateStatus('Unexpected error occurred', 'error');
            
            console.error('AI Assistant unexpected error:', error);
        } finally {
            // Re-enable send button
            sendButton.disabled = false;
            chatInput.focus();
        }
    },

    /**
     * Get chat history (for debugging or export)
     * @returns {Array} - Chat history
     */
    getChatHistory() {
        return this.chatHistory;
    },

    /**
     * Clear chat history
     */
    clearChatHistory() {
        this.chatHistory = [];
        AIAssistantUI.clearChat();
    },

    /**
     * Update API configuration
     * @param {Object} config - New configuration
     */
    updateConfig(config) {
        Object.assign(AIAssistantConfig, config);
        console.log('AI Assistant configuration updated:', config);
    }
};

// Export for global access
window.AIAssistant = AIAssistant;
window.AIAssistantConfig = AIAssistantConfig;
