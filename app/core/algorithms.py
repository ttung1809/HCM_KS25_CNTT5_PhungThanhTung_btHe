import re
from typing import List, Dict, Optional, Any


_PRODUCT_CODE_PATTERN = re.compile(r"^[Pp]\d{3}$")


def clean_and_validate_products(raw_products: List[dict]) -> List[dict]:
    cleaned: List[dict] = []
    for item in raw_products:
        product = dict(item)
        code = str(product.get("product_code", "")).strip()

        if not _PRODUCT_CODE_PATTERN.match(code):
            continue

        product["product_code"] = code.upper()
        cleaned.append(product)

    return cleaned


def binary_search_product(products: List[dict], target_code: str) -> Optional[dict]:
    target = target_code.strip().upper()
    low, high = 0, len(products) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_code = products[mid]["product_code"].strip().upper()

        if mid_code == target:
            return products[mid]
        elif mid_code < target:
            low = mid + 1
        else:
            high = mid - 1

    return None


def sort_products_by_price_desc(products: List[dict]) -> List[dict]:

    def merge(left: List[dict], right: List[dict]) -> List[dict]:
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i]["price"] >= right[j]["price"]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def merge_sort(arr: List[dict]) -> List[dict]:
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = merge_sort(arr[:mid])
        right = merge_sort(arr[mid:])
        return merge(left, right)

    return merge_sort(list(products))


def analyze_order_stats(orders: List[dict]) -> Dict[str, Any]:
    total_revenue = 0.0
    max_order: Optional[dict] = None

    for order in orders:
        if order.get("status") == "COMPLETED":
            total_revenue += order.get("amount", 0)

        if max_order is None or order.get("amount", 0) > max_order.get("amount", 0):
            max_order = order

    return {
        "total_revenue": total_revenue,
        "max_order": max_order,
    }


if __name__ == "__main__":
    raw_products = [
        {"product_code": "P301", "name": "Laptop Dell XPS", "price": 25000000, "stock": 10, "status": "available"},
        {"product_code": " p101 ", "name": "Chuột Logitech", "price": 500000, "stock": 50, "status": "available"},
        {"product_code": "P202", "name": "Màn hình LG 27", "price": 6000000, "stock": 0, "status": "out_of_stock"},
        {"product_code": "P102", "name": "Bàn phím Cơ", "price": 1200000, "stock": 15, "status": "available"},
        {"product_code": "P302", "name": "Tai nghe Sony", "price": 3500000, "stock": 8, "status": "available"},
    ]

    raw_orders = [
        {"order_code": "ORD001", "customer": "Nguyễn Văn A", "amount": 15000000, "status": "COMPLETED"},
        {"order_code": "ORD002", "customer": "Trần Thị B", "amount": 2500000, "status": "COMPLETED"},
        {"order_code": "ORD003", "customer": "Lê Văn C", "amount": 8000000, "status": "PENDING"},
        {"order_code": "ORD004", "customer": "Phạm Văn D", "amount": 45000000, "status": "COMPLETED"},
    ]

    cleaned = clean_and_validate_products(raw_products)
    print("1.1 cleaned:", cleaned)

    sorted_by_code = sorted(cleaned, key=lambda p: p["product_code"])
    print("1.2 binary_search P202:", binary_search_product(sorted_by_code, "P202"))
    print("1.2 binary_search P999:", binary_search_product(sorted_by_code, "P999"))

    print("1.3 sort_desc:", [p["product_code"] for p in sort_products_by_price_desc(cleaned)])

    print("1.4 stats:", analyze_order_stats(raw_orders))
