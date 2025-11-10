from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from pathlib import Path
import user_agents

from app.services.firebase_service import FirebaseService

app = FastAPI(
    title="Image Tracker API",
    description="API that serves images and tracks client information",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Firebase service
firebase_service = FirebaseService()


def get_client_info(request: Request) -> dict:
    """Extract client information from request"""
    user_agent_string = request.headers.get("user-agent", "")
    user_agent = user_agents.parse(user_agent_string)

    # Get client IP (handle proxy headers)
    client_ip = request.client.host
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()

    return {
        "ip_address": client_ip,
        "browser": user_agent.browser.family,
        "browser_version": user_agent.browser.version_string,
        "os": user_agent.os.family,
        "os_version": user_agent.os.version_string,
        "device": user_agent.device.family,
        "is_mobile": user_agent.is_mobile,
        "is_tablet": user_agent.is_tablet,
        "is_pc": user_agent.is_pc,
        "is_bot": user_agent.is_bot,
        "user_agent": user_agent_string,
        "timestamp": datetime.utcnow().isoformat(),
        "request_path": str(request.url.path),
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Image Tracker API",
        "endpoints": {
            "/image": "GET - Returns an image and logs client information",
            "/stats": "GET - Returns tracking statistics",
            "/health": "GET - Health check endpoint"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for deployment platforms"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/image")
async def serve_image(request: Request):
    """
    Serves an image and logs client information to Firebase
    """
    # Get client information
    client_info = get_client_info(request)

    # Log to Firebase
    try:
        firebase_service.log_request(client_info)
    except Exception as e:
        print(f"Error logging to Firebase: {e}")
        # Continue serving image even if logging fails

    # Serve the image
    image_path = Path("static/images/sample.jpg")

    if not image_path.exists():
        return {
            "error": "Image not found",
            "message": "Please add an image at static/images/sample.jpg"
        }

    return FileResponse(
        image_path,
        media_type="image/jpeg",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


@app.get("/stats")
async def get_stats():
    """
    Get tracking statistics from Firebase
    """
    try:
        stats = firebase_service.get_stats()
        return {
            "total_requests": stats.get("total_requests", 0),
            "recent_requests": stats.get("recent_requests", []),
            "unique_ips": stats.get("unique_ips", 0)
        }
    except Exception as e:
        return {
            "error": "Failed to fetch stats",
            "message": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
