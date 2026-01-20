import random

TIER_1_CITIES = {
    "Mumbai": {"state": "Maharashtra", "languages": ["hi", "mr", "en"]},
    "Delhi": {"state": "Delhi", "languages": ["hi", "en", "pa"]},
    "Bengaluru": {"state": "Karnataka", "languages": ["kn", "en", "hi", "ta"]},
    "Hyderabad": {"state": "Telangana", "languages": ["te", "hi", "en"]},
    "Chennai": {"state": "Tamil Nadu", "languages": ["ta", "en"]},
    "Kolkata": {"state": "West Bengal", "languages": ["bn", "hi", "en"]},
    "Pune": {"state": "Maharashtra", "languages": ["mr", "hi", "en"]},
    "Ahmedabad": {"state": "Gujarat", "languages": ["gu", "hi", "en"]},
}

TIER_2_CITIES = {
    "Jaipur": {"state": "Rajasthan", "languages": ["hi"]},
    "Lucknow": {"state": "Uttar Pradesh", "languages": ["hi"]},
    "Chandigarh": {"state": "Chandigarh", "languages": ["hi", "pa", "en"]},
    "Indore": {"state": "Madhya Pradesh", "languages": ["hi"]},
    "Coimbatore": {"state": "Tamil Nadu", "languages": ["ta", "en"]},
    "Kochi": {"state": "Kerala", "languages": ["ml", "en"]},
    "Nagpur": {"state": "Maharashtra", "languages": ["mr", "hi"]},
    "Surat": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Vadodara": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Bhopal": {"state": "Madhya Pradesh", "languages": ["hi"]},
    "Patna": {"state": "Bihar", "languages": ["hi"]},
    "Visakhapatnam": {"state": "Andhra Pradesh", "languages": ["te", "en"]},
}

TIER_3_CITIES = {
    "Nashik": {"state": "Maharashtra", "languages": ["mr", "hi"]},
    "Rajkot": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Dehradun": {"state": "Uttarakhand", "languages": ["hi"]},
    "Ranchi": {"state": "Jharkhand", "languages": ["hi"]},
    "Mysuru": {"state": "Karnataka", "languages": ["kn", "en"]},
    "Trichy": {"state": "Tamil Nadu", "languages": ["ta"]},
    "Guwahati": {"state": "Assam", "languages": ["as", "hi", "en"]},
    "Jammu": {"state": "Jammu and Kashmir", "languages": ["hi", "ur"]},
}

INDIAN_NAMES = {
    "male": {
        "hindi": ["Rahul", "Amit", "Rohan", "Arjun", "Karan", "Vivek", "Nikhil"],
        "muslim": ["Mohammed", "Arif", "Salman", "Imran", "Aamir", "Farhan"],
        "south": ["Raj", "Arun", "Karthik", "Prasad", "Ravi", "Venkat"],
        "punjabi": ["Harpreet", "Gurpreet", "Manpreet", "Jaspreet"],
        "bengali": ["Arnab", "Sourav", "Sayan", "Aritra"],
        "gujarati": ["Jay", "Dhruv", "Yash", "Meet", "Parth"],
        "hi": ["Rahul", "Amit", "Rohan"],
        "mr": ["Amit", "Rohan"],
        "en": ["Rahul", "Arjun"],
        "ta": ["Arun", "Ravi"],
        "te": ["Prasad", "Venkat"],
        "kn": ["Karthik", "Raj"],
        "bn": ["Arnab", "Sourav"],
        "gu": ["Jay", "Dhruv"],
        "pa": ["Harpreet", "Gurpreet"],
        "ml": ["Arun", "Raj"],
        "as": ["Rohan", "Amit"],
        "ur": ["Imran", "Arif"],
    },
    "female": {
        "hindi": ["Priya", "Neha", "Anjali", "Pooja", "Sneha", "Divya"],
        "muslim": ["Ayesha", "Fatima", "Zara", "Sana"],
        "south": ["Lakshmi", "Ananya", "Meera", "Radha"],
        "punjabi": ["Simran", "Harleen", "Navneet"],
        "bengali": ["Ananya", "Shreya", "Riya"],
        "gujarati": ["Riya", "Diya", "Tanvi"],
        "hi": ["Priya", "Neha"],
        "mr": ["Neha", "Pooja"],
        "en": ["Priya", "Anjali"],
        "ta": ["Meera", "Radha"],
        "te": ["Ananya", "Divya"],
        "kn": ["Ananya", "Meera"],
        "bn": ["Shreya", "Riya"],
        "gu": ["Diya", "Tanvi"],
        "pa": ["Simran", "Harleen"],
        "ml": ["Meera", "Radha"],
        "as": ["Priya", "Neha"],
        "ur": ["Ayesha", "Zara"],
    }
}

SURNAMES = {
    "hindi": ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Jain"],
    "muslim": ["Khan", "Ahmed", "Ali", "Sheikh", "Ansari"],
    "south": ["Reddy", "Rao", "Iyer", "Nair", "Menon"],
    "punjabi": ["Singh", "Kaur", "Gill", "Dhillon"],
    "bengali": ["Das", "Sen", "Mukherjee", "Roy"],
    "gujarati": ["Patel", "Shah", "Desai", "Modi"],
    "hi": ["Sharma", "Verma", "Gupta"],
    "mr": ["Sharma", "Kumar"],
    "en": ["Sharma", "Singh"],
    "ta": ["Iyer", "Nair"],
    "te": ["Reddy", "Rao"],
    "kn": ["Rao", "Iyer"],
    "bn": ["Das", "Roy"],
    "gu": ["Patel", "Shah"],
    "pa": ["Singh", "Gill"],
    "ml": ["Nair", "Menon"],
    "as": ["Das", "Roy"],
    "ur": ["Khan", "Ahmed"],
}

SLANG_PATTERNS = {
    "metro_tech": ["bro", "lowkey", "scene", "legit", "kinda", "literally"],
    "tier2_young": ["bhai", "yaar", "matlab", "acha", "theek hai", "bas"],
    "conservative": ["ji", "aap", "bahut", "zyada"],
    "casual": ["yaar", "bhai", "sahi hai", "cool", "nice", "chal"],
    "business": ["exactly", "theek hai", "done", "confirm"],
    "skeptical": ["bhai", "pehle check", "scam"],
    "optimistic": ["bro", "chalo", "try karte"],
}

SAMPLE_PHRASES = {
    "skeptical": [
        "Kuch to gadbad hai",
        "Hidden charges honge pakka",
        "Pehle check kar lete hain",
        "Trust nahi kar sakta easily"
    ],
    "optimistic": [
        "Sounds good bro",
        "Let's try it",
        "Interesting lagta hai",
        "I'm in if it works"
    ],
    "practical": [
        "ROI dekhna padega",
        "Time waste nahi hona chahiye",
        "Price check karo",
        "Delivery kaisi hai?"
    ],
    "conservative": [
        "Family ko pucho pehle",
        "Risky lag raha hai",
        "Bharosa nahi ho raha"
    ],
}

INDIAN_BRANDS = {
    "ecommerce": ["Amazon", "Flipkart", "Myntra", "Meesho", "Ajio", "Nykaa"],
    "payments": ["PhonePe", "Google Pay", "Paytm", "CRED", "Mobikwik"],
    "food": ["Swiggy", "Zomato", "Blinkit", "Zepto"],
    "mobility": ["Ola", "Uber", "Rapido", "Bounce"],
    "social": ["WhatsApp", "Instagram", "YouTube", "Facebook", "ShareChat"],
    "finance": ["Paytm", "PhonePe", "CRED", "Groww", "Zerodha"],
}

OCCUPATIONS = {
    "technology": ["Software Engineer", "Product Manager", "Data Analyst", "QA Engineer", "DevOps Engineer"],
    "finance": ["Accountant", "Financial Analyst", "Bank Manager", "CA", "Investment Advisor"],
    "healthcare": ["Doctor", "Nurse", "Pharmacist", "Medical Rep"],
    "education": ["Teacher", "Professor", "Tutor", "School Principal"],
    "retail": ["Store Manager", "Sales Executive", "Cashier"],
    "manufacturing": ["Engineer", "Quality Manager", "Production Supervisor"],
    "government": ["Clerk", "Officer", "Inspector", "Teacher"],
    "self_employed": ["Shop Owner", "Contractor", "Consultant", "Trader"],
}

INCOME_BANDS = {
    "low": (15000, 30000),
    "lower_mid": (30000, 60000),
    "mid": (60000, 100000),
    "upper_mid": (100000, 200000),
    "high": (200000, 500000),
    "ultra_high": (500000, 2000000),
}

CATEGORY_INTERESTS = [
    "fintech", "electronics", "fashion", "beauty", "food", "health",
    "education", "real_estate", "automotive", "travel", "entertainment"
]

COMMON_PAIN_POINTS = {
    "tier_1_metro": [
        "Too many apps clutter my phone",
        "Hidden charges and fees are annoying",
        "Privacy concerns with data sharing",
        "Delivery delays during peak hours",
        "Customer support is terrible"
    ],
    "tier_2": [
        "Shipping takes too long to my city",
        "Cash on delivery not always available",
        "Return policy unclear or difficult",
        "App only in English, not in my language",
        "Trust issues with online payments"
    ],
    "tier_3": [
        "Internet connectivity is poor",
        "Prefer to buy locally and see products",
        "Don't trust online reviews",
        "Worried about scams and fraud",
        "Difficult to get refunds"
    ]
}

COMMON_GOALS = {
    "young_professional": [
        "Save time on daily tasks",
        "Look good without overspending",
        "Build credit history",
        "Invest for future"
    ],
    "family_oriented": [
        "Provide best for family",
        "Save on household expenses",
        "Secure children's future",
        "Health and safety first"
    ],
    "aspirational": [
        "Upgrade lifestyle",
        "Keep up with trends",
        "Impress peers",
        "Experience premium things"
    ],
    "practical": [
        "Get best value for money",
        "Avoid scams and fraud",
        "Make smart decisions",
        "Don't waste time or money"
    ],
}

LIFESTYLE_CLUSTERS = {
    "tier3_aspirer": {
        "description": "Tier-3 city young person wanting metro lifestyle",
        "trust_in_institutions": 55,
        "status_sensitivity": 75,
        "deal_seeking": 80,
        "online_purchase_frequency": "monthly",
        "cod_preference": 75,
    },
    "govt_job_stability": {
        "description": "Government employee, risk-averse, long-term thinking",
        "trust_in_institutions": 85,
        "status_sensitivity": 40,
        "brand_loyalty": 80,
        "price_sensitivity": 50,
    },
    "small_business_owner": {
        "description": "Small shop owner, cashflow-driven, WhatsApp-first",
        "trust_in_institutions": 50,
        "deal_seeking": 85,
        "emi_comfort": 40,
        "preferred_marketplaces": ["local", "wholesale"],
    }
}

PHONE_MODELS = {
    "budget": ["Redmi 9", "Realme C-series", "Samsung M-series"],
    "midrange": ["Redmi Note 12", "Samsung A-series", "OnePlus Nord"],
    "premium": ["iPhone 13", "Samsung S22", "OnePlus 11"],
    "flagship": ["iPhone 15 Pro", "Samsung S24 Ultra", "Pixel 8 Pro"],
}

TRUST_SOURCES = {
    "high_trust": ["SBI", "HDFC", "ICICI", "Google", "Amazon", "RBI", "Government websites"],
    "medium_trust": ["Flipkart", "Paytm", "CRED", "Newspaper articles", "YouTube reviews"],
    "low_trust": ["Unknown apps", "SMS links", "Facebook ads", "WhatsApp forwards"],
}

def get_random_city(tier: str = None):
    if tier == "tier_1":
        cities = TIER_1_CITIES
    elif tier == "tier_2":
        cities = TIER_2_CITIES
    elif tier == "tier_3":
        cities = TIER_3_CITIES
    else:
        cities = {**TIER_1_CITIES, **TIER_2_CITIES, **TIER_3_CITIES}
    city_name = random.choice(list(cities.keys()))
    return city_name, cities[city_name]

def get_random_name(gender: str, region: str = None):
    if not region:
        region = random.choice(list(INDIAN_NAMES[gender].keys()))
    first_name = random.choice(INDIAN_NAMES[gender].get(region, INDIAN_NAMES[gender]["hindi"]))
    surname = random.choice(SURNAMES.get(region, SURNAMES["hindi"]))
    return f"{first_name} {surname}", first_name

def get_slang_for_persona(persona_type: str):
    return random.sample(SLANG_PATTERNS.get(persona_type, SLANG_PATTERNS["casual"]), 3)

def get_sample_phrases(personality: str):
    return random.sample(SAMPLE_PHRASES.get(personality, SAMPLE_PHRASES["practical"]), 2)
