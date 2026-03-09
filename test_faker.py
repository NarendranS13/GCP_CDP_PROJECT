import pandas as pd
import random
from faker import Faker
import google.cloud.storage as gcs

fake = Faker()


def generate_ecommerce_data(num_users=50, max_orders_per_user=10):
    data = []

    for _ in range(num_users):
        profile = fake.profile(fields=['username','mail'])

        # 1. Determine "Customer Type"
        # 40% chance: Window Shopper (0-1 orders)
        # 50% chance: Casual Buyer (2-5 orders)
        # 10% chance: Power User (6-15 orders)
        user_type = random.random()

        if user_type < 0.4:
            num_orders = random.randint(0, 1)  # Window Shopper
        elif user_type < 0.9:
            num_orders = random.randint(2, 5)  # Casual Buyer
        else:       
            num_orders = random.randint(6, 15)  # Power User

        for _ in range(num_orders):
            data.append({
                "username": profile['username'],
                "email": profile['mail'],
                "order_id": fake.uuid4(),
                "product": random.choice(["Laptop","Phone","Coffee","Desk Lamp","E-book"]),
                "price": round(random.uniform(10.0, 500.0), 2),
                "order_date": fake.date_between(start_date='-1y', end_date='today')

            })

    return pd.DataFrame(data)

def gcs_export_script(df, bucket_name, destination_file_name):
    client = gcs.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(destination_file_name)
    # buckets = list(client.list_buckets())

    # for bucket in buckets:
    #     print(bucket.name)
    json_string = df.to_json(orient='records', lines=True)
    print(f"Uploading data to GCS bucket")
    blob.upload_from_string(
        data = json_string,
        content_type = "application/json"
    )
    print("Upload Successful")

# Generate and preview
df = generate_ecommerce_data()
print(f"Total rows generated: {len(df)}")
print(df.head(10))
gcs_export_script(df, "cdp_batch_data_raw","raw_data/ecommerce_batch.jsonl")

# cdp_batch_data_raw