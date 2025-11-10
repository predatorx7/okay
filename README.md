# Image Tracker API

A FastAPI application that serves images while tracking client information (IP address, browser, device, timestamp) in Firebase Firestore. Ready for deployment on Render, Railway, or other cloud platforms.

## Features

- **Image Serving**: Returns images via REST API
- **Client Tracking**: Automatically logs IP, browser, OS, device type, and timestamp
- **Firebase Integration**: Stores all tracking data in Firestore
- **Statistics Endpoint**: View tracking analytics
- **Cloud-Ready**: Configured for Render and Railway deployment
- **Poetry Management**: Uses Poetry for dependency management

## Project Structure

```
okay/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── services/
│   │   ├── __init__.py
│   │   └── firebase_service.py    # Firebase integration
│   └── config/
│       └── __init__.py
├── static/
│   └── images/
│       └── .gitkeep               # Add your images here
├── pyproject.toml                  # Poetry dependencies
├── .env.example                    # Environment variables template
├── .gitignore
├── render.yaml                     # Render deployment config
├── railway.toml                    # Railway deployment config
├── Procfile                        # Process file for deployment
└── README.md
```

## Setup

### Prerequisites

- Python 3.10 or higher
- Poetry ([installation guide](https://python-poetry.org/docs/#installation))
- Firebase project with Firestore enabled

### Local Development

1. **Clone the repository**
   ```bash
   cd okay
   ```

2. **Install Poetry** (if not already installed)
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

3. **Install dependencies**
   ```bash
   poetry install
   ```

4. **Set up Firebase**
   - Go to [Firebase Console](https://console.firebase.google.com/)
   - Create a new project or use an existing one
   - Enable Firestore Database
   - Go to Project Settings > Service Accounts
   - Click "Generate new private key"
   - Save the JSON file as `firebase-service-account.json` in the project root

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   ```
   FIREBASE_CREDENTIALS_PATH=firebase-service-account.json
   ```

6. **Add a sample image**
   ```bash
   cp /path/to/your/image.jpg static/images/sample.jpg
   ```

7. **Run the application**
   ```bash
   poetry run uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`

## API Endpoints

### `GET /`
Returns API information and available endpoints.

**Response:**
```json
{
  "message": "Image Tracker API",
  "endpoints": {
    "/image": "GET - Returns an image and logs client information",
    "/stats": "GET - Returns tracking statistics",
    "/health": "GET - Health check endpoint"
  }
}
```

### `GET /health`
Health check endpoint for deployment platforms.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-10T12:00:00.000000"
}
```

### `GET /image`
Serves an image and logs client information to Firebase.

**Tracked Information:**
- IP address
- Browser (name and version)
- Operating system (name and version)
- Device type (mobile, tablet, PC)
- User agent string
- Timestamp
- Request path

**Response:** Returns the image file (JPEG)

### `GET /stats`
Returns tracking statistics from Firebase.

**Response:**
```json
{
  "total_requests": 42,
  "unique_ips": 15,
  "recent_requests": [
    {
      "id": "abc123",
      "ip": "192.168.1.1",
      "browser": "Chrome",
      "os": "Windows",
      "device": "PC",
      "timestamp": "2024-01-10T12:00:00.000000",
      "is_mobile": false,
      "is_bot": false
    }
  ]
}
```

## Deployment

### Deploy to Render

1. **Push your code to GitHub**

2. **Go to [Render Dashboard](https://dashboard.render.com/)**

3. **Create a new Web Service**
   - Connect your GitHub repository
   - Render will automatically detect the `render.yaml` file

4. **Set environment variables**
   - Go to Environment section
   - Add `FIREBASE_CREDENTIALS_JSON` with your Firebase service account JSON as a single-line string:
     ```
     {"type":"service_account","project_id":"your-project",...}
     ```

5. **Deploy**
   - Click "Create Web Service"
   - Render will build and deploy your application

### Deploy to Railway

1. **Push your code to GitHub**

2. **Go to [Railway](https://railway.app/)**

3. **Create a new project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

4. **Set environment variables**
   - Go to Variables tab
   - Add `FIREBASE_CREDENTIALS_JSON` with your Firebase service account JSON:
     ```
     {"type":"service_account","project_id":"your-project",...}
     ```

5. **Deploy**
   - Railway will automatically detect and use `railway.toml`
   - Your app will be deployed with a public URL

### Environment Variables for Production

For both Render and Railway, you need to set:

```
FIREBASE_CREDENTIALS_JSON={"type":"service_account","project_id":"your-project-id",...}
```

**To convert your Firebase JSON file to a single line:**
```bash
cat firebase-service-account.json | jq -c
```

## Firebase Firestore Structure

Data is stored in the `image_requests` collection with the following structure:

```
image_requests/
  └── {document_id}
      ├── ip_address: string
      ├── browser: string
      ├── browser_version: string
      ├── os: string
      ├── os_version: string
      ├── device: string
      ├── is_mobile: boolean
      ├── is_tablet: boolean
      ├── is_pc: boolean
      ├── is_bot: boolean
      ├── user_agent: string
      ├── timestamp: string (ISO 8601)
      └── request_path: string
```

## Testing

Test the API locally:

```bash
# Get the image
curl http://localhost:8000/image --output test.jpg

# Check stats
curl http://localhost:8000/stats

# Health check
curl http://localhost:8000/health
```

## Development

### Install development dependencies
```bash
poetry install --with dev
```

### Format code with Black
```bash
poetry run black app/
```

### Run tests
```bash
poetry run pytest
```

## Troubleshooting

### Firebase not initialized
- Make sure your Firebase credentials are correctly set in `.env` or environment variables
- Verify your service account JSON is valid
- Check that Firestore is enabled in your Firebase project

### Image not found
- Add an image file at `static/images/sample.jpg`
- Supported formats: JPG, JPEG, PNG

### Port already in use
```bash
# Change the port in the command
poetry run uvicorn app.main:app --port 8001
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
# okay
