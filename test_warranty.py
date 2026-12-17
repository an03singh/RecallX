from src.warranty_checker import investigate_warranty

result = investigate_warranty(1)

print("\n--- WARRANTY INVESTIGATION REPORT ---")

for key, value in result.items():
    print(f"{key}: {value}")