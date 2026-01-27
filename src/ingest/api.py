"""
Data Ingestion API - Product Layer
Clean REST endpoints for brands to upload CRM/social data

ENDPOINTS:
    POST /ingest/crm           - Upload CRM CSV
    POST /ingest/social        - Upload social media export
    GET  /ingest/status/{job}  - Check ingestion status
    GET  /brands/{id}/summary  - Get brand data summary
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
import uuid
from datetime import datetime
from pathlib import Path
import shutil

app = FastAPI(title="AIpersona Data Ingestion API", version="1.0")

# In-memory job tracking (use Redis/PostgreSQL in production)
ingestion_jobs = {}


class IngestionJob(BaseModel):
    job_id: str
    brand_name: str
    data_type: str  # 'crm', 'social', 'api'
    status: str  # 'pending', 'processing', 'completed', 'failed'
    started_at: str
    completed_at: Optional[str] = None
    records_processed: int = 0
    errors: List[str] = []
    result: Optional[Dict[str, Any]] = None


@app.get("/")
def root():
    """API health check"""
    return {
        "service": "AIpersona Data Ingestion API",
        "version": "1.0",
        "status": "healthy",
        "endpoints": {
            "crm_upload": "POST /ingest/crm",
            "social_upload": "POST /ingest/social",
            "job_status": "GET /ingest/status/{job_id}",
            "brand_summary": "GET /brands/{brand_name}/summary"
        }
    }


@app.post("/ingest/crm")
async def ingest_crm_data(
    brand_name: str,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload CRM CSV file for a brand

    Required CSV columns:
    - customer_id
    - total_spent (optional)
    - transaction_count (optional)
    - last_purchase_date (optional)

    Returns:
    - job_id for tracking ingestion progress
    """

    # Validate file type
    if not file.filename.endswith(('.csv', '.xlsx')):
        raise HTTPException(400, "Only CSV or XLSX files supported")

    # Create job
    job_id = str(uuid.uuid4())[:8]
    job = IngestionJob(
        job_id=job_id,
        brand_name=brand_name,
        data_type="crm",
        status="pending",
        started_at=datetime.utcnow().isoformat() + 'Z'
    )
    ingestion_jobs[job_id] = job.dict()

    # Save uploaded file
    upload_dir = Path(f"uploads/crm/{brand_name}")
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{job_id}_{file.filename}"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Process in background (async)
    if background_tasks:
        background_tasks.add_task(process_crm_ingestion, job_id, str(file_path), brand_name)

    return {
        "job_id": job_id,
        "brand_name": brand_name,
        "status": "pending",
        "message": "CRM data uploaded. Processing started.",
        "check_status": f"/ingest/status/{job_id}"
    }


@app.post("/ingest/social")
async def ingest_social_data(
    brand_name: str,
    platform: str,  # 'instagram', 'youtube', 'meta', 'tiktok'
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload social media export (JSON or CSV)

    Platforms supported:
    - instagram: Followers, engagement, interests
    - youtube: Watch time, categories, sentiment
    - meta: Post engagement, ad interactions
    - tiktok: Video performance, audience demographics

    Returns:
    - job_id for tracking
    """

    # Validate platform
    supported_platforms = ['instagram', 'youtube', 'meta', 'tiktok', 'twitter', 'linkedin']
    if platform.lower() not in supported_platforms:
        raise HTTPException(400, f"Platform must be one of: {supported_platforms}")

    # Create job
    job_id = str(uuid.uuid4())[:8]
    job = IngestionJob(
        job_id=job_id,
        brand_name=brand_name,
        data_type=f"social_{platform}",
        status="pending",
        started_at=datetime.utcnow().isoformat() + 'Z'
    )
    ingestion_jobs[job_id] = job.dict()

    # Save file
    upload_dir = Path(f"uploads/social/{brand_name}/{platform}")
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{job_id}_{file.filename}"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    if background_tasks:
        background_tasks.add_task(process_social_ingestion, job_id, str(file_path), brand_name, platform)

    return {
        "job_id": job_id,
        "brand_name": brand_name,
        "platform": platform,
        "status": "pending",
        "message": f"Social media data ({platform}) uploaded. Processing started.",
        "check_status": f"/ingest/status/{job_id}"
    }


@app.get("/ingest/status/{job_id}")
def get_ingestion_status(job_id: str):
    """Check status of ingestion job"""

    if job_id not in ingestion_jobs:
        raise HTTPException(404, f"Job {job_id} not found")

    job = ingestion_jobs[job_id]
    return job


@app.get("/brands/{brand_name}/summary")
def get_brand_summary(brand_name: str):
    """
    Get summary of brand's ingested data and digital twins

    Returns:
    - Total customers ingested
    - Digital twins created
    - Last update timestamp
    - Behavioral insights
    """

    try:
        from src.data_pipeline.brand_pipeline import BrandPipeline
        pipeline = BrandPipeline(brand_name)
        summary = pipeline.get_brand_summary()

        # Add ingestion history
        brand_jobs = [j for j in ingestion_jobs.values() if j['brand_name'] == brand_name]
        summary['ingestion_history'] = {
            'total_jobs': len(brand_jobs),
            'completed': len([j for j in brand_jobs if j['status'] == 'completed']),
            'failed': len([j for j in brand_jobs if j['status'] == 'failed']),
            'recent_jobs': brand_jobs[-5:]  # Last 5 jobs
        }

        return summary

    except Exception as e:
        return {
            "brand_name": brand_name,
            "error": str(e),
            "message": "Brand data not found. Upload CRM data first."
        }


@app.get("/brands/{brand_name}/jobs")
def get_brand_jobs(brand_name: str):
    """Get all ingestion jobs for a brand"""
    brand_jobs = [j for j in ingestion_jobs.values() if j['brand_name'] == brand_name]

    return {
        "brand_name": brand_name,
        "total_jobs": len(brand_jobs),
        "jobs": brand_jobs
    }


# Background processing functions

def process_crm_ingestion(job_id: str, file_path: str, brand_name: str):
    """Process CRM data in background"""
    try:
        ingestion_jobs[job_id]['status'] = 'processing'

        # Import pipeline
        from src.data_pipeline.brand_pipeline import BrandPipeline

        pipeline = BrandPipeline(brand_name)
        result = pipeline.ingest_crm_data(file_path)

        if result.get('success'):
            # Create digital twins
            twins = pipeline.create_digital_twins(blend_ratio=0.7)

            ingestion_jobs[job_id].update({
                'status': 'completed',
                'completed_at': datetime.utcnow().isoformat() + 'Z',
                'records_processed': result['total_customers'],
                'result': {
                    'customers_ingested': result['total_customers'],
                    'digital_twins_created': len(twins),
                    'patterns': result['patterns']
                }
            })
        else:
            raise Exception(result.get('error', 'Unknown error'))

    except Exception as e:
        ingestion_jobs[job_id].update({
            'status': 'failed',
            'completed_at': datetime.utcnow().isoformat() + 'Z',
            'errors': [str(e)]
        })


def process_social_ingestion(job_id: str, file_path: str, brand_name: str, platform: str):
    """Process social media data in background"""
    try:
        ingestion_jobs[job_id]['status'] = 'processing'

        # TODO: Implement social media parsers
        # For now, just mark as completed

        ingestion_jobs[job_id].update({
            'status': 'completed',
            'completed_at': datetime.utcnow().isoformat() + 'Z',
            'records_processed': 0,
            'result': {
                'platform': platform,
                'message': 'Social media ingestion coming soon'
            }
        })

    except Exception as e:
        ingestion_jobs[job_id].update({
            'status': 'failed',
            'completed_at': datetime.utcnow().isoformat() + 'Z',
            'errors': [str(e)]
        })


if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*80)
    print("🚀 AIPERSONA DATA INGESTION API")
    print("="*80)
    print("\nStarting server on http://localhost:8000")
    print("\nEndpoints:")
    print("  📊 Health: GET http://localhost:8000/")
    print("  📤 CRM Upload: POST http://localhost:8000/ingest/crm")
    print("  📱 Social Upload: POST http://localhost:8000/ingest/social")
    print("  ⏱️  Job Status: GET http://localhost:8000/ingest/status/{job_id}")
    print("  📈 Brand Summary: GET http://localhost:8000/brands/{name}/summary")
    print("\nDocs: http://localhost:8000/docs")
    print("="*80 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8000)
