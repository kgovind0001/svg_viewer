# EPICS Archiver Appliance SVG Viewer

A FastAPI-based SVG viewer with integrated AI assistant for EPICS Archiver Appliance data analysis.

## Features

- **Modern FastAPI Backend**: High-performance async API with automatic OpenAPI documentation
- **AI Assistant Integration**: Context-aware AI chatbot for data analysis assistance
- **Proxy Functionality**: Seamless forwarding of requests to EPICS Archiver Appliance
- **Professional Architecture**: Modular, scalable codebase with proper separation of concerns
- **Configuration Management**: Environment-based configuration with Pydantic settings
- **Static File Serving**: Efficient serving of viewer assets and libraries

## Project Structure

```
svg_viewer/
│   ├── api/                      # API routes
│   │   ├── ai_routes.py         # AI assistant endpoints
│   │   └── proxy_routes.py      # Proxy endpoints
│   ├── core/                     # Core functionality
│   │   └── config.py            # Configuration management
│   ├── models/                   # Pydantic data models
│   │   └── ai_models.py         # AI-related models
│   ├── services/                 # Business logic services
│   │   ├── ai_service.py        # AI processing service
│   │   └── proxy_service.py     # Proxy service
│   ├── static/                   # Static files (moved from root)
│   │   ├── lib/                 # JavaScript libraries
│   │   ├── archViewer.html      # Main viewer HTML
│   │   ├── archViewer.js        # Viewer JavaScript
│   │   └── ai-assistant.js      # AI assistant frontend
│   ├── main.py                  # FastAPI application
│   └── __init__.py
├── tests/                        # Test files
├── docs/                         # Documentation
├── run.py                       # Startup script
├── requirements.txt             # Python dependencies
├── env.example                  # Environment configuration template
└── README.md                    # This file
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd svg_viewer
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment** (optional):
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

## Usage

### Quick Start

Run the application with default settings:

```bash
python main.py
```

The application will start on `http://localhost:16000`

### Configuration

The application can be configured through environment variables or a `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `16000` | Server port |
| `DEBUG` | `false` | Enable debug mode |
| `RETRIEVAL_URL` | `http://localhost:17668/retrieval` | EPICS Archiver Appliance URL |
| `LOG_LEVEL` | `INFO` | Logging level |
