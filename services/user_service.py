from datetime import timedelta
import os
from models.dto import UpdateUser
from models.schemas import User  
from utils.success import result,success,error
from bson import ObjectId
import bcrypt
import logging

logger = logging.getLogger(__name__)

class UserQueries:

    def __init__(self):
         pass

    async def register_user(self,user):  
        try:
            logger.info("Attempting to register user")
            existing = User.objects(email=user.email).first()
            if existing:
                 logger.warning("Registration rejected: user already exists")
                 return error('User already exist')
            
            user_dict = user.dict()
            
            userData = User(**user_dict)      
            userData.save()
            logger.info("User registration completed")
            return success("User registered successfully!")
        except Exception as e:
            logger.error("Error while registering user")
            return error(f"Registration failed: {str(e)}")

    async def get_all_users(self):
       items = User.objects()
       return result([item.to_mongo().to_dict() for item in items])
    
    async def delete_user(self, id:int):
          item = User.objects(id=id).first()
          if not item:
               return error('User Not Found')
          item.delete()
          return success("User deleted successfully")
    
    async def login(self, data):
        existing = User.objects(email=data.email).first()
 
        if not existing:
             return error('User Not Found')
        
        if not existing.check_password(data.password):
             return error('Password is incorrect')
        else:
             payload={"id":str(existing.to_mongo().to_dict()['_id'])}
              
             token = existing.generate_token(payload) 
             return result({"token":token},'Login successfully')
    
    async def get_user_by_id(self, id:int):
        user = User.objects(id = ObjectId(id)).first()
        if not user:
             return error('User Not Found')
        return result(user.to_mongo().to_dict())

    async def getUserByRole(self,role:str):
         items = User.objects(role=role)
         return result([item.to_mongo().to_dict() for item in items])
    
    async def updateUser(self,data:UpdateUser):
          item = User.objects(id=ObjectId(data._id)).first()
          if not item:
               raise error("User not found")
          
          item.update(**data.dict())
          item.reload()
          return result(item.to_mongo().to_dict())

  
        
        
    