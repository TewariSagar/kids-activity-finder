"""
WSGI handler for AWS Lambda + API Gateway.
This file bridges between Lambda and our FastAPI app using Mangum.
"""
from mangum import Mangum
from app.main import app

# This is what Lambda calls when a request comes in
handler = Mangum(app)
