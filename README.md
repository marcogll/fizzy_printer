<p align="center">
  <a href="https://soul23.mx">
    <picture>
      <source
        media="(prefers-color-scheme: dark)"
        srcset="https://raw.githubusercontent.com/marcogll/mg_data_storage/refs/heads/main/soul23/logo/soul23_logo_wh.png">
      <source
        media="(prefers-color-scheme: light)"
        srcset="https://raw.githubusercontent.com/marcogll/mg_data_storage/refs/heads/main/soul23/logo/soul23_logo_blk.png">
      <img
        src="https://raw.githubusercontent.com/marcogll/mg_data_storage/refs/heads/main/soul23/logo/soul23_logo_blk.png"
        width="110"
        alt="Soul:23">
    </picture>
  </a>
</p>

<h1 align="center">Receipt Printer Task Manager</h1>


[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

<p align="center">
  Python-based task management system that prints tasks to a thermal receipt printer and integrates with multiple services.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3a3a3a?style=flat-square&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/OpenAI-3a3a3a?style=flat-square&logo=openai&logoColor=white">
  <img src="https://img.shields.io/badge/Gmail-3a3a3a?style=flat-square&logo=gmail&logoColor=white">
  <img src="https://img.shields.io/badge/Telegram-3a3a3a?style=flat-square&logo=telegram&logoColor=white">
</p>

---

## Description

Python-based task management system that prints tasks to a thermal receipt printer and integrates with multiple services. Extracts tasks from Gmail automatically, parses and prioritizes them with AI, and detects duplicates using vector embeddings.

Integrates Gmail, Slack, Calendar and Notion via Arcade.dev, with OpenAI for task parsing and a local SQLite database (or Turso) for storage.

## Features

- Print tasks to thermal receipt printers
- Extract tasks from Gmail automatically
- AI-powered task parsing and prioritization
- Duplicate detection using vector embeddings
- Integration with multiple services (Gmail, Slack, Calendar, Notion) via Arcade.dev

## Installation

```bash
# Clone the repository
git clone https://github.com/CodingWithLewis/ReceiptPrinterAgent
cd receipt-printer-tasks

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

## Configuration

Required environment variables:
- `ARCADE_API_KEY` - Get from [arcade.dev](https://arcade.dev)
- `OPENAI_API_KEY` - OpenAI API key
- `TURSO_DATABASE_URL` - Database URL (optional, uses local SQLite by default)
- `TURSO_AUTH_TOKEN` - Database auth token (if using Turso)

## Usage

### Extract tasks from Gmail
```bash
python agent.py
```

### Create a task from text
```bash
python main.py
```

### Use Arcade tools
```bash
python tools.py
```

### Setup database
```bash
python setup_database.py
```

## Requirements

- Python 3.8+
- Thermal receipt printer (USB)
- API keys for OpenAI and Arcade.dev

## License

MIT License - see LICENSE file for details.