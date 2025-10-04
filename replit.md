# WAX Alert Bot

## Overview

This is a Telegram bot that provides real-time cryptocurrency price tracking and alert notifications for the WAX token. The bot allows users to monitor WAX price movements, set custom price alerts, and receive notifications when target prices are reached. It integrates with CoinGecko API for market data and uses the python-telegram-bot library for Telegram interactions.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Framework
- **Technology**: Python Telegram Bot (python-telegram-bot library)
- **Pattern**: Async/await for handling concurrent user requests
- **Rationale**: The async architecture allows the bot to handle multiple users simultaneously without blocking, essential for real-time alert monitoring

### Command Structure
- **Command Handlers**: Separate async functions for each bot command (/start, /help, /price, /alert, /alerts, /remove)
- **Callback Handlers**: Interactive inline keyboard buttons for user-friendly navigation
- **Design Choice**: Combines traditional command-based interaction with modern inline buttons for better UX

### Alert System
- **Storage**: In-memory dictionary (`user_alerts`) for storing user price alerts
- **Structure**: Key-value pairs mapping user IDs to alert configurations
- **Limitation**: Data is not persisted across bot restarts (volatile storage)
- **Trade-off**: Simplicity and speed over persistence; suitable for MVP or low-stakes alerts

### Data Visualization
- **Library**: Matplotlib with 'Agg' backend (non-GUI)
- **Purpose**: Generate 7-day price chart images for visual market analysis
- **Implementation**: Server-side chart generation sent as image attachments
- **Rationale**: Provides visual context beyond raw numbers without requiring client-side rendering

### Configuration Management
- **Method**: Environment variables for sensitive data (BOT_TOKEN)
- **Security**: Keeps API tokens out of source code
- **Best Practice**: Follows 12-factor app principles for configuration

## External Dependencies

### Third-Party APIs
- **CoinGecko API** (`api.coingecko.com/api/v3`)
  - Purpose: Fetch real-time WAX token price data and historical market charts
  - Endpoint: `/coins/wax/market_chart`
  - Parameters: vs_currency (USD), time ranges (hours/days)
  - No authentication required for basic tier

### Python Libraries
- **python-telegram-bot**: Core Telegram Bot API wrapper for sending/receiving messages
- **requests**: HTTP client for external API calls to CoinGecko
- **matplotlib**: Chart generation and data visualization
- **asyncio**: Asynchronous task management and concurrent execution

### Platform Services
- **Telegram Bot API**: Message delivery, command processing, and user interaction platform
- **Bot Token**: Authentication via BotFather-generated token stored in environment variables

### Data Flow
1. User sends command via Telegram
2. Bot receives update through Telegram Bot API
3. Bot queries CoinGecko API for price data (if needed)
4. Bot processes data, generates visualizations (if applicable)
5. Bot sends formatted response back through Telegram