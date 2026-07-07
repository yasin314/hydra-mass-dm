# Hydra Bot v2.0 - Production Grade Discord Bot

> A complete rewrite from ground up with modern best practices, security hardening, and professional code quality.

## 🚀 Features

- **Modern Architecture**: Cog-based command system (discord.py 2.0+)
- **Security First**: Environment-based config, no hardcoded tokens
- **Database-Backed**: SQLite whitelist with proper async handling
- **Structured Logging**: File rotation, debug logs, audit trails
- **Type Hints**: Full typing for IDE support and code clarity
- **Error Handling**: Comprehensive exception management with graceful fallbacks
- **Rate Limiting**: Built-in cooldowns and Discord API compliance
- **Modular**: Commands organized into logical cogs (messaging, moderation, admin)

## 📋 Requirements

- Python 3.10+
- discord.py 2.3+
- python-dotenv

## 🔧 Installation

```bash
# Clone repository
git clone https://github.com/yasin314/hydra-mass-dm.git
cd hydra-mass-dm

# Install dependencies
make install

# Create .env from example
cp .env.example .env

# Edit .env with your config
# nano .env
```

## ⚙️ Configuration

Create a `.env` file in the root directory:

```env
# Discord Bot Configuration
DISCORD_BOT_TOKEN=your_bot_token_here
COMMAND_PREFIX=!
GUILD_ID=123456789
LOG_LEVEL=INFO
MAX_SPAM_MESSAGES=50
RATE_LIMIT_COOLDOWN=2
DB_PATH=bot_data/whitelist.db
```

### Getting Your Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" and click "Add Bot"
4. Copy the token and paste into `.env`
5. Enable these **Privileged Gateway Intents**:
   - Message Content Intent
   - Server Members Intent

## 🏃 Running the Bot

```bash
# Using Makefile
make run

# Or directly
python run.py

# Or with asyncio loop
python main.py
```

## 📚 Commands

### Messaging

```
!massdm <message>                    - Send message to all members
!dm <@user> <message>                - DM a specific member
!spamuser <@user> <amount> <message> - Spam a member (max 50)
```

### Moderation

```
!changenick all <nickname>           - Change all nicknames
!changenick <@user> <nickname>       - Change specific nickname
!grantadmin all                      - Grant admin to all
!grantadmin <@user>                  - Grant admin to specific user
```

### Info

```
!help                                - Show all commands
!botinfo                             - Bot information
!whitelist add <@user>               - Add user to whitelist (owner only)
```

## 🔐 Security Improvements (v2.0)

✅ Environment-based secrets (no hardcoded tokens)
✅ Database-backed whitelist (not plaintext files)
✅ Async/await for proper concurrency
✅ Permission validation before operations
✅ Proper error handling and logging
✅ Rate limiting to prevent API abuse
✅ Owner-only commands for sensitive operations
✅ Type hints for code safety
✅ Structured logging with audit trails
✅ Discord.py 2.0+ with modern API

## 📊 Logging

Logs are stored in `logs/` directory with automatic rotation:

- `bot.log` - Main bot events
- `messaging.log` - DM operations
- `moderation.log` - Moderation commands
- `admin.log` - Admin operations
- `database.log` - Database operations

View logs:

```bash
tail -f logs/bot.log
```

## 🛠️ Development

```bash
# Install dev dependencies
make dev

# Format code
make format

# Run linters
make lint

# Run tests
make test

# Clean up
make clean
```

## 📁 Project Structure

```
hydra-bot/
├── main.py              # Bot core with cog loader
├── run.py               # Entry point
├── config.py            # Configuration management
├── database.py          # SQLite wrapper
├── logger_config.py     # Logging setup
├── cogs/
│   ├── messaging.py     # DM/spam commands
│   ├── moderation.py    # Nickname/admin commands
│   └── admin.py         # Admin/info commands
├── logs/                # Application logs
├── bot_data/            # Database files
├── .env.example         # Configuration template
├── requirements.txt     # Dependencies
├── pyproject.toml       # Build config
└── Makefile             # Development tasks
```

## ⚠️ Disclaimer

This tool is for educational purposes only. Users are responsible for complying with Discord's Terms of Service. Unauthorized access to or disruption of Discord services is prohibited.

## 📝 Changelog

### v2.0.0

- Complete rewrite with discord.py 2.3+
- Cog-based architecture
- Environment configuration
- SQLite database for whitelist
- Structured logging with rotation
- Full type hints
- Proper async/await patterns
- Comprehensive error handling
- Rate limiting
- Production-ready code quality

### v1.0.0

- Initial release

## 📄 License

Educational use only. See LICENSE file.
