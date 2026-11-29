from fastapi import APIRouter,UploadFile,File,BackgroundTasks,Form, Depends, HTTPException
from models.dto import ResetPassword, UpdateUser, UserLogin,UserRegister
from services.user_service import UserQueries
from fastapi.security import HTTPBearer
from pydantic import ValidationError
import logging

router = APIRouter() 
userQueries = UserQueries()
security = HTTPBearer()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@router.post("/register")
async def create(data:UserRegister):
    try:
        logger.info(f"Registration attempt with data: {data.dict()}")
        result = await userQueries.register_user(data)
        logger.info("Registration successful")
        return result
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=422, detail=f"Validation error: {e}")
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=400, detail=f"Registration failed: {e}")

@router.post("/login")
async def login(data:UserLogin):
    return await userQueries.login(data)

 
@router.get("", dependencies=[Depends(security)])
async def getAll():
    return await userQueries.get_all_users()

 
@router.get("/{id}", dependencies=[Depends(security)])
async def getById(id:str):
    return await userQueries.get_user_by_id(id)
# router = APIRouter() 

# userQueries = UserQueries()

# @router.post("/register")
# async def create(data:UserRegister):
#     return await userQueries.register_user(data)

# @router.post("/login")
# async def login(data:UserLogin):
#     return await userQueries.login(data)

 
# @router.get("")
# async def getAll():
#     return await userQueries.get_all_users()

 
# @router.get("/:id")
# async def getById(id:str):
#     return await userQueries.get_user_by_id(id)
 


 