const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { PrismaClient } = require('@prisma/client');

const prisma = new PrismaClient();
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const getJwtSecret = () => {
  const secret = process.env.JWT_SECRET;
  if (!secret) {
    throw new Error('JWT_SECRET environment variable is not configured.');
  }
  return secret;
};

// ------------------------------------
// 1. USER REGISTRATION
// ------------------------------------
const register = async (req, res) => {
  try {
    const { name, email, password } = req.body || {};
    const userEmail = typeof email === 'string' ? email.trim().toLowerCase() : '';
    const userName = typeof name === 'string' && name.trim() ? name.trim() : userEmail.split('@')[0];

    if (!userEmail || !EMAIL_REGEX.test(userEmail)) {
      return res.status(400).json({ error: 'A valid email address is required.' });
    }
    if (typeof password !== 'string' || password.length < 8) {
      return res.status(400).json({ error: 'Password must be at least 8 characters long.' });
    }

    const jwtSecret = getJwtSecret();

    const existing = await prisma.user.findUnique({ where: { email: userEmail } });
    if (existing) {
      return res.status(409).json({ error: 'An account with this email already exists.' });
    }

    const hashedPassword = await bcrypt.hash(password, 10);
    const user = await prisma.user.create({
      data: {
        name: userName,
        email: userEmail,
        password: hashedPassword,
      },
    });

    const token = jwt.sign({ userId: user.id }, jwtSecret, { expiresIn: '7d' });

    return res.status(201).json({
      token,
      user: { id: user.id, name: user.name, email: user.email },
      message: 'Registration successful!',
    });
  } catch (error) {
    console.error('Register Error:', error.message);
    return res.status(500).json({ error: 'Server error during registration.' });
  }
};

// ------------------------------------
// 2. USER LOGIN
// ------------------------------------
const login = async (req, res) => {
  try {
    const { email, password } = req.body || {};
    const userEmail = typeof email === 'string' ? email.trim().toLowerCase() : '';

    if (!userEmail || !EMAIL_REGEX.test(userEmail) || typeof password !== 'string' || !password) {
      return res.status(400).json({ error: 'Email and password are required.' });
    }

    const jwtSecret = getJwtSecret();

    const user = await prisma.user.findUnique({ where: { email: userEmail } });
    if (!user) {
      return res.status(401).json({ error: 'Invalid email or password.' });
    }

    const passwordMatches = await bcrypt.compare(password, user.password);
    if (!passwordMatches) {
      return res.status(401).json({ error: 'Invalid email or password.' });
    }

    const token = jwt.sign({ userId: user.id }, jwtSecret, { expiresIn: '7d' });

    return res.json({
      token,
      user: { id: user.id, name: user.name, email: user.email },
      message: 'Login successful!',
    });
  } catch (error) {
    console.error('Login Error:', error.message);
    return res.status(500).json({ error: 'Server error during login.' });
  }
};

// ------------------------------------
// 3. GET USER PROFILE
// ------------------------------------
const getProfile = async (req, res) => {
  try {
    const user = await prisma.user.findUnique({
      where: { id: req.userId },
      select: {
        id: true,
        name: true,
        email: true,
        createdAt: true,
        _count: {
          select: { applications: true },
        },
      },
    });

    if (!user) return res.status(404).json({ error: 'User not found' });

    const latestApp = await prisma.application.findFirst({
      where: { userId: req.userId },
      orderBy: { createdAt: 'desc' },
    });

    return res.json({
      ...user,
      lastActivity: latestApp ? latestApp.createdAt : null,
    });
  } catch (error) {
    console.error('Get Profile Error:', error.message);
    return res.status(500).json({ error: 'Server error fetching profile' });
  }
};

module.exports = { register, login, getProfile };
