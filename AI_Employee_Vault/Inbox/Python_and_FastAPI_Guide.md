---
created: 2026-03-31
type: reference_guide
tags: [python, fastapi, best-practices, tutorial]
---

# 🐍 Python & FastAPI Best Practices Guide

## Part 1: About Python

### Who Invented Python?

**Guido van Rossum** invented Python in the late 1980s. He started working on it in December 1989 and first released it in **1991** at CWI (Centrum Wiskunde & Informatica) in the Netherlands.

### Key Facts

| Aspect | Details |
|--------|---------|
| **Creator** | Guido van Rossum |
| **First Release** | 1991 |
| **Name Origin** | Monty Python's Flying Circus |
| **Philosophy** | "There should be one-- and preferably only one --obvious way to do it" |
| **Current Version** | Python 3.x (Python 2 deprecated Jan 2020) |

### The Zen of Python

```python
import this
```

```
Beautiful is better than ugly.
Explicit is better than implicit.
Simple is better than complex.
Complex is better than complicated.
Flat is better than nested.
Sparse is better than dense.
Readability counts.
```

---

## Part 2: FastAPI Best Practices with Code Examples

### What is FastAPI?

FastAPI is a modern, fast (high-performance) web framework for building APIs with Python 3.8+ based on standard Python type hints.

### Best Practice #1: Use Pydantic Models for Request/Response

```python
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

app = FastAPI()

# Define clear data models
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: str = Field(..., min_length=1, max_length=100)
    is_active: bool = True

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    message: str
    status: str
```

### Best Practice #2: Use Dependency Injection

```python
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

# Reusable authentication dependency
async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = await verify_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    return user

user_dependency = Annotated[User, Depends(get_current_user)]
```

### Best Practice #3: Proper Error Handling

```python
from fastapi import HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

# Custom exception handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": str(exc.body)
        }
    )

# Use HTTPException with proper status codes
@app.get("/users/{user_id}")
async def get_user(user_id: int, db: db_dependency):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return user
```

### Best Practice #4: Use APIRouter for Organization

```python
from fastapi import APIRouter

# Separate routers for different domains
users_router = APIRouter(prefix="/users", tags=["users"])
posts_router = APIRouter(prefix="/posts", tags=["posts"])
auth_router = APIRouter(prefix="/auth", tags=["authentication"])

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: db_dependency):
    ...

@posts_router.post("/", response_model=PostResponse)
async def create_post(post: PostCreate, user: user_dependency, db: db_dependency):
    ...

# Include in main app
app.include_router(users_router)
app.include_router(posts_router)
app.include_router(auth_router)
```

### Best Practice #5: Async/Await for I/O Operations

```python
import httpx
import asyncio

@app.get("/external-data")
async def fetch_external_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com/data")
        return response.json()

# Parallel execution with asyncio.gather
@app.get("/multiple-sources")
async def fetch_multiple_sources():
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            client.get("https://api1.example.com"),
            client.get("https://api2.example.com"),
            client.get("https://api3.example.com")
        )
    return [r.json() for r in results]
```

### Best Practice #6: Environment Configuration

```python
# config.py
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "My API"
    debug: bool = False
    database_url: str
    secret_key: str
    cors_origins: list = ["*"]
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()

# Usage in main.py
settings = get_settings()
app = FastAPI(title=settings.app_name, debug=settings.debug)
```

### Best Practice #7: Input Validation & Sanitization

```python
from pydantic import validator, field_validator
import re

class ArticleCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=10)
    tags: List[str] = []
    slug: str
    
    @field_validator('slug')
    @classmethod
    def validate_slug(cls, v):
        if not re.match(r'^[a-z0-9]+(?:-[a-z0-9]+)*$', v):
            raise ValueError('Slug must be lowercase alphanumeric with hyphens')
        return v
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v):
        if len(v) > 10:
            raise ValueError('Maximum 10 tags allowed')
        return [tag.lower().strip() for tag in v]
```

### Best Practice #8: Database Session Management

```python
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

# Async database setup
engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

# Dependency
async def get_async_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

### Best Practice #9: Rate Limiting

```python
from slowapi import SlowAPISlow
from slowapi.util import get_remote_address
from fastapi import Request

# Initialize rate limiter
limiter = SlowAPISlow(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/limited-endpoint")
@limiter.limit("5/minute")  # 5 requests per minute
async def rate_limited_endpoint(request: Request):
    return {"message": "This is rate limited"}
```

### Best Practice #10: Logging & Monitoring

```python
import logging
from contextlib import asynccontextmanager
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Middleware for request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Request: {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"Completed in {process_time:.3f}s - Status: {response.status_code}")
    
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

---

## Part 3: Complete Example Project Structure

```
my_fastapi_app/
├── app/
│   ├── __init__.py
│   ├── main.py              # App factory
│   ├── config.py            # Settings
│   ├── database.py          # DB connection
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── post.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── post.py
│   ├── routers/             # API routers
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── posts.py
│   │   └── auth.py
│   ├── dependencies.py      # Shared dependencies
│   └── middleware.py        # Custom middleware
├── tests/
│   ├── __init__.py
│   ├── test_users.py
│   └── test_posts.py
├── .env                     # Environment variables
├── .env.example             # Template for .env
├── requirements.txt
└── README.md
```

---

## Quick Start Template

```python
# main.py - Ready to run!
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

app = FastAPI(
    title="My API",
    description="A FastAPI starter template",
    version="0.1.0"
)

# Models
class Item(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    description: Optional[str] = None
    tags: List[str] = []

class ItemResponse(Item):
    id: int
    created_at: datetime

# In-memory "database"
items_db = {}
item_counter = 0

@app.post("/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(item: Item):
    global item_counter
    item_counter += 1
    item_data = item.model_dump()
    item_data["id"] = item_counter
    item_data["created_at"] = datetime.now()
    items_db[item_counter] = item_data
    return item_data

@app.get("/items", response_model=List[ItemResponse])
async def get_items():
    return list(items_db.values())

@app.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

@app.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item: Item):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db[item_id].update(item.model_dump())
    return items_db[item_id]

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
    return None

# Run with: uvicorn main:app --reload
```

---

## Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Pydantic Docs**: https://docs.pydantic.dev/
- **SQLAlchemy**: https://www.sqlalchemy.org/
- **Python Docs**: https://docs.python.org/3/

---

*Generated by AI Employee (Bronze Tier) | 2026-03-31*
