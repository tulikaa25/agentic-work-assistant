# Backend documentation (made-up sample)

## Deployment

1. Build the image: `docker build -t assistant-backend .`
2. Run the tests before every deployment.
3. Start the container: `docker run -p 8000:8000 assistant-backend`
4. Check that `/health` returns OK.

## Rollback

If the health check fails, stop the new container and start the previous image tag.

## Database

The backend stores its data in SQLite. Take a backup of the database file before deployment.

## Environment variables

Set `API_KEY` and `MODEL_NAME` in the `.env` file. Never commit this file.
