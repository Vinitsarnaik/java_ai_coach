from typing import Optional
import jwt
import os 
import json
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from bson import ObjectId, json_util
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from utils.success import un_authorized


class JwtHandler:
      
    @staticmethod
    def encode(data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()

        # Fetch expiration time from environment and convert it to an integer
        expiration_minutes = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
        try:
            expiration_minutes = int(expiration_minutes)
        except ValueError:
            raise ValueError(f"Invalid value for ACCESS_TOKEN_EXPIRE_MINUTES: {expiration_minutes}")
        
        # Set expiration time
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
            to_encode.update({"exp": expire})
            
        # Encode JWT token
        encoded_jwt = jwt.encode(to_encode, os.getenv('JWT_SECRET'), algorithm=os.getenv('JWT_ALGO'))
        return encoded_jwt
      
    @staticmethod
    def decode(token): 
        try:
            # Decode token and check if it's valid
            payload = jwt.decode(token, os.getenv('JWT_SECRET'), algorithms=[os.getenv('JWT_ALGO')])
            return payload
        except jwt.ExpiredSignatureError:
            # Token is expired
            return {"message": "Token is Expired"}
        except jwt.PyJWTError:
            # Token is invalid in any other way
            return {"message": "Invalid Token"}
        except Exception as e:
            # Handle any other JWT errors
            return {"message": f"Token error: {str(e)}"}
         

         
class JwtMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, exempt_routes=None):
        super().__init__(app)
        self.exempt_routes = exempt_routes or [] 

    async def dispatch(self, request, call_next):
        
        print(f"Request path: {request.url.path}")
        print(f"Request method: {request.method}")
        
        if request.method == "OPTIONS":
            return await call_next(request)
        if request.url.path in self.exempt_routes:
            return await call_next(request)
            
        auth_header = request.headers.get("authorization") 
        print(f"Auth header: {auth_header}")
        
        if not auth_header:
            print("No authorization header found")
            return JSONResponse(
                content={"message": "Authorization token is missing"},
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        
        token = auth_header.split(" ")[1] if auth_header.startswith("Bearer ") else auth_header
        print(f"Token extracted: {token}")
        
        decoded_token = JwtHandler.decode(token)
        print(f"Decoded token: {decoded_token}")
        
        if "message" in decoded_token:
            print(f"Token error: {decoded_token['message']}")
            return JSONResponse(content={"message": decoded_token['message']},
                              status_code=status.HTTP_401_UNAUTHORIZED)
        
        print(f"Setting user in request state: {decoded_token}")
        request.state.user = decoded_token
        return await call_next(request)
