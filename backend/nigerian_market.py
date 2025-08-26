"""
Nigerian Market Optimization Features
Phone number validation, location services, currency handling, and local business logic
"""

import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timezone
import pytz
from dataclasses import dataclass
from enum import Enum


class MobileNetwork(str, Enum):
    """Nigerian mobile network operators"""
    MTN = "mtn"
    AIRTEL = "airtel"
    GLO = "glo"
    NINE_MOBILE = "9mobile"


@dataclass
class PhoneValidationResult:
    """Result of phone number validation"""
    is_valid: bool = False
    network: Optional[str] = None
    formatted_number: Optional[str] = None
    international_format: Optional[str] = None
    local_format: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class LocationInfo:
    """Nigerian location information"""
    state: Optional[str] = None
    lga: Optional[str] = None  # Local Government Area
    city: Optional[str] = None
    region: Optional[str] = None  # North, Middle Belt, South
    is_recognized: bool = False


class NigerianMarketValidator:
    """Validation and utility functions for Nigerian market"""
    
    # Nigerian mobile network prefixes
    NETWORK_PREFIXES = {
        MobileNetwork.MTN: ["803", "806", "813", "816", "703", "706", "903", "906"],
        MobileNetwork.AIRTEL: ["701", "708", "802", "808", "812", "901", "902"],
        MobileNetwork.GLO: ["805", "807", "815", "811", "905"],
        MobileNetwork.NINE_MOBILE: ["809", "817", "818", "908", "909"]
    }
    
    # Nigerian states and major cities
    STATES_AND_CITIES = {
        "Lagos": {"region": "South", "major_cities": ["Ikeja", "Victoria Island", "Lekki", "Surulere", "Ikorodu"]},
        "Abuja": {"region": "Middle Belt", "major_cities": ["Central Area", "Garki", "Wuse", "Maitama", "Gwarinpa"]},
        "Kano": {"region": "North", "major_cities": ["Kano", "Fagge", "Dala", "Gwale", "Tarauni"]},
        "Oyo": {"region": "South", "major_cities": ["Ibadan", "Ogbomoso", "Iseyin", "Oyo", "Saki"]},
        "Rivers": {"region": "South", "major_cities": ["Port Harcourt", "Obio-Akpor", "Okrika", "Eleme", "Bonny"]},
        "Kaduna": {"region": "North", "major_cities": ["Kaduna", "Zaria", "Kafanchan", "Kachia", "Makarfi"]},
        "Edo": {"region": "South", "major_cities": ["Benin City", "Auchi", "Ekpoma", "Uromi", "Ubiaja"]},
        "Delta": {"region": "South", "major_cities": ["Asaba", "Warri", "Sapele", "Ughelli", "Agbor"]},
        "Ogun": {"region": "South", "major_cities": ["Abeokuta", "Ijebu Ode", "Sagamu", "Ota", "Ilaro"]},
        "Anambra": {"region": "South", "major_cities": ["Awka", "Onitsha", "Nnewi", "Ekwulobia", "Ihiala"]}
    }
    
    def __init__(self):
        self.lagos_timezone = pytz.timezone('Africa/Lagos')
    
    def validate_nigerian_phone(self, phone_number: str) -> PhoneValidationResult:
        """
        Validate and format Nigerian phone numbers
        
        Supports formats:
        - +2348031234567 (international)
        - 08031234567 (local with leading 0)
        - 8031234567 (local without 0)
        """
        result = PhoneValidationResult()
        
        if not phone_number:
            result.error_message = "Phone number is required"
            return result
        
        # Clean the phone number
        clean_number = re.sub(r'[^\d+]', '', phone_number)
        
        # Handle different formats
        if clean_number.startswith('+234'):
            # International format
            local_part = clean_number[4:]
        elif clean_number.startswith('234'):
            # International without +
            local_part = clean_number[3:]
        elif clean_number.startswith('0'):
            # Local format with leading 0
            local_part = clean_number[1:]
        else:
            # Local format without leading 0
            local_part = clean_number
        
        # Validate length and format
        if len(local_part) != 10:
            result.error_message = f"Invalid phone number length: {len(local_part)} digits (expected 10)"
            return result
        
        # Check if it starts with valid network prefix
        prefix = local_part[:3]
        network = self._get_network_from_prefix(prefix)
        
        if not network:
            result.error_message = f"Invalid network prefix: {prefix}"
            return result
        
        # Generate formatted numbers
        result.is_valid = True
        result.network = network.value
        result.local_format = f"0{local_part}"
        result.international_format = f"+234{local_part}"
        result.formatted_number = f"+234{local_part}"
        
        return result
    
    def _get_network_from_prefix(self, prefix: str) -> Optional[MobileNetwork]:
        """Get mobile network from prefix"""
        for network, prefixes in self.NETWORK_PREFIXES.items():
            if prefix in prefixes:
                return network
        return None
    
    def validate_location(self, location_string: str) -> LocationInfo:
        """Validate and extract Nigerian location information"""
        result = LocationInfo()
        
        if not location_string:
            return result
        
        location_lower = location_string.lower()
        
        # Check for Nigerian states and cities
        for state, info in self.STATES_AND_CITIES.items():
            state_lower = state.lower()
            
            if state_lower in location_lower:
                result.state = state
                result.region = info["region"]
                result.is_recognized = True
                
                # Check for specific cities
                for city in info["major_cities"]:
                    if city.lower() in location_lower:
                        result.city = city
                        break
                break
        
        # Check for common location indicators
        if any(keyword in location_lower for keyword in ['nigeria', 'ng', 'abuja', 'lagos']):
            result.is_recognized = True
        
        return result
    
    def format_naira_currency(self, amount: float, include_symbol: bool = True) -> str:
        """Format amount in Nigerian Naira"""
        if include_symbol:
            return f"₦{amount:,.2f}"
        else:
            return f"{amount:,.2f}"
    
    def get_business_hours_context(self, current_time: Optional[datetime] = None) -> Dict[str, Any]:
        """Get Nigerian business hours context"""
        if current_time is None:
            current_time = datetime.now(self.lagos_timezone)
        else:
            # Ensure timezone awareness
            if current_time.tzinfo is None:
                current_time = self.lagos_timezone.localize(current_time)
        
        # Nigerian business hours: 8 AM - 6 PM WAT
        business_start = current_time.replace(hour=8, minute=0, second=0, microsecond=0)
        business_end = current_time.replace(hour=18, minute=0, second=0, microsecond=0)
        
        is_business_hours = business_start <= current_time <= business_end
        is_weekend = current_time.weekday() >= 5  # Saturday = 5, Sunday = 6
        
        return {
            "current_time_wat": current_time,
            "is_business_hours": is_business_hours and not is_weekend,
            "is_weekend": is_weekend,
            "next_business_hours": business_start if current_time < business_start else business_start.replace(day=current_time.day + 1)
        }
    
    def generate_whatsapp_message(
        self, 
        client_name: str, 
        session_id: str, 
        estimated_cost: float = 0.0,
        include_business_hours: bool = True
    ) -> str:
        """Generate WhatsApp message for Nigerian users"""
        
        base_message = f"""Hello {client_name}! 👋

Your BodyFit measurement session is ready:

📏 *Session ID:* {session_id}
🔗 *Direct Link:* https://bodyfit.ng/s/{session_id}

*Next Steps:*
1️⃣ Print calibration sheet (A4 paper, 100% scale - no shrinking!)
2️⃣ Take 4 clear photos (Front, Side, Back, Arm-relaxed)  
3️⃣ Upload within 7 days
4️⃣ Get your measurements instantly"""

        if estimated_cost > 0:
            cost_text = self.format_naira_currency(estimated_cost)
            base_message += f"\n💰 *Processing Cost:* {cost_text}"
        
        if include_business_hours:
            hours_context = self.get_business_hours_context()
            if not hours_context["is_business_hours"]:
                base_message += f"\n\n⏰ *Support Hours:* 8AM - 6PM WAT (Mon-Fri)"
        
        base_message += f"""

❓ *Need Help?* Reply to this message
📞 *Call:* +234-800-BODYFIT

*BodyFit Team* 🇳🇬
_Professional tailoring measurements made easy_"""
        
        return base_message
    
    def calculate_volume_discount(self, session_count: int, base_cost_per_session: float) -> Dict[str, Any]:
        """Calculate volume discounts for bulk sessions"""
        discounts = [
            (50, 0.20),   # 20% off for 50+ sessions
            (20, 0.15),   # 15% off for 20+ sessions  
            (10, 0.10),   # 10% off for 10+ sessions
            (5, 0.05),    # 5% off for 5+ sessions
        ]
        
        discount_rate = 0.0
        for threshold, rate in discounts:
            if session_count >= threshold:
                discount_rate = rate
                break
        
        original_total = session_count * base_cost_per_session
        discount_amount = original_total * discount_rate
        final_total = original_total - discount_amount
        
        return {
            "session_count": session_count,
            "base_cost_per_session": base_cost_per_session,
            "original_total": original_total,
            "discount_rate": discount_rate,
            "discount_amount": discount_amount,
            "final_total": final_total,
            "savings": discount_amount,
            "cost_per_session_after_discount": final_total / session_count if session_count > 0 else 0
        }
    
    def get_regional_insights(self, location_info: LocationInfo) -> Dict[str, Any]:
        """Get insights and context for different Nigerian regions"""
        if not location_info.region:
            return {}
        
        regional_context = {
            "North": {
                "primary_languages": ["Hausa", "Fulani", "Kanuri"],
                "business_culture": "More formal, relationship-focused",
                "peak_business_months": ["October", "November", "December", "January"],
                "considerations": ["Islamic holidays affect scheduling", "Dry season is peak business time"]
            },
            "Middle Belt": {
                "primary_languages": ["English", "Various local languages"],
                "business_culture": "Mixed formal and informal",
                "peak_business_months": ["All year round"],
                "considerations": ["Government and administrative center", "Year-round business activity"]
            },
            "South": {
                "primary_languages": ["Yoruba", "Igbo", "English"],
                "business_culture": "Entrepreneurial, fast-paced",
                "peak_business_months": ["September", "October", "November", "December"],
                "considerations": ["High fashion consciousness", "Peak season around festivals"]
            }
        }
        
        return regional_context.get(location_info.region, {})
    
    def validate_bvn_format(self, bvn: str) -> bool:
        """Validate Bank Verification Number format"""
        if not bvn:
            return False
        
        # BVN should be exactly 11 digits
        clean_bvn = re.sub(r'\D', '', bvn)
        return len(clean_bvn) == 11
    
    def validate_nin_format(self, nin: str) -> bool:
        """Validate National Identification Number format"""
        if not nin:
            return False
        
        # NIN should be exactly 11 digits
        clean_nin = re.sub(r'\D', '', nin)
        return len(clean_nin) == 11
    
    def get_measurement_preferences_by_region(self, region: str) -> Dict[str, Any]:
        """Get measurement preferences by Nigerian region"""
        preferences = {
            "North": {
                "preferred_garments": ["kaftan", "babariga", "suit", "agbada"],
                "measurement_focus": ["chest", "shoulder_width", "sleeve_length", "garment_length"],
                "cultural_considerations": ["Modesty requirements", "Religious dress codes"]
            },
            "Middle Belt": {
                "preferred_garments": ["suit", "dress", "shirt", "traditional_wear"],
                "measurement_focus": ["standard_measurements"],
                "cultural_considerations": ["Mixed cultural preferences"]
            },
            "South": {
                "preferred_garments": ["suit", "dress", "agbada", "iro_and_buba", "senator_wear"],
                "measurement_focus": ["chest", "waist", "hip", "shoulder_width"],
                "cultural_considerations": ["Fashion-forward styling", "Ceremonial wear important"]
            }
        }
        
        return preferences.get(region, preferences["Middle Belt"])
    
    def calculate_shipping_zones(self, state: str) -> Dict[str, Any]:
        """Calculate shipping zones and delivery estimates for different states"""
        # Lagos as base (Zone 1)
        shipping_zones = {
            "Zone 1 (Same Day)": {
                "states": ["Lagos"],
                "delivery_days": "Same day",
                "cost_multiplier": 1.0
            },
            "Zone 2 (Next Day)": {
                "states": ["Ogun", "Oyo", "Osun"],
                "delivery_days": "1-2 days", 
                "cost_multiplier": 1.5
            },
            "Zone 3 (2-3 Days)": {
                "states": ["Abuja", "Edo", "Delta", "Anambra", "Imo", "Abia", "Enugu", "Ebonyi"],
                "delivery_days": "2-3 days",
                "cost_multiplier": 2.0
            },
            "Zone 4 (3-5 Days)": {
                "states": ["Kano", "Kaduna", "Plateau", "Rivers", "Cross River", "Akwa Ibom"],
                "delivery_days": "3-5 days",
                "cost_multiplier": 2.5
            },
            "Zone 5 (5-7 Days)": {
                "states": ["Sokoto", "Katsina", "Jigawa", "Yobe", "Borno", "Bauchi", "Gombe"],
                "delivery_days": "5-7 days",
                "cost_multiplier": 3.0
            }
        }
        
        # Find which zone the state belongs to
        for zone, info in shipping_zones.items():
            if state in info["states"]:
                return {
                    "zone": zone,
                    "delivery_estimate": info["delivery_days"],
                    "cost_multiplier": info["cost_multiplier"],
                    "state": state
                }
        
        # Default to Zone 4 for unlisted states
        return {
            "zone": "Zone 4 (3-5 Days)",
            "delivery_estimate": "3-5 days",
            "cost_multiplier": 2.5,
            "state": state
        }
    
    def get_market_analytics(self) -> Dict[str, Any]:
        """Get Nigerian market analytics and insights"""
        return {
            "market_size": {
                "population": "220+ million",
                "internet_users": "109+ million",
                "mobile_users": "198+ million",
                "online_shoppers": "25+ million"
            },
            "fashion_market": {
                "market_value_usd": "4.7 billion",
                "growth_rate": "8.2% annually",
                "key_segments": ["Traditional wear", "Western wear", "Corporate wear", "Casual wear"]
            },
            "mobile_networks": {
                "market_share": {
                    "MTN": "38.2%",
                    "Airtel": "27.1%", 
                    "Glo": "24.3%",
                    "9mobile": "10.4%"
                },
                "data_penetration": "51.9%",
                "mobile_money_users": "45+ million"
            },
            "economic_indicators": {
                "gdp_per_capita_usd": 2085,
                "inflation_rate": "22.4%",
                "unemployment_rate": "33.3%",
                "minimum_wage_naira": 30000
            },
            "digital_trends": {
                "social_media_users": "33+ million",
                "whatsapp_penetration": "85%+",
                "facebook_users": "27+ million",
                "instagram_users": "16+ million"
            }
        }


# Utility functions for easy import
def validate_nigerian_phone(phone_number: str) -> PhoneValidationResult:
    """Quick phone validation function"""
    validator = NigerianMarketValidator()
    return validator.validate_nigerian_phone(phone_number)


def format_naira(amount: float, include_symbol: bool = True) -> str:
    """Quick currency formatting function"""
    validator = NigerianMarketValidator()
    return validator.format_naira_currency(amount, include_symbol)


def get_network_from_phone(phone_number: str) -> Optional[str]:
    """Get mobile network from phone number"""
    result = validate_nigerian_phone(phone_number)
    return result.network if result.is_valid else None