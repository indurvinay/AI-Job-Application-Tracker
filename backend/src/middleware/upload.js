const multer = require('multer');

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024; // 5 MB max PDF size

// Store uploads in memory so resumes are forwarded to FastAPI without hitting disk
const storage = multer.memoryStorage();

// Only accept PDF files
const fileFilter = (req, file, cb) => {
  if (file.mimetype === 'application/pdf') {
    cb(null, true);
  } else {
    const err = new Error('Only PDF files are allowed!');
    err.code = 'INVALID_FILE_TYPE';
    err.statusCode = 400;
    cb(err, false);
  }
};

const upload = multer({
  storage,
  fileFilter,
  limits: {
    fileSize: MAX_UPLOAD_BYTES,
    files: 1,
  },
});

const uploadErrorHandler = (err, req, res, next) => {
  if (!err) return next();
  if (err instanceof multer.MulterError) {
    if (err.code === 'LIMIT_FILE_SIZE') {
      return res.status(413).json({ error: 'PDF file exceeds 5 MB limit.' });
    }
    return res.status(400).json({ error: err.message });
  }
  if (err.code === 'INVALID_FILE_TYPE') {
    return res.status(400).json({ error: err.message || 'Only PDF files are allowed!' });
  }
  if (err.message === 'Origin not allowed by CORS policy') {
    return res.status(403).json({ error: err.message });
  }
  return next(err);
};

module.exports = upload;
module.exports.MAX_UPLOAD_BYTES = MAX_UPLOAD_BYTES;
module.exports.uploadErrorHandler = uploadErrorHandler;
