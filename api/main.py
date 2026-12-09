
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from frontend.backend_connection import get_customer_response
from config.logger import logger


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="NEXUS AI API",
    description="Backend API for the NEXUS AI Ecommerce Support System",
    version="1.0.0"
)


# =====================================================
# REQUEST MODEL
# =====================================================

class CustomerRequest(BaseModel):

    customer_query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Customer question or request"
    )


# =====================================================
# RESPONSE MODEL
# =====================================================

class CustomerResponse(BaseModel):

    success: bool
    customer_query: str
    response: str


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/")
def home():

    logger.info("API home endpoint accessed")

    return {
        "message": "Welcome to NEXUS AI API",
        "status": "Running",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    logger.info("Health check requested")

    return {
        "success": True,
        "service": "NEXUS AI",
        "status": "Healthy"
    }


# =====================================================
# CUSTOMER CHAT ENDPOINT
# =====================================================

@app.post(
    "/chat",
    response_model=CustomerResponse
)
def customer_chat(request: CustomerRequest):

    customer_query = request.customer_query.strip()

    if not customer_query:

        logger.warning("Empty customer request received")

        raise HTTPException(
            status_code=400,
            detail="Customer question cannot be empty."
        )

    logger.info("Customer request received: %s", customer_query)

    try:

        # Call the existing NEXUS AI workflow
        answer = get_customer_response(customer_query)

        logger.info("Customer response generated successfully")

        return CustomerResponse(
            success=True,
            customer_query=customer_query,
            response=str(answer)
        )

    except Exception as error:

        logger.exception(
            "Customer chat processing failed: %s",
            error
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process the customer request."
        )
