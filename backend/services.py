import requests
import random
from faker import Faker
from typing import Dict

fake = Faker()


def get_carbon_estimates(lat: float, lon: float) -> Dict[str, float]:
    """
    Get carbon estimates for a given location.
    Attempts to query SoilGrids API, falls back to mock data if unavailable.
    
    Args:
        lat: Latitude of the location
        lon: Longitude of the location
    
    Returns:
        Dictionary with biomass_density, soil_carbon, and estimated_credits
    """
    # Attempt to query SoilGrids API
    try:
        # SoilGrids REST API endpoint for Soil Organic Carbon
        # Note: This is a simplified example - actual SoilGrids API may require different parameters
        soilgrids_url = f"https://rest.isric.org/soilgrids/v2.0/properties/query"
        
        # SoilGrids API parameters
        params = {
            "lon": lon,
            "lat": lat,
            "property": "soc",
            "depth": "0-5cm",
            "value": "mean"
        }
        
        response = requests.get(soilgrids_url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            # Extract SOC value from response (structure may vary)
            soil_carbon = data.get("properties", {}).get("soc", {}).get("mean", None)
            
            if soil_carbon is not None:
                # Calculate biomass density based on soil carbon (simplified relationship)
                biomass_density = soil_carbon * 2.5 + random.uniform(10, 50)
                # Estimate credits (simplified calculation: tons CO2 per hectare)
                estimated_credits = (soil_carbon * 0.1 + biomass_density * 0.05) * 3.67  # CO2 equivalent
                
                return {
                    "biomass_density": round(biomass_density, 2),
                    "soil_carbon": round(soil_carbon, 2),
                    "estimated_credits": round(estimated_credits, 2)
                }
    except Exception as e:
        # API call failed, fall back to mock data
        pass
    
    # Mock data based on latitude (higher carbon near equator, lower near poles)
    # Normalize latitude to -1 (poles) to 1 (equator)
    lat_normalized = abs(lat) / 90.0
    
    # Base values with latitude-based variation
    # Near equator: higher carbon, near poles: lower carbon
    base_soil_carbon = 50 + (lat_normalized * 100)  # Range: 50-150
    base_biomass_density = 30 + (lat_normalized * 70)  # Range: 30-100
    
    # Add some randomness for realism
    soil_carbon = base_soil_carbon + random.uniform(-10, 10)
    biomass_density = base_biomass_density + random.uniform(-15, 15)
    
    # Ensure non-negative values
    soil_carbon = max(0, soil_carbon)
    biomass_density = max(0, biomass_density)
    
    # Estimate credits: simplified calculation
    # Assumes 1 ton of carbon = ~3.67 tons of CO2 equivalent
    estimated_credits = (soil_carbon * 0.1 + biomass_density * 0.05) * 3.67
    
    return {
        "biomass_density": round(biomass_density, 2),
        "soil_carbon": round(soil_carbon, 2),
        "estimated_credits": round(estimated_credits, 2)
    }


def get_live_sensors() -> list:
    """
    Generate a list of 5 dummy sensors with live-looking data.
    Uses faker for realistic data and adds random jitter to simulate live readings.
    
    Returns:
        List of sensor dictionaries with id, status, and last_reading data
    """
    sensors = []
    
    for i in range(5):
        # Generate sensor ID
        sensor_id = f"SENSOR-{fake.bothify(text='####-####', letters='ABCDEFGHJKLMNPQRSTUVWXYZ')}"
        
        # All sensors are online
        status = "Online"
        
        # Generate realistic soil moisture (typically 20-60% for agricultural soils)
        base_moisture = random.uniform(25, 55)
        # Add jitter (±2%) to simulate live readings
        soil_moisture = base_moisture + random.uniform(-2, 2)
        soil_moisture = max(0, min(100, soil_moisture))  # Clamp to 0-100%
        
        # Generate realistic temperature (adjust based on latitude if needed, but keep simple)
        # Typical range: 15-35°C for most agricultural regions
        base_temperature = random.uniform(18, 32)
        # Add jitter (±0.5°C) to simulate live readings
        temperature = base_temperature + random.uniform(-0.5, 0.5)
        
        sensor = {
            "id": sensor_id,
            "status": status,
            "last_reading": {
                "soil_moisture_percent": round(soil_moisture, 1),
                "temperature_celsius": round(temperature, 1)
            }
        }
        
        sensors.append(sensor)
    
    return sensors

