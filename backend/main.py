"""
FastAPI Backend untuk Financial Monitoring System

Aplikasi ini menyediakan API endpoints untuk:
1. Mengambil data transaksi
2. Mengambil statistik transaksi
3. Health check

Semua data di-generate saat aplikasi startup dan disimpan di memory.
API dapat diakses di: http://localhost:8000
Documentation: http://localhost:8000/docs (Swagger UI)
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from datetime import datetime
from typing import Optional, List

from models import Transaction, TransactionsResponse, TransactionsSummary, HealthResponse
from data_generator import TransactionGenerator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global variable untuk menyimpan data transaksi di memory
app_state = {
    "transactions": [],
    "initialized": False
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager
    Menjalankan startup code sebelum app ready, dan shutdown code sebelum app stop
    """
    # Startup: Generate dummy data
    logger.info("Generating dummy transaction data...")
    generator = TransactionGenerator()
    app_state["transactions"] = generator.generate_transactions(count=60)
    app_state["initialized"] = True
    logger.info(f"✓ Generated {len(app_state['transactions'])} transactions")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")


# Inisialisasi FastAPI app
app = FastAPI(
    title="Financial Monitoring API",
    description="Real-time financial monitoring system dengan data transaksi",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware - allow all origins (untuk Grafana Docker container)
# PENTING: Grafana Docker container mengakses API dengan URL host.docker.internal:8000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins untuk development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health check endpoint"
)
async def health_check() -> HealthResponse:
    """
    Endpoint untuk health check
    
    Returns:
        HealthResponse dengan status aplikasi
    """
    return HealthResponse(
        status="healthy",
        message="Financial Monitoring API is running",
        api_version="1.0.0"
    )


# ============================================================================
# API ENDPOINTS UNTUK TRANSAKSI
# ============================================================================

@app.get(
    "/api/v1/transactions",
    response_model=TransactionsResponse,
    tags=["Transactions"],
    summary="Get all transactions with optional filtering"
)
async def get_transactions(
    category: Optional[str] = Query(
        None,
        description="Filter berdasarkan product category"
    ),
    location: Optional[str] = Query(
        None,
        description="Filter berdasarkan location"
    ),
    min_revenue: Optional[float] = Query(
        None,
        ge=0,
        description="Filter minimum revenue (IDR)"
    ),
    max_revenue: Optional[float] = Query(
        None,
        ge=0,
        description="Filter maximum revenue (IDR)"
    ),
    limit: Optional[int] = Query(
        None,
        ge=1,
        le=1000,
        description="Limit jumlah hasil (max 1000)"
    ),
    offset: Optional[int] = Query(
        0,
        ge=0,
        description="Offset untuk pagination"
    ),
) -> TransactionsResponse:
    """
    Endpoint untuk mengambil semua transaksi dengan filter opsional
    
    Query Parameters:
    - category: Filter by product category (e.g., "Elektronik", "Fashion")
    - location: Filter by location (e.g., "Jakarta - Grand Indonesia")
    - min_revenue: Filter minimum revenue in IDR
    - max_revenue: Filter maximum revenue in IDR
    - limit: Jumlah hasil yang dikembalikan
    - offset: Untuk pagination
    
    Returns:
        TransactionsResponse dengan list transaksi yang sesuai filter
    
    Contoh penggunaan:
    - /api/v1/transactions
    - /api/v1/transactions?category=Elektronik
    - /api/v1/transactions?min_revenue=5000000&max_revenue=10000000
    - /api/v1/transactions?limit=10&offset=0
    """
    
    # Filter transaksi berdasarkan parameters
    filtered_transactions = app_state["transactions"]
    
    if category:
        filtered_transactions = [
            t for t in filtered_transactions 
            if t.category.lower() == category.lower()
        ]
    
    if location:
        filtered_transactions = [
            t for t in filtered_transactions 
            if location.lower() in t.location.lower()
        ]
    
    if min_revenue is not None:
        filtered_transactions = [
            t for t in filtered_transactions 
            if t.revenue_idr >= min_revenue
        ]
    
    if max_revenue is not None:
        filtered_transactions = [
            t for t in filtered_transactions 
            if t.revenue_idr <= max_revenue
        ]
    
    # Apply pagination
    total_count = len(filtered_transactions)
    paginated_transactions = filtered_transactions[offset:offset + (limit or len(filtered_transactions))]
    
    return TransactionsResponse(
        success=True,
        message=f"Retrieved {len(paginated_transactions)} transactions",
        count=len(paginated_transactions),
        data=paginated_transactions
    )


@app.get(
    "/api/v1/transactions/{transaction_id}",
    response_model=dict,
    tags=["Transactions"],
    summary="Get single transaction by ID"
)
async def get_transaction_by_id(transaction_id: str):
    """
    Endpoint untuk mengambil single transaction berdasarkan ID
    
    Args:
        transaction_id: Transaction ID yang dicari (e.g., "TRX-000001")
    
    Returns:
        Transaction object jika ditemukan
    
    Raises:
        HTTPException 404 jika transaction tidak ditemukan
    """
    transaction = next(
        (t for t in app_state["transactions"] if t.transaction_id == transaction_id),
        None
    )
    
    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction with ID {transaction_id} not found"
        )
    
    return {
        "success": True,
        "data": transaction
    }


# ============================================================================
# API ENDPOINTS UNTUK STATISTICS & SUMMARY
# ============================================================================

@app.get(
    "/api/v1/statistics",
    response_model=dict,
    tags=["Statistics"],
    summary="Get transaction statistics"
)
async def get_statistics(
    category: Optional[str] = Query(None, description="Filter by category"),
):
    """
    Endpoint untuk mendapatkan statistik transaksi
    
    Query Parameters:
    - category: Filter statistik berdasarkan kategori tertentu (opsional)
    
    Returns:
        Statistics object dengan data:
        - total_transactions: Total jumlah transaksi
        - total_revenue: Total semua revenue
        - average_revenue: Rata-rata revenue
        - min_revenue: Revenue terendah
        - max_revenue: Revenue tertinggi
        - transactions_below_5m: Transaksi dengan revenue < 5 juta
        - transactions_above_10m: Transaksi dengan revenue > 10 juta
    """
    
    transactions = app_state["transactions"]
    
    if category:
        transactions = [
            t for t in transactions 
            if t.category.lower() == category.lower()
        ]
    
    if not transactions:
        raise HTTPException(
            status_code=404,
            detail="No transactions found with given filters"
        )
    
    stats = TransactionGenerator.get_statistics(transactions)
    
    return {
        "success": True,
        "message": "Transaction statistics calculated",
        "data": stats
    }


@app.get(
    "/api/v1/categories",
    response_model=dict,
    tags=["Metadata"],
    summary="Get all available product categories"
)
async def get_categories():
    """
    Endpoint untuk mendapatkan daftar kategori produk yang tersedia
    
    Returns:
        List of available categories
    """
    categories = list(set(t.category for t in app_state["transactions"]))
    categories.sort()
    
    return {
        "success": True,
        "data": categories,
        "count": len(categories)
    }


@app.get(
    "/api/v1/locations",
    response_model=dict,
    tags=["Metadata"],
    summary="Get all available locations"
)
async def get_locations():
    """
    Endpoint untuk mendapatkan daftar lokasi yang tersedia
    
    Returns:
        List of available locations
    """
    locations = list(set(t.location for t in app_state["transactions"]))
    locations.sort()
    
    return {
        "success": True,
        "data": locations,
        "count": len(locations)
    }


@app.get(
    "/api/v1/transactions-by-category",
    response_model=dict,
    tags=["Analytics"],
    summary="Get transaction count and revenue breakdown by category"
)
async def get_transactions_by_category():
    """
    Endpoint untuk mendapatkan breakdown transaksi per kategori
    
    Returns:
        Dictionary dengan kategori sebagai key dan statistik per kategori sebagai value
    """
    breakdown = {}
    
    for category in set(t.category for t in app_state["transactions"]):
        category_transactions = [
            t for t in app_state["transactions"] 
            if t.category == category
        ]
        
        revenues = [t.revenue_idr for t in category_transactions]
        
        breakdown[category] = {
            "count": len(category_transactions),
            "total_revenue": sum(revenues),
            "average_revenue": sum(revenues) / len(revenues),
            "min_revenue": min(revenues),
            "max_revenue": max(revenues),
        }
    
    return {
        "success": True,
        "data": breakdown
    }


@app.get(
    "/api/v1/transactions-by-location",
    response_model=dict,
    tags=["Analytics"],
    summary="Get transaction count and revenue breakdown by location"
)
async def get_transactions_by_location():
    """
    Endpoint untuk mendapatkan breakdown transaksi per lokasi
    
    Returns:
        Dictionary dengan lokasi sebagai key dan statistik per lokasi sebagai value
    """
    breakdown = {}
    
    for location in set(t.location for t in app_state["transactions"]):
        location_transactions = [
            t for t in app_state["transactions"] 
            if t.location == location
        ]
        
        revenues = [t.revenue_idr for t in location_transactions]
        
        breakdown[location] = {
            "count": len(location_transactions),
            "total_revenue": sum(revenues),
            "average_revenue": sum(revenues) / len(revenues),
        }
    
    return {
        "success": True,
        "data": breakdown
    }

@app.get(
    "/api/v1/grafana-transactions",
    tags=["Grafana"],
    summary="Endpoint khusus Grafana Infinity"
)
async def grafana_transactions():
    """
    Endpoint khusus untuk Grafana Infinity datasource.
    Mengembalikan array JSON langsung tanpa wrapper.
    """
    return app_state["transactions"]

# ============================================================================
# ROOT ENDPOINT & DOCUMENTATION
# ============================================================================

@app.get(
    "/",
    tags=["Root"],
    summary="API overview"
)
async def root():
    """
    Root endpoint untuk overview API
    
    Untuk dokumentasi lengkap, kunjungi:
    - Swagger UI: http://localhost:8000/docs
    - ReDoc: http://localhost:8000/redoc
    """
    return {
        "message": "Welcome to Financial Monitoring API v1.0.0",
        "documentation": "http://localhost:8000/docs",
        "endpoints": {
            "health": "/health",
            "transactions": "/api/v1/transactions",
            "statistics": "/api/v1/statistics",
            "categories": "/api/v1/categories",
            "locations": "/api/v1/locations",
            "by_category": "/api/v1/transactions-by-category",
            "by_location": "/api/v1/transactions-by-location"
        }
    }

@app.get("/api/v1/alert-revenue")
async def alert_revenue():
    return [
        {
            "timestamp": t.timestamp,
            "product_name": t.product_name,
            "revenue_idr": t.revenue_idr
        }
        for t in app_state["transactions"]
    ]

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return {
        "success": False,
        "error": exc.detail,
        "status_code": exc.status_code
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Financial Monitoring API...")
    logger.info("API akan tersedia di: http://localhost:8000")
    logger.info("Dokumentasi Swagger: http://localhost:8000/docs")
    
    # Run with uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
