# MealMate Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    Restaurant ||--o{ Orders : receives
    Customer ||--o{ Orders : places
    Orders ||--|{ OrderItem : contains
    Orders ||--|| Delivery : has
    DeliveryPartner ||--o{ Delivery : completes
    Weather ||--o{ Delivery : affects
    DeliveryPartner ||--o{ PartnerPayout : earns

    Restaurant {
        int restaurant_id PK
        string name UK
        string address
        string cuisine_type
        string phone UK
        float rating
    }

    Customer {
        int customer_id PK
        string name
        string phone UK
        string email UK
        string address
    }

    Orders {
        int order_id PK
        string order_code UK
        int customer_id FK
        int restaurant_id FK
        string order_date
        float total_amount
        string status
    }

    OrderItem {
        int item_id PK
        int order_id FK
        string item_name
        int quantity
        float unit_price
    }

    DeliveryPartner {
        int partner_id PK
        string name
        string phone UK
        string partner_type
        string vehicle_number UK
        float base_salary
        int is_active
    }

    Delivery {
        int delivery_id PK
        int order_id FK
        int partner_id FK
        int weather_id FK
        string promised_delivery_time
        string actual_delivery_time
        float delay_minutes
        int is_on_time
    }

    Weather {
        int weather_id PK
        string weather_date
        int weather_hour
        float temperature_c
        float precipitation_mm
        string weather_condition
    }

    PartnerPayout {
        int payout_id PK
        int partner_id FK
        string payout_month
        int total_deliveries
        int on_time_deliveries
        float on_time_percentage
        float base_pay
        float bonus_amount
        float total_payout
    }
```
