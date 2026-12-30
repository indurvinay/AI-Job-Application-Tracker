const multer = require('multer');

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024; // 5 MB max PDF size

// Store uploads in memory so resumes are forwarded to FastAPI without hitting disk
const storage = multer.memoryStorage();

// Only accept PDF files
const fileFilter = (req, file, cb) => {
  if (file.mimetype === 'application/pdf') {
    cb(null, true);
  } else {
    cb(new Error('Only PDF files are allowed!'), false);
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

module.exports = upload;
module.exports.MAX_UPLOAD_BYTES = MAX_UPLOAD_BYTES;
