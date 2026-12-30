const cloudinary = require('cloudinary').v2;
const streamifier = require('streamifier');
const dotenv = require('dotenv');

dotenv.config();

const isConfigured = () =>
  Boolean(
    process.env.CLOUDINARY_CLOUD_NAME &&
      process.env.CLOUDINARY_API_KEY &&
      process.env.CLOUDINARY_API_SECRET
  );

if (isConfigured()) {
  cloudinary.config({
    cloud_name: process.env.CLOUDINARY_CLOUD_NAME,
    api_key: process.env.CLOUDINARY_API_KEY,
    api_secret: process.env.CLOUDINARY_API_SECRET,
  });
}

// Upload PDF buffer using authenticated delivery so resumes are not publicly reachable
const uploadToCloudinary = (fileBuffer) => {
  if (!isConfigured()) {
    return Promise.reject(new Error('Cloudinary credentials are not configured.'));
  }

  return new Promise((resolve, reject) => {
    const uploadStream = cloudinary.uploader.upload_stream(
      {
        folder: 'job_tracker_resumes',
        resource_type: 'raw',
        type: 'authenticated',
      },
      (error, result) => {
        if (error) return reject(error);
        resolve(result);
      }
    );
    streamifier.createReadStream(fileBuffer).pipe(uploadStream);
  });
};

// Generate a short-lived signed URL for authenticated raw resume access
const getSignedResumeUrl = (publicId, expiresInSeconds = 300) => {
  if (!isConfigured()) {
    throw new Error('Cloudinary credentials are not configured.');
  }
  const expiresAt = Math.floor(Date.now() / 1000) + expiresInSeconds;
  return cloudinary.url(publicId, {
    resource_type: 'raw',
    type: 'authenticated',
    sign_url: true,
    expires_at: expiresAt,
    secure: true,
  });
};

module.exports = { uploadToCloudinary, getSignedResumeUrl, isConfigured };
