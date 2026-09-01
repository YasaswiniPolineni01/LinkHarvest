from datetime import date


def calculate_match_score(supply, demand, buyer):
    score = 0.0

    # Crop match
    if supply.crop.lower() == demand.crop.lower():
        score += 30

    # Variety match
    if demand.variety:
        if supply.variety and supply.variety.lower() == demand.variety.lower():
            score += 15
        else:
            return 0.0

    # Quantity match
    if supply.quantity >= demand.quantity:
        score += 15

    # Quality match
    if demand.quality:
        if supply.quality and supply.quality.lower() == demand.quality.lower():
            score += 10

    # Date match
    if demand.required_date and supply.availability_date:
        if supply.availability_date <= demand.required_date:
            score += 10

    # Location match
    if demand.location and supply.location:
        if supply.location.lower() == demand.location.lower():
            score += 10

    # Price compatibility
    if demand.price and supply.price:
        if supply.price <= demand.price:
            score += 10

    return round(score, 2)