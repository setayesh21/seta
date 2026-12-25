# Security deployment notes

## Required environment configuration

The application now reads its Django secret key from the environment. Configure these values in the deployment platform before releasing this branch:

- `SECRET_KEY`: a newly generated, private Django secret key.
- `DEBUG=False`.
- `ALLOWED_HOSTS`: comma-separated production hostnames.
- `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`: current SMTP credentials.
- `SECURE_SSL_REDIRECT=True` when the site is served over HTTPS.

For local development, copy `.env.example` to `.env` and fill in local values. Never commit `.env`.

## Rotate exposed credentials

The previous repository history contained an environment file and a hard-coded Django secret. Removing them from the current branch does not erase earlier Git history. Before deployment, rotate the SMTP app password and replace the old Django secret with a newly generated value. Treat any credential that was ever committed as exposed.

## Apply database and file-storage migration

Back up the database and uploaded files before deployment. Run:

```bash
python manage.py migrate
python manage.py collectstatic
```

Migration `0030_private_expert_documents` moves expert certificates and identity files from public media storage into the private `private_uploads/expert_documents` directory. Ensure the application process can write to that directory and that it is not served by the web server.

## Rate-limit cache

Login and password-reset throttling use Django's configured cache. The default local-memory cache is process-local; multi-worker deployments should configure a shared cache backend so limits are consistent across workers.
