# 🛡️ AuditLog AI: Premium Laravel Log Monitoring

AuditLog AI is an advanced, AI-powered log monitoring solution designed specifically for Laravel applications. it uses **Watchdog** for real-time file system events, **Groq AI (Llama 3)** for intelligent error analysis, and **Streamlit** for a premium, high-end dashboard experience.

![AuditLog Banner](https://laravel.com/img/logomark.min.svg) <!-- Using Laravel logo as a placeholder -->

## ✨ Features

- **🚀 Real-time Monitoring**: Automatically detects new log entries in your Laravel `storage/logs` directory.
- **🤖 AI-Powered Analysis**: Each error is analyzed by Llama 3 to provide:
  - An Arabic summary of the issue.
  - A technical English fix/solution.
  - Severity scoring (1-10) and categorization (Database, Auth, Logic, etc.).
- **📊 Premium Dashboard**:
  - **Live Metrics**: Real-time counters for Total Issues and Critical Errors.
  - **Visual Analytics**: Interactive charts for severity distribution and category breakdown.
  - **Deep Search**: Filter logs by source file, category, or severity.
- **📁 Multi-line Support**: Correctly parses complex Laravel stack traces and multi-line error messages.
- **🐳 Docker Ready**: Full containerization support for easy deployment.

## 🛠️ Technology Stack

- **Python 3.10+**
- **Watchdog**: For file system monitoring.
- **Streamlit**: For the interactive dashboard.
- **Plotly**: For data visualization.
- **SQLite**: Local storage for log history and AI analysis.
- **Groq API**: High-performance AI inference.

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher.
- A Groq API Key (get one at [console.groq.com](https://console.groq.com/)).

### Local Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd AduitLog
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment**:
   Create a `.env` file in the root directory and add your API key:
   ```env
   GROQ_API_KEY=your_gsk_api_key_here
   LOG_DIRECTORY=/path/to/your/laravel/project/storage/logs
   ```

4. **Run the Agent**:
   The agent monitors the logs and performs AI analysis.
   ```bash
   python agent.py
   ```

5. **Launch the Dashboard**:
   Open a new terminal and run:
   ```bash
   streamlit run dashboard.py
   ```

### Running with Docker

If you prefer using Docker, ensure your `.env` is configured, then run:

```bash
docker-compose up --build
```

The dashboard will be available at `http://localhost:8501`.

## 📁 Project Structure

- `agent.py`: The background worker that watches log files and calls the AI.
- `dashboard.py`: The Streamlit-based web interface.
- `requirements.txt`: Python dependencies.
- `docker-compose.yml`: Docker services configuration.
- `logs_analysis.db`: SQLite database (generated on first run).

## 🛡️ License

This project is open-source and available under the MIT License.

---
*Built with ❤️ for the Laravel Community by Anti-Gravity AI.*
