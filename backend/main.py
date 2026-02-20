from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from routers import user, auth
from app.routes import address
from app.routes import cart
from app.routes import categories
from app.routes import subcategory
from app.routes import payment
from app.routes import tryon
from app.routes import order,webhook,admin,upload,profile
from app.routes.product import router as product_router
from fastapi.middleware.cors import CORSMiddleware 
from dotenv import load_dotenv
load_dotenv()
from app.routes import faqs
from routers.auth import router as auth_router  # Only import once

from database import engine, Base

app = FastAPI()

# ✅ Swagger UI JWT Support
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="FastAPI E-commerce API",
        version="1.0.0",
        description="E-commerce backend with JWT Auth",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"].values():
        for method in path.values():
            method["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# ✅ CORS for React/Next.js frontend (running on localhost:3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Include routers
app.include_router(profile.router)
app.include_router(tryon.router,tags=["TryOn"])
app.include_router(categories.router, tags=["Categories"])
app.include_router(subcategory.router, tags=["Subcategories"])
app.include_router(order.router, tags=["Orders"])
app.include_router(faqs.router, tags=["Faqs"])
app.include_router(webhook.router)
app.include_router(address.router)
app.include_router(admin.router)
app.include_router(product_router,tags=["Products"])
app.include_router(cart.router)
app.include_router(auth_router, prefix="/auth")        # Auth routes
app.include_router(payment.router)                     # Razorpay or payment logic
# app.include_router(orders.router)                      # Orders
app.include_router(user.router,tags=["Users"])       # User profile/address, etc.
app.include_router(upload.router)

# ✅ Auto create tables from SQLAlchemy models
Base.metadata.create_all(bind=engine)

# ✅ Health check route
@app.get("/")
def home():
    return {"message": "Welcome to FASTAPI E-commerce API"}