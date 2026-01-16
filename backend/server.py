from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, BackgroundTasks
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timezone, timedelta
import os
import logging
from pathlib import Path
import uuid
import shutil

from auth import get_current_user, require_role, get_password_hash, verify_password, create_access_token
from email_service import email_service
from pdf_service import pdf_service

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

UPLOAD_DIR = ROOT_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# ========== Models ==========

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "client"
    avatar: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    avatar: Optional[str] = None
    created_at: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

class ProjectCreate(BaseModel):
    name: str
    status: str = "ongoing"
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    status: str
    description: Optional[str] = None
    created_at: str

class PropertyCreate(BaseModel):
    project_id: str
    unit: str
    price: float
    total_price: float
    status: str = "available"
    images: List[str] = []
    client_id: Optional[str] = None

class PropertyResponse(BaseModel):
    id: str
    project_id: str
    unit: str
    price: float
    total_price: float
    paid_amount: float = 0
    balance: float = 0
    status: str
    images: List[str]
    client_id: Optional[str] = None
    created_at: str

class ClientCreate(BaseModel):
    user_id: str
    properties: List[str] = []

class PaymentCreate(BaseModel):
    property_id: str
    amount: float
    status: str = "pending"
    installment_number: int
    proof_url: Optional[str] = None

class PaymentResponse(BaseModel):
    id: str
    property_id: str
    amount: float
    status: str
    date: str
    installment_number: int
    proof_url: Optional[str] = None

class InstallmentCreate(BaseModel):
    property_id: str
    amount: float
    due_date: str
    installment_number: int

class DashboardStats(BaseModel):
    total_projects: int = 0
    total_clients: int = 0
    total_sales: float = 0
    outstanding_payments: float = 0
    ongoing_projects: int = 0
    completed_projects: int = 0

# ========== Helper Functions ==========

async def init_demo_data():
    users_count = await db.users.count_documents({})
    if users_count == 0:
        demo_users = [
            {
                "id": str(uuid.uuid4()),
                "email": "superadmin@amber.com",
                "password_hash": get_password_hash("admin123"),
                "name": "Sarah Wilson",
                "role": "super_admin",
                "avatar": "https://images.unsplash.com/photo-1765005204058-10418f5123c5?w=400&h=400&fit=crop",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "email": "admin@amber.com",
                "password_hash": get_password_hash("admin123"),
                "name": "John Anderson",
                "role": "admin",
                "avatar": "https://images.unsplash.com/photo-1762522927402-f390672558d8?w=400&h=400&fit=crop",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        
        client_ids = []
        for i in range(5):
            client_id = str(uuid.uuid4())
            client_ids.append(client_id)
            demo_users.append({
                "id": client_id,
                "email": f"client{i+1}@example.com",
                "password_hash": get_password_hash("client123"),
                "name": ["Sarah Ali", "Ali Khan", "Fatima Hassan", "Qasim Ahmad", "Nadia Rizwan"][i],
                "role": "client",
                "avatar": f"https://i.pravatar.cc/400?img={i+10}",
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        
        await db.users.insert_many(demo_users)
        
        project1_id = str(uuid.uuid4())
        project2_id = str(uuid.uuid4())
        demo_projects = [
            {
                "id": project1_id,
                "name": "Amber Residencia",
                "status": "ongoing",
                "description": "Luxury residential complex",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": project2_id,
                "name": "Amber Heights",
                "status": "completed",
                "description": "Premium apartment towers",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        await db.projects.insert_many(demo_projects)
        
        property_images = [
            "https://images.unsplash.com/photo-1746458258536-b9ee5db20a73?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1766603636562-531bb3e1dda8?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1758448511320-05d7d28f4298?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1757439402190-99b73ac8e807?w=800&h=600&fit=crop"
        ]
        
        demo_properties = []
        for i in range(10):
            prop_id = str(uuid.uuid4())
            total_price = [50000, 75000, 60000, 45000, 55000, 80000, 70000, 65000, 90000, 55000][i]
            paid_amount = [35000, 50000, 40000, 30000, 45000, 60000, 55000, 50000, 70000, 40000][i]
            demo_properties.append({
                "id": prop_id,
                "project_id": project1_id if i < 6 else project2_id,
                "unit": ["#A-305", "#B-412", "#C-201", "#D-105", "#A-306", "#B-413", "#C-202", "#D-106", "#A-307", "#B-414"][i],
                "price": total_price / 10,
                "total_price": total_price,
                "paid_amount": paid_amount,
                "balance": total_price - paid_amount,
                "status": ["sold", "sold", "sold", "reserved", "sold", "sold", "available", "available", "sold", "reserved"][i],
                "images": [property_images[i % 4]],
                "client_id": client_ids[i % 5] if i < 6 else None,
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        
        await db.properties.insert_many(demo_properties)
        
        demo_payments = []
        for i, prop in enumerate(demo_properties[:6]):
            installments_paid = int((prop["paid_amount"] / prop["total_price"]) * 10)
            for j in range(installments_paid):
                demo_payments.append({
                    "id": str(uuid.uuid4()),
                    "property_id": prop["id"],
                    "amount": prop["price"],
                    "status": "paid",
                    "date": (datetime.now(timezone.utc) - timedelta(days=30*(installments_paid-j))).isoformat(),
                    "installment_number": j + 1,
                    "proof_url": None
                })
        
        if demo_payments:
            await db.payments.insert_many(demo_payments)
        
        demo_installments = []
        for prop in demo_properties[:6]:
            installments_paid = int((prop["paid_amount"] / prop["total_price"]) * 10)
            for j in range(installments_paid, 10):
                demo_installments.append({
                    "id": str(uuid.uuid4()),
                    "property_id": prop["id"],
                    "amount": prop["price"],
                    "due_date": (datetime.now(timezone.utc) + timedelta(days=30*(j-installments_paid+1))).strftime("%Y-%m-%d"),
                    "installment_number": j + 1,
                    "status": "pending"
                })
        
        if demo_installments:
            await db.installments.insert_many(demo_installments)

# ========== Auth Endpoints ==========

@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "name": user_data.name,
        "role": user_data.role,
        "avatar": user_data.avatar,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.users.insert_one(user_doc)
    
    token = create_access_token({"sub": user_id, "email": user_data.email, "role": user_data.role})
    return {"token": token, "user": UserResponse(**{k: v for k, v in user_doc.items() if k != "password_hash"})}

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user["id"], "email": user["email"], "role": user["role"]})
    return {"token": token, "user": UserResponse(**{k: v for k, v in user.items() if k != "password_hash" and k != "_id"})}

@api_router.post("/auth/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    user = await db.users.find_one({"email": request.email})
    if not user:
        return {"message": "If the email exists, a reset link will be sent"}
    
    reset_token = create_access_token({"sub": user["id"], "type": "password_reset"}, expires_delta=timedelta(hours=1))
    
    return {"message": "Password reset token generated", "token": reset_token}

@api_router.post("/auth/reset-password")
async def reset_password(request: ResetPasswordRequest):
    from auth import verify_token
    payload = verify_token(request.token)
    if not payload or payload.get("type") != "password_reset":
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    
    user_id = payload.get("sub")
    new_hash = get_password_hash(request.new_password)
    
    await db.users.update_one({"id": user_id}, {"$set": {"password_hash": new_hash}})
    return {"message": "Password reset successful"}

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    user = await db.users.find_one({"id": current_user["sub"]}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# ========== Users Endpoints ==========

@api_router.get("/users", response_model=List[UserResponse])
async def get_users(current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).to_list(1000)
    return users

@api_router.post("/users", response_model=UserResponse)
async def create_user(user_data: UserCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "name": user_data.name,
        "role": user_data.role,
        "avatar": user_data.avatar,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.users.insert_one(user_doc)
    return UserResponse(**{k: v for k, v in user_doc.items() if k != "password_hash"})

@api_router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, user_data: UserCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    existing = await db.users.find_one({"id": user_id})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = {
        "name": user_data.name,
        "role": user_data.role,
        "avatar": user_data.avatar
    }
    
    # Only update password if provided
    if user_data.password:
        update_data["password_hash"] = get_password_hash(user_data.password)
    
    await db.users.update_one({"id": user_id}, {"$set": update_data})
    
    updated_user = await db.users.find_one({"id": user_id}, {"_id": 0, "password_hash": 0})
    return UserResponse(**updated_user)

@api_router.delete("/users/{user_id}")
async def delete_user(user_id: str, current_user: dict = Depends(require_role(["super_admin"]))):
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}

# ========== Projects Endpoints ==========

@api_router.get("/projects", response_model=List[ProjectResponse])
async def get_projects(current_user: dict = Depends(get_current_user)):
    projects = await db.projects.find({}, {"_id": 0}).to_list(1000)
    return projects

@api_router.post("/projects", response_model=ProjectResponse)
async def create_project(project_data: ProjectCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    project_id = str(uuid.uuid4())
    project_doc = {
        "id": project_id,
        **project_data.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.projects.insert_one(project_doc)
    return ProjectResponse(**project_doc)

@api_router.put("/projects/{project_id}")
async def update_project(project_id: str, project_data: ProjectCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    result = await db.projects.update_one({"id": project_id}, {"$set": project_data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"message": "Project updated successfully"}

@api_router.delete("/projects/{project_id}")
async def delete_project(project_id: str, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    result = await db.projects.delete_one({"id": project_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"message": "Project deleted successfully"}

# ========== Properties Endpoints ==========

@api_router.get("/properties", response_model=List[PropertyResponse])
async def get_properties(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "client":
        properties = await db.properties.find({"client_id": current_user["sub"]}, {"_id": 0}).to_list(1000)
    else:
        properties = await db.properties.find({}, {"_id": 0}).to_list(1000)
    return properties

@api_router.post("/properties", response_model=PropertyResponse)
async def create_property(property_data: PropertyCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    property_id = str(uuid.uuid4())
    property_doc = {
        "id": property_id,
        **property_data.model_dump(),
        "paid_amount": 0,
        "balance": property_data.total_price,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.properties.insert_one(property_doc)
    return PropertyResponse(**property_doc)

@api_router.put("/properties/{property_id}")
async def update_property(property_id: str, property_data: PropertyCreate, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    result = await db.properties.update_one({"id": property_id}, {"$set": property_data.model_dump()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"message": "Property updated successfully"}

@api_router.delete("/properties/{property_id}")
async def delete_property(property_id: str, current_user: dict = Depends(require_role(["super_admin", "admin"]))):
    result = await db.properties.delete_one({"id": property_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"message": "Property deleted successfully"}

# ========== Payments Endpoints ==========

@api_router.get("/payments")
async def get_payments(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "client":
        properties = await db.properties.find({"client_id": current_user["sub"]}, {"_id": 0}).to_list(1000)
        property_ids = [p["id"] for p in properties]
        payments = await db.payments.find({"property_id": {"$in": property_ids}}, {"_id": 0}).to_list(1000)
    else:
        payments = await db.payments.find({}, {"_id": 0}).to_list(1000)
    return payments

@api_router.post("/payments")
async def create_payment(payment_data: PaymentCreate, current_user: dict = Depends(get_current_user)):
    payment_id = str(uuid.uuid4())
    payment_doc = {
        "id": payment_id,
        **payment_data.model_dump(),
        "date": datetime.now(timezone.utc).isoformat()
    }
    
    await db.payments.insert_one(payment_doc)
    
    if payment_data.status == "paid":
        await db.properties.update_one(
            {"id": payment_data.property_id},
            {
                "$inc": {"paid_amount": payment_data.amount},
                "$set": {"balance": {"$subtract": ["$balance", payment_data.amount]}}
            }
        )
    
    return payment_doc

@api_router.post("/payments/{payment_id}/upload-proof")
async def upload_proof(payment_id: str, file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    file_ext = file.filename.split(".")[-1]
    filename = f"{payment_id}_{uuid.uuid4()}.{file_ext}"
    file_path = UPLOAD_DIR / filename
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    await db.payments.update_one({"id": payment_id}, {"$set": {"proof_url": f"/uploads/{filename}"}})
    return {"message": "Proof uploaded successfully", "url": f"/uploads/{filename}"}

@api_router.get("/payments/statement/{property_id}")
async def download_statement(property_id: str, current_user: dict = Depends(get_current_user)):
    property_data = await db.properties.find_one({"id": property_id}, {"_id": 0})
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    user = await db.users.find_one({"id": current_user["sub"]}, {"_id": 0})
    payments = await db.payments.find({"property_id": property_id}, {"_id": 0}).to_list(1000)
    
    pdf_buffer = pdf_service.generate_payment_statement(
        client_name=user["name"],
        property_data=property_data,
        payments=payments
    )
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=statement_{property_id}.pdf"}
    )

# ========== Installments Endpoints ==========

@api_router.get("/installments")
async def get_installments(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "client":
        properties = await db.properties.find({"client_id": current_user["sub"]}, {"_id": 0}).to_list(1000)
        property_ids = [p["id"] for p in properties]
        installments = await db.installments.find({"property_id": {"$in": property_ids}}, {"_id": 0}).to_list(1000)
    else:
        installments = await db.installments.find({}, {"_id": 0}).to_list(1000)
    return installments

# ========== Dashboard Endpoints ==========

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    total_projects = await db.projects.count_documents({})
    ongoing_projects = await db.projects.count_documents({"status": "ongoing"})
    completed_projects = await db.projects.count_documents({"status": "completed"})
    
    total_clients = await db.users.count_documents({"role": "client"})
    
    properties = await db.properties.find({}, {"_id": 0}).to_list(10000)
    total_sales = sum(p["paid_amount"] for p in properties)
    outstanding_payments = sum(p["balance"] for p in properties if p.get("client_id"))
    
    return {
        "total_projects": total_projects,
        "total_clients": total_clients,
        "total_sales": total_sales,
        "outstanding_payments": outstanding_payments,
        "ongoing_projects": ongoing_projects,
        "completed_projects": completed_projects
    }

@api_router.get("/dashboard/recent-activity")
async def get_recent_activity(current_user: dict = Depends(get_current_user)):
    users = await db.users.find({}, {"_id": 0}).sort("created_at", -1).limit(3).to_list(3)
    payments = await db.payments.find({}, {"_id": 0}).sort("date", -1).limit(3).to_list(3)
    properties = await db.properties.find({}, {"_id": 0}).sort("created_at", -1).limit(3).to_list(3)
    
    return {"users": users, "payments": payments, "properties": properties}

@api_router.get("/dashboard/overdue-payments")
async def get_overdue_payments(current_user: dict = Depends(get_current_user)):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    overdue = await db.installments.find({"status": "pending", "due_date": {"$lt": today}}, {"_id": 0}).to_list(1000)
    return overdue

# ========== Initialize ==========

@app.on_event("startup")
async def startup_event():
    await init_demo_data()

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
