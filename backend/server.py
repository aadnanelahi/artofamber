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
            })\n        \n        await db.users.insert_many(demo_users)\n        \n        project1_id = str(uuid.uuid4())\n        project2_id = str(uuid.uuid4())\n        demo_projects = [\n            {\n                "id": project1_id,\n                "name": "Amber Residencia",\n                "status": "ongoing",\n                "description": "Luxury residential complex",\n                "created_at": datetime.now(timezone.utc).isoformat()\n            },\n            {\n                "id": project2_id,\n                "name": "Amber Heights",\n                "status": "completed",\n                "description": "Premium apartment towers",\n                "created_at": datetime.now(timezone.utc).isoformat()\n            }\n        ]\n        await db.projects.insert_many(demo_projects)\n        \n        property_images = [\n            "https://images.unsplash.com/photo-1746458258536-b9ee5db20a73?w=800&h=600&fit=crop",\n            "https://images.unsplash.com/photo-1766603636562-531bb3e1dda8?w=800&h=600&fit=crop",\n            "https://images.unsplash.com/photo-1758448511320-05d7d28f4298?w=800&h=600&fit=crop",\n            "https://images.unsplash.com/photo-1757439402190-99b73ac8e807?w=800&h=600&fit=crop"\n        ]\n        \n        demo_properties = []\n        for i in range(10):\n            prop_id = str(uuid.uuid4())\n            total_price = [50000, 75000, 60000, 45000, 55000, 80000, 70000, 65000, 90000, 55000][i]\n            paid_amount = [35000, 50000, 40000, 30000, 45000, 60000, 55000, 50000, 70000, 40000][i]\n            demo_properties.append({\n                "id": prop_id,\n                "project_id": project1_id if i < 6 else project2_id,\n                "unit": [\"#A-305\", \"#B-412\", \"#C-201\", \"#D-105\", \"#A-306\", \"#B-413\", \"#C-202\", \"#D-106\", \"#A-307\", \"#B-414\"][i],\n                "price": total_price / 10,\n                "total_price\": total_price,\n                "paid_amount": paid_amount,\n                "balance": total_price - paid_amount,\n                "status": ["sold", "sold\", \"sold\", \"reserved\", \"sold\", \"sold\", \"available\", \"available\", \"sold\", \"reserved\"][i],\n                "images": [property_images[i % 4]],\n                "client_id": client_ids[i % 5] if i < 6 else None,\n                "created_at": datetime.now(timezone.utc).isoformat()\n            })\n        \n        await db.properties.insert_many(demo_properties)\n        \n        demo_payments = []\n        for i, prop in enumerate(demo_properties[:6]):\n            installments_paid = int((prop[\"paid_amount\"] / prop[\"total_price\"]) * 10)\n            for j in range(installments_paid):\n                demo_payments.append({\n                    \"id\": str(uuid.uuid4()),\n                    \"property_id\": prop[\"id\"],\n                    \"amount\": prop[\"price\"],\n                    \"status\": \"paid\",\n                    \"date\": (datetime.now(timezone.utc) - timedelta(days=30*(installments_paid-j))).isoformat(),\n                    \"installment_number\": j + 1,\n                    \"proof_url\": None\n                })\n        \n        if demo_payments:\n            await db.payments.insert_many(demo_payments)\n        \n        demo_installments = []\n        for prop in demo_properties[:6]:\n            installments_paid = int((prop[\"paid_amount\"] / prop[\"total_price\"]) * 10)\n            for j in range(installments_paid, 10):\n                demo_installments.append({\n                    \"id\": str(uuid.uuid4()),\n                    \"property_id\": prop[\"id\"],\n                    \"amount\": prop[\"price\"],\n                    \"due_date\": (datetime.now(timezone.utc) + timedelta(days=30*(j-installments_paid+1))).strftime(\"%Y-%m-%d\"),\n                    \"installment_number\": j + 1,\n                    \"status\": \"pending\"\n                })\n        \n        if demo_installments:\n            await db.installments.insert_many(demo_installments)\n\n# ========== Auth Endpoints ==========\n\n@api_router.post(\"/auth/register\")\nasync def register(user_data: UserCreate):\n    existing = await db.users.find_one({\"email\": user_data.email})\n    if existing:\n        raise HTTPException(status_code=400, detail=\"Email already registered\")\n    \n    user_id = str(uuid.uuid4())\n    user_doc = {\n        \"id\": user_id,\n        \"email\": user_data.email,\n        \"password_hash\": get_password_hash(user_data.password),\n        \"name\": user_data.name,\n        \"role\": user_data.role,\n        \"avatar\": user_data.avatar,\n        \"created_at\": datetime.now(timezone.utc).isoformat()\n    }\n    \n    await db.users.insert_one(user_doc)\n    \n    token = create_access_token({\"sub\": user_id, \"email\": user_data.email, \"role\": user_data.role})\n    return {\"token\": token, \"user\": UserResponse(**{k: v for k, v in user_doc.items() if k != \"password_hash\"})}\n\n@api_router.post(\"/auth/login\")\nasync def login(credentials: UserLogin):\n    user = await db.users.find_one({\"email\": credentials.email})\n    if not user or not verify_password(credentials.password, user[\"password_hash\"]):\n        raise HTTPException(status_code=401, detail=\"Invalid credentials\")\n    \n    token = create_access_token({\"sub\": user[\"id\"], \"email\": user[\"email\"], \"role\": user[\"role\"]})\n    return {\"token\": token, \"user\": UserResponse(**{k: v for k, v in user.items() if k != \"password_hash\" and k != \"_id\"})}\n\n@api_router.post(\"/auth/forgot-password\")\nasync def forgot_password(request: ForgotPasswordRequest):\n    user = await db.users.find_one({\"email\": request.email})\n    if not user:\n        return {\"message\": \"If the email exists, a reset link will be sent\"}\n    \n    reset_token = create_access_token({\"sub\": user[\"id\"], \"type\": \"password_reset\"}, expires_delta=timedelta(hours=1))\n    \n    return {\"message\": \"Password reset token generated\", \"token\": reset_token}\n\n@api_router.post(\"/auth/reset-password\")\nasync def reset_password(request: ResetPasswordRequest):\n    from auth import verify_token\n    payload = verify_token(request.token)\n    if not payload or payload.get(\"type\") != \"password_reset\":\n        raise HTTPException(status_code=400, detail=\"Invalid or expired reset token\")\n    \n    user_id = payload.get(\"sub\")\n    new_hash = get_password_hash(request.new_password)\n    \n    await db.users.update_one({\"id\": user_id}, {\"$set\": {\"password_hash\": new_hash}})\n    return {\"message\": \"Password reset successful\"}\n\n@api_router.get(\"/auth/me\")\nasync def get_me(current_user: dict = Depends(get_current_user)):\n    user = await db.users.find_one({\"id\": current_user[\"sub\"]}, {\"_id\": 0, \"password_hash\": 0})\n    if not user:\n        raise HTTPException(status_code=404, detail=\"User not found\")\n    return user\n\n# ========== Users Endpoints ==========\n\n@api_router.get(\"/users\", response_model=List[UserResponse])\nasync def get_users(current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    users = await db.users.find({}, {\"_id\": 0, \"password_hash\": 0}).to_list(1000)\n    return users\n\n@api_router.post(\"/users\", response_model=UserResponse)\nasync def create_user(user_data: UserCreate, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    existing = await db.users.find_one({\"email\": user_data.email})\n    if existing:\n        raise HTTPException(status_code=400, detail=\"Email already registered\")\n    \n    user_id = str(uuid.uuid4())\n    user_doc = {\n        \"id\": user_id,\n        \"email\": user_data.email,\n        \"password_hash\": get_password_hash(user_data.password),\n        \"name\": user_data.name,\n        \"role\": user_data.role,\n        \"avatar\": user_data.avatar,\n        \"created_at\": datetime.now(timezone.utc).isoformat()\n    }\n    \n    await db.users.insert_one(user_doc)\n    return UserResponse(**{k: v for k, v in user_doc.items() if k != \"password_hash\"})\n\n@api_router.delete(\"/users/{user_id}\")\nasync def delete_user(user_id: str, current_user: dict = Depends(require_role([\"super_admin\"]))):\n    result = await db.users.delete_one({\"id\": user_id})\n    if result.deleted_count == 0:\n        raise HTTPException(status_code=404, detail=\"User not found\")\n    return {\"message\": \"User deleted successfully\"}\n\n# ========== Projects Endpoints ==========\n\n@api_router.get(\"/projects\", response_model=List[ProjectResponse])\nasync def get_projects(current_user: dict = Depends(get_current_user)):\n    projects = await db.projects.find({}, {\"_id\": 0}).to_list(1000)\n    return projects\n\n@api_router.post(\"/projects\", response_model=ProjectResponse)\nasync def create_project(project_data: ProjectCreate, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    project_id = str(uuid.uuid4())\n    project_doc = {\n        \"id\": project_id,\n        **project_data.model_dump(),\n        \"created_at\": datetime.now(timezone.utc).isoformat()\n    }\n    \n    await db.projects.insert_one(project_doc)\n    return ProjectResponse(**project_doc)\n\n@api_router.put(\"/projects/{project_id}\")\nasync def update_project(project_id: str, project_data: ProjectCreate, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    result = await db.projects.update_one({\"id\": project_id}, {\"$set\": project_data.model_dump()})\n    if result.matched_count == 0:\n        raise HTTPException(status_code=404, detail=\"Project not found\")\n    return {\"message\": \"Project updated successfully\"}\n\n@api_router.delete(\"/projects/{project_id}\")\nasync def delete_project(project_id: str, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    result = await db.projects.delete_one({\"id\": project_id})\n    if result.deleted_count == 0:\n        raise HTTPException(status_code=404, detail=\"Project not found\")\n    return {\"message\": \"Project deleted successfully\"}\n\n# ========== Properties Endpoints ==========\n\n@api_router.get(\"/properties\", response_model=List[PropertyResponse])\nasync def get_properties(current_user: dict = Depends(get_current_user)):\n    if current_user[\"role\"] == \"client\":\n        properties = await db.properties.find({\"client_id\": current_user[\"sub\"]}, {\"_id\": 0}).to_list(1000)\n    else:\n        properties = await db.properties.find({}, {\"_id\": 0}).to_list(1000)\n    return properties\n\n@api_router.post(\"/properties\", response_model=PropertyResponse)\nasync def create_property(property_data: PropertyCreate, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    property_id = str(uuid.uuid4())\n    property_doc = {\n        \"id\": property_id,\n        **property_data.model_dump(),\n        \"paid_amount\": 0,\n        \"balance\": property_data.total_price,\n        \"created_at\": datetime.now(timezone.utc).isoformat()\n    }\n    \n    await db.properties.insert_one(property_doc)\n    return PropertyResponse(**property_doc)\n\n@api_router.put(\"/properties/{property_id}\")\nasync def update_property(property_id: str, property_data: PropertyCreate, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    result = await db.properties.update_one({\"id\": property_id}, {\"$set\": property_data.model_dump()})\n    if result.matched_count == 0:\n        raise HTTPException(status_code=404, detail=\"Property not found\")\n    return {\"message\": \"Property updated successfully\"}\n\n@api_router.delete(\"/properties/{property_id}\")\nasync def delete_property(property_id: str, current_user: dict = Depends(require_role([\"super_admin\", \"admin\"]))):\n    result = await db.properties.delete_one({\"id\": property_id})\n    if result.deleted_count == 0:\n        raise HTTPException(status_code=404, detail=\"Property not found\")\n    return {\"message\": \"Property deleted successfully\"}\n\n# ========== Payments Endpoints ==========\n\n@api_router.get(\"/payments\")\nasync def get_payments(current_user: dict = Depends(get_current_user)):\n    if current_user[\"role\"] == \"client\":\n        properties = await db.properties.find({\"client_id\": current_user[\"sub\"]}, {\"_id\": 0}).to_list(1000)\n        property_ids = [p[\"id\"] for p in properties]\n        payments = await db.payments.find({\"property_id\": {\"$in\": property_ids}}, {\"_id\": 0}).to_list(1000)\n    else:\n        payments = await db.payments.find({}, {\"_id\": 0}).to_list(1000)\n    return payments\n\n@api_router.post(\"/payments\")\nasync def create_payment(payment_data: PaymentCreate, current_user: dict = Depends(get_current_user)):\n    payment_id = str(uuid.uuid4())\n    payment_doc = {\n        \"id\": payment_id,\n        **payment_data.model_dump(),\n        \"date\": datetime.now(timezone.utc).isoformat()\n    }\n    \n    await db.payments.insert_one(payment_doc)\n    \n    if payment_data.status == \"paid\":\n        await db.properties.update_one(\n            {\"id\": payment_data.property_id},\n            {\n                \"$inc\": {\"paid_amount\": payment_data.amount},\n                \"$set\": {\"balance\": {\"$subtract\": [\"$balance\", payment_data.amount]}}\n            }\n        )\n    \n    return payment_doc\n\n@api_router.post(\"/payments/{payment_id}/upload-proof\")\nasync def upload_proof(payment_id: str, file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):\n    file_ext = file.filename.split(\".\")[-1]\n    filename = f\"{payment_id}_{uuid.uuid4()}.{file_ext}\"\n    file_path = UPLOAD_DIR / filename\n    \n    with open(file_path, \"wb\") as buffer:\n        shutil.copyfileobj(file.file, buffer)\n    \n    await db.payments.update_one({\"id\": payment_id}, {\"$set\": {\"proof_url\": f\"/uploads/{filename}\"}})\n    return {\"message\": \"Proof uploaded successfully\", \"url\": f\"/uploads/{filename}\"}\n\n@api_router.get(\"/payments/statement/{property_id}\")\nasync def download_statement(property_id: str, current_user: dict = Depends(get_current_user)):\n    property_data = await db.properties.find_one({\"id\": property_id}, {\"_id\": 0})\n    if not property_data:\n        raise HTTPException(status_code=404, detail=\"Property not found\")\n    \n    user = await db.users.find_one({\"id\": current_user[\"sub\"]}, {\"_id\": 0})\n    payments = await db.payments.find({\"property_id\": property_id}, {\"_id\": 0}).to_list(1000)\n    \n    pdf_buffer = pdf_service.generate_payment_statement(\n        client_name=user[\"name\"],\n        property_data=property_data,\n        payments=payments\n    )\n    \n    return StreamingResponse(\n        pdf_buffer,\n        media_type=\"application/pdf\",\n        headers={\"Content-Disposition\": f\"attachment; filename=statement_{property_id}.pdf\"}\n    )\n\n# ========== Installments Endpoints ==========\n\n@api_router.get(\"/installments\")\nasync def get_installments(current_user: dict = Depends(get_current_user)):\n    if current_user[\"role\"] == \"client\":\n        properties = await db.properties.find({\"client_id\": current_user[\"sub\"]}, {\"_id\": 0}).to_list(1000)\n        property_ids = [p[\"id\"] for p in properties]\n        installments = await db.installments.find({\"property_id\": {\"$in\": property_ids}}, {\"_id\": 0}).to_list(1000)\n    else:\n        installments = await db.installments.find({}, {\"_id\": 0}).to_list(1000)\n    return installments\n\n# ========== Dashboard Endpoints ==========\n\n@api_router.get(\"/dashboard/stats\")\nasync def get_dashboard_stats(current_user: dict = Depends(get_current_user)):\n    total_projects = await db.projects.count_documents({})\n    ongoing_projects = await db.projects.count_documents({\"status\": \"ongoing\"})\n    completed_projects = await db.projects.count_documents({\"status\": \"completed\"})\n    \n    total_clients = await db.users.count_documents({\"role\": \"client\"})\n    \n    properties = await db.properties.find({}, {\"_id\": 0}).to_list(10000)\n    total_sales = sum(p[\"paid_amount\"] for p in properties)\n    outstanding_payments = sum(p[\"balance\"] for p in properties if p.get(\"client_id\"))\n    \n    return {\n        \"total_projects\": total_projects,\n        \"total_clients\": total_clients,\n        \"total_sales\": total_sales,\n        \"outstanding_payments\": outstanding_payments,\n        \"ongoing_projects\": ongoing_projects,\n        \"completed_projects\": completed_projects\n    }\n\n@api_router.get(\"/dashboard/recent-activity\")\nasync def get_recent_activity(current_user: dict = Depends(get_current_user)):\n    users = await db.users.find({}, {\"_id\": 0}).sort(\"created_at\", -1).limit(3).to_list(3)\n    payments = await db.payments.find({}, {\"_id\": 0}).sort(\"date\", -1).limit(3).to_list(3)\n    properties = await db.properties.find({}, {\"_id\": 0}).sort(\"created_at\", -1).limit(3).to_list(3)\n    \n    return {\"users\": users, \"payments\": payments, \"properties\": properties}\n\n@api_router.get(\"/dashboard/overdue-payments\")\nasync def get_overdue_payments(current_user: dict = Depends(get_current_user)):\n    today = datetime.now(timezone.utc).strftime(\"%Y-%m-%d\")\n    overdue = await db.installments.find({\"status\": \"pending\", \"due_date\": {\"$lt\": today}}, {\"_id\": 0}).to_list(1000)\n    return overdue\n\n# ========== Initialize ==========\n\n@app.on_event(\"startup\")\nasync def startup_event():\n    await init_demo_data()\n\napp.include_router(api_router)\n\napp.add_middleware(\n    CORSMiddleware,\n    allow_credentials=True,\n    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),\n    allow_methods=[\"*\"],\n    allow_headers=[\"*\"],\n)\n\nlogging.basicConfig(\n    level=logging.INFO,\n    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'\n)\nlogger = logging.getLogger(__name__)\n\n@app.on_event(\"shutdown\")\nasync def shutdown_db_client():\n    client.close()\n