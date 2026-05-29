"""
Data Models untuk Financial Monitoring System
Mendefinisikan struktur data transaksi menggunakan Pydantic
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class Transaction(BaseModel):
    """
    Model untuk single transaction
    
    Fields:
    - transaction_id: Unique identifier untuk setiap transaksi
    - timestamp: Waktu transaksi (ISO 8601 format)
    - product_name: Nama produk yang dijual
    - category: Kategori produk (elektronik, fashion, makanan, etc)
    - quantity: Jumlah unit terjual
    - revenue_idr: Total revenue dalam IDR
    - location: Lokasi toko/penjualan
    """
    transaction_id: str = Field(..., description="Unique transaction identifier")
    timestamp: datetime = Field(..., description="Transaction timestamp (ISO 8601)")
    product_name: str = Field(..., description="Product name")
    category: str = Field(..., description="Product category")
    quantity: int = Field(..., ge=1, description="Quantity sold")
    revenue_idr: float = Field(..., ge=0, description="Revenue in IDR")
    location: str = Field(..., description="Location/store name")

    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TRX-001",
                "timestamp": "2025-05-26T10:30:45Z",
                "product_name": "Laptop ASUS VivoBook 15",
                "category": "Elektronik",
                "quantity": 1,
                "revenue_idr": 15500000.00,
                "location": "Jakarta - Blok M"
            }
        }


class TransactionsResponse(BaseModel):
    """Response wrapper untuk list transaksi"""
    success: bool
    message: str
    count: int
    data: List[Transaction]


class TransactionsSummary(BaseModel):
    """Summary statistik transaksi"""
    total_transactions: int
    total_revenue: float
    average_revenue: float
    min_revenue: float
    max_revenue: float
    transactions_below_5m: int
    transactions_above_10m: int


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str
    api_version: str
