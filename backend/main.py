import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import libsql_experimental
from services import get_carbon_estimates, get_live_sensors

# Initialize FastAPI app
app = FastAPI(title="Malama Co2.0 API", version="1.0.0")

# CORS middleware - allowing all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
db_conn = None


def get_db_connection():
    """Get or create database connection."""
    global db_conn
    if db_conn is None:
        db_url = os.getenv("DB_URL")
        db_token = os.getenv("DB_TOKEN")
        
        if db_url and db_token:
            # Connect to Turso remote database
            db_conn = libsql_experimental.connect(
                database=db_url,
                auth_token=db_token,
                uri=True
            )
        else:
            # Fallback to local SQLite file
            db_conn = libsql_experimental.connect(database="malama.db")
    
    return db_conn


# Standardized JSON response format
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


# Pydantic models
class ProjectCreate(BaseModel):
    name: str
    location_lat: float
    location_lon: float
    hectares: float
    project_type: str


class Project(BaseModel):
    id: int
    name: str
    location_lat: float
    location_lon: float
    hectares: float
    project_type: str


# Initialize database table on startup
@app.on_event("startup")
async def init_db():
    """Initialize the database table if it doesn't exist."""
    conn = get_db_connection()
    
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location_lat REAL NOT NULL,
        location_lon REAL NOT NULL,
        hectares REAL NOT NULL,
        project_type TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """
    
    cursor = conn.cursor()
    cursor.execute(create_table_sql)
    conn.commit()


@app.get("/")
async def root():
    """Root endpoint."""
    return APIResponse(
        success=True,
        message="Malama Co2.0 API is running",
        data={"version": "1.0.0"}
    )


@app.post("/projects", response_model=APIResponse)
async def create_project(project: ProjectCreate):
    """Create a new project."""
    try:
        conn = get_db_connection()
        
        insert_sql = """
        INSERT INTO projects (name, location_lat, location_lon, hectares, project_type)
        VALUES (?, ?, ?, ?, ?)
        """
        
        cursor = conn.cursor()
        cursor.execute(
            insert_sql,
            (
                project.name,
                project.location_lat,
                project.location_lon,
                project.hectares,
                project.project_type
            )
        )
        conn.commit()
        
        # Get the inserted project ID
        project_id = cursor.lastrowid
        
        return APIResponse(
            success=True,
            message="Project created successfully",
            data={
                "id": project_id,
                "name": project.name,
                "location_lat": project.location_lat,
                "location_lon": project.location_lon,
                "hectares": project.hectares,
                "project_type": project.project_type
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating project: {str(e)}"
        )


@app.get("/projects", response_model=APIResponse)
async def get_projects():
    """Get all projects."""
    try:
        conn = get_db_connection()
        
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, location_lat, location_lon, hectares, project_type FROM projects ORDER BY id DESC")
        rows = cursor.fetchall()
        
        projects = [
            {
                "id": row[0],
                "name": row[1],
                "location_lat": row[2],
                "location_lon": row[3],
                "hectares": row[4],
                "project_type": row[5]
            }
            for row in rows
        ]
        
        return APIResponse(
            success=True,
            message=f"Retrieved {len(projects)} project(s)",
            data={"projects": projects}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving projects: {str(e)}"
        )


@app.get("/analysis/{lat}/{lon}", response_model=APIResponse)
async def get_analysis(lat: float, lon: float):
    """Get carbon estimates for a given location."""
    try:
        # Validate latitude and longitude ranges
        if not (-90 <= lat <= 90):
            raise HTTPException(
                status_code=400,
                detail="Latitude must be between -90 and 90"
            )
        if not (-180 <= lon <= 180):
            raise HTTPException(
                status_code=400,
                detail="Longitude must be between -180 and 180"
            )
        
        # Get carbon estimates from services
        estimates = get_carbon_estimates(lat, lon)
        
        return APIResponse(
            success=True,
            message="Carbon estimates retrieved successfully",
            data={
                "location": {"lat": lat, "lon": lon},
                **estimates
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving carbon estimates: {str(e)}"
        )


@app.get("/sensors/live", response_model=APIResponse)
async def get_sensors_live():
    """Get live sensor data."""
    try:
        sensors = get_live_sensors()
        
        return APIResponse(
            success=True,
            message=f"Retrieved {len(sensors)} sensor(s)",
            data={"sensors": sensors}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving sensor data: {str(e)}"
        )

