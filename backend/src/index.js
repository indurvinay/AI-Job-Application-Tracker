const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const authRoutes = require('./routes/authRoutes');
const applicationRoutes = require('./routes/applicationRoutes');
const dashboardRoutes = require('./routes/dashboardRoutes');
const aiRoutes = require('./routes/aiRoutes');
const notificationRoutes = require('./routes/notificationRoutes');
const { startCronJobs } = require('./jobs/reminderCron');
const { createRateLimiter } = require('./middleware/rateLimit');

dotenv.config();

const app = express();
app.set('trust proxy', 1);

// Allowed CORS origins (configure ALLOWED_ORIGINS comma-separated in production)
const defaultOrigins = [
  'http://localhost:5173',
  'http://127.0.0.1:5173',
  'https://ai-job-application-tracker-eosin.vercel.app',
];
const envOrigins = (process.env.ALLOWED_ORIGINS || '')
  .split(',')
  .map((o) => o.trim())
  .filter(Boolean);
const allowedOrigins = new Set([...defaultOrigins, ...envOrigins]);

app.use(
  cors({
    origin: (origin, callback) => {
      // Allow server-to-server / healthchecks (no Origin) and Chrome extension requests
      if (!origin || allowedOrigins.has(origin) || origin.startsWith('chrome-extension://')) {
        return callback(null, true);
      }
      return callback(new Error('Origin not allowed by CORS policy'));
    },
    credentials: true,
  })
);
app.use(express.json({ limit: '1mb' }));

// Rate limiters
const authLimiter = createRateLimiter({
  windowMs: 15 * 60 * 1000,
  max: 30,
  message: 'Too many authentication attempts. Please try again in 15 minutes.',
});
const aiLimiter = createRateLimiter({
  windowMs: 15 * 60 * 1000,
  max: 60,
  message: 'Too many AI requests. Please wait a few minutes before retrying.',
});

// Routes
app.use('/api/auth', authLimiter, authRoutes);
app.use('/api/applications', applicationRoutes);
app.use('/api/dashboard', dashboardRoutes);
app.use('/api/ai', aiLimiter, aiRoutes);
app.use('/api/notifications', notificationRoutes);

app.get('/api/health', (_req, res) => {
  res.json({ status: 'online', message: 'NexusJob AI Career Suite API running' });
});

app.get('/', (_req, res) => {
  res.send('NexusJob AI Career Suite API is running!');
});

// Start server on Render, GAE, Docker, or local (except Vercel serverless functions)
const PORT = process.env.PORT || 5000;
if (!process.env.VERCEL) {
  startCronJobs();
  app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
  });
}

module.exports = app;
