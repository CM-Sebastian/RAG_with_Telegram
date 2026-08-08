const path = require('path');

module.exports = {
  apps: [
    {
      name: 'rag-telegram-bot',
      cwd: __dirname,
      script: path.join(__dirname, 'rag_telegram_venv', 'Scripts', 'python.exe'),
      args: '-m src.api.App',
      watch: false,
      autorestart: true,
      min_uptime: '10s',
      max_restarts: 100,
      restart_delay: 5000,
      time: true,
      error_file: './logs/pm2-error.log',
      out_file: './logs/pm2-out.log',
      log_file: './logs/pm2-combined.log',
      env: {
        PYTHONUNBUFFERED: '1',
        NODE_ENV: 'production'
      }
    }
  ]
};
