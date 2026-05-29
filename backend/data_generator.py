"""
Dummy Data Generator untuk Financial Monitoring System

Generator ini membuat 50+ transaksi realistis dengan:
- Timestamp yang UNIK (tidak duplikat) menggunakan timedelta
- Revenue yang bervariasi (ada <5jt, ada >10jt)
- Data produk dan lokasi yang realistis
- Mengikuti pola toko online Indonesia
"""

from datetime import datetime, timedelta
from typing import List
import random
from models import Transaction


class TransactionGenerator:
    """Class untuk generate dummy transaction data"""
    
    # Daftar produk dengan kategori dan harga range realistis
    PRODUCTS = {
        "Elektronik": [
            ("Laptop ASUS VivoBook 15", 10000000, 16000000),
            ("iPhone 14 Pro", 12000000, 16000000),
            ("Samsung Galaxy S23 Ultra", 11000000, 15000000),
            ("iPad Air", 8000000, 12000000),
            ("Monitor LG 27 inch", 2000000, 4000000),
            ("Keyboard Mechanical RGB", 1000000, 3000000),
            ("Mouse Gaming Logitech", 500000, 1500000),
            ("Headphones Sony WH-1000XM4", 3000000, 5000000),
            ("Smart Watch Samsung", 2000000, 4000000),
            ("Camera DSLR Canon EOS", 5000000, 10000000),
        ],
        "Fashion": [
            ("Sneakers Nike Air Max", 1500000, 3000000),
            ("Sepatu Formal Kulit Premium", 800000, 2500000),
            ("Jaket Branded Adidas", 1200000, 2800000),
            ("Celana Jeans Original", 400000, 1200000),
            ("Kemeja Formal Hugo Boss", 900000, 2000000),
            ("Tas Branded Coach", 2000000, 5000000),
            ("Dress Pesta Branded", 1500000, 4000000),
            ("Kaos Premium Calvin Klein", 600000, 1500000),
            ("Dompet Kulit Branded", 500000, 2000000),
            ("Aksesori Perhiasan Gold", 1000000, 5000000),
        ],
        "Makanan": [
            ("Kopi Premium Specialty", 80000, 250000),
            ("Snack Artisan Cokelat", 150000, 450000),
            ("Susu Organik Premium", 100000, 300000),
            ("Madu Asli Lebah Liar", 200000, 600000),
            ("Kue Artisan Butter", 120000, 350000),
            ("Teh Premium Loose Leaf", 90000, 280000),
            ("Selai Buah Homemade", 100000, 250000),
            ("Granola Organic Sehat", 70000, 200000),
            ("Keju Import Eropa", 150000, 500000),
            ("Cokelat Belgia Premium", 100000, 400000),
        ],
        "Rumah & Dapur": [
            ("Sofa Minimalis Modern", 3000000, 8000000),
            ("Kasur Spring Bed Premium", 2000000, 6000000),
            ("Lemari Kayu Jati", 2500000, 7000000),
            ("Meja Makan Minimalis", 1500000, 4000000),
            ("Blender Philips Premium", 1200000, 2000000),
            ("Oven Listrik Panasonic", 2000000, 4500000),
            ("Vacuum Cleaner Shark", 2500000, 4500000),
            ("Panci Set Stainless", 400000, 1000000),
            ("Tempat Tidur Besi Minimalis", 1000000, 2500000),
            ("Gorden Blackout Premium", 500000, 1500000),
        ],
        "Kesehatan & Kecantikan": [
            ("Skincare Set Korea Premium", 600000, 1800000),
            ("Vitamin Kesehatan Multivitamin", 200000, 600000),
            ("Suplemen Collagen Marine", 300000, 800000),
            ("Face Mask Sheet Premium", 150000, 450000),
            ("Peralatan Fitness Home Gym", 500000, 2000000),
            ("Serum Wajah Anti Aging", 400000, 1200000),
            ("Lilin Aromaterapi Premium", 100000, 300000),
            ("Sabun Organik Natural", 80000, 250000),
            ("Minyak Zaitun Extra Virgin", 200000, 600000),
            ("Alat Pijat Elektrik", 250000, 800000),
        ]
    }
    
    # Daftar lokasi toko realistis di Indonesia
    LOCATIONS = [
        "Jakarta - Grand Indonesia",
        "Jakarta - Senayan City",
        "Jakarta - Blok M",
        "Jakarta - Kota Tua",
        "Surabaya - Tunjungan Plaza",
        "Surabaya - Jarak Jangkar",
        "Bandung - Paris Van Java",
        "Bandung - Braga Mall",
        "Medan - Lippo Plaza",
        "Medan - Sun Plaza",
        "Yogyakarta - Malioboro",
        "Yogyakarta - Hartono Mall",
        "Bali - Beachwalk Bali",
        "Bali - Discovery Mall",
        "Makassar - Karebosi Link",
        "Makassar - Mall Panakkok",
        "Semarang - Paragon Mall",
        "Semarang - Citraland",
        "Solo - Solo Grand Mall",
        "Solo - Paragon Solo",
    ]
    
    @staticmethod
    def generate_transactions(count: int = 60) -> List[Transaction]:
        """
        Generate realistic transaction data
        
        Args:
            count: Jumlah transaksi yang akan di-generate (default 60)
        
        Returns:
            List of Transaction objects dengan timestamp yang UNIK
        
        Penjelasan:
        - Setiap transaksi memiliki timestamp yang unik dengan mengurangi 
          interval waktu (detik/menit) untuk setiap iterasi
        - Ini memastikan tidak ada duplikat timestamp
        - Data revenue bervariasi, ada yang <5jt dan ada yang >10jt
        """
        transactions = []
        
        # Start dari waktu sekarang dan mundur ke belakang
        base_time = datetime.utcnow()
        
        for i in range(count):
            # Kurangi waktu dengan interval random (1-5 menit) untuk setiap transaksi
            # Ini memastikan timestamp selalu UNIK
            transaction_time = base_time - timedelta(
                minutes=random.randint(1, 5),
                seconds=random.randint(0, 59)
            )
            
            # Pastikan timestamp mundur terus (tidak ada duplikat)
            base_time = transaction_time - timedelta(seconds=1)
            
            # Pilih kategori random
            category = random.choice(list(TransactionGenerator.PRODUCTS.keys()))
            
            # Pilih produk dari kategori tersebut
            product_name, min_price, max_price = random.choice(
                TransactionGenerator.PRODUCTS[category]
            )
            
            # Generate quantity (1-5 unit)
            quantity = random.randint(1, 5)
            
            # Hitung revenue per unit (variasi harga)
            unit_price = random.uniform(min_price, max_price)
            revenue = unit_price * quantity
            
            # Pilih lokasi random
            location = random.choice(TransactionGenerator.LOCATIONS)
            
            # Buat transaction ID yang unik (format: TRX-XXXXXX)
            transaction_id = f"TRX-{i+1:06d}"
            
            # Buat Transaction object
            transaction = Transaction(
                transaction_id=transaction_id,
                timestamp=transaction_time,
                product_name=product_name,
                category=category,
                quantity=quantity,
                revenue_idr=round(revenue, 2),
                location=location
            )
            
            transactions.append(transaction)
        
        # Sort berdasarkan timestamp (dari paling lama ke paling baru)
        transactions.sort(key=lambda x: x.timestamp)
        
        return transactions
    
    @staticmethod
    def get_statistics(transactions: List[Transaction]) -> dict:
        """Hitung statistik dari transaksi"""
        if not transactions:
            return {}
        
        revenues = [t.revenue_idr for t in transactions]
        
        return {
            "total_transactions": len(transactions),
            "total_revenue": sum(revenues),
            "average_revenue": sum(revenues) / len(revenues),
            "min_revenue": min(revenues),
            "max_revenue": max(revenues),
            "transactions_below_5m": len([r for r in revenues if r < 5000000]),
            "transactions_above_10m": len([r for r in revenues if r > 10000000]),
        }
