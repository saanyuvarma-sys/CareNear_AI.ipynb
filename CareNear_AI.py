============================================================

CARENEAR AI - COMPLETE COLAB VERSION

Healthcare navigation for ANY area

============================================================

import math
import html
import urllib.parse
import requests
import ipywidgets as widgets

from IPython.display import display, HTML, clear_output

============================================================

BASIC SETTINGS

============================================================

APP_NAME = "CareNear AI"
USER_AGENT = "CareNearAI-Colab/1.0"

============================================================

SAFE HELPERS

============================================================

def esc(value):
return html.escape(str(value or "").strip())

def geocode_area(place):
"""
Converts city/locality/PIN into real coordinates
using OpenStreetMap Nominatim.
"""

url = "https://nominatim.openstreetmap.org/search"  

params = {  
    "q": place.strip(),  
    "format": "jsonv2",  
    "limit": 1  
}  

headers = {  
    "User-Agent": USER_AGENT  
}  

response = requests.get(  
    url,  
    params=params,  
    headers=headers,  
    timeout=15  
)  

response.raise_for_status()  

data = response.json()  

if not data:  
    return None  

latitude = float(data[0]["lat"])  
longitude = float(data[0]["lon"])  
name = data[0].get("display_name", place)  

return latitude, longitude, name

============================================================

DISTANCE CALCULATION

============================================================

def calculate_distance(lat1, lon1, lat2, lon2):

earth_radius = 6371.0088  

p1 = math.radians(lat1)  
p2 = math.radians(lat2)  

dlat = math.radians(lat2 - lat1)  
dlon = math.radians(lon2 - lon1)  

a = (  
    math.sin(dlat / 2) ** 2  
    + math.cos(p1)  
    * math.cos(p2)  
    * math.sin(dlon / 2) ** 2  
)  

a = max(0.0, min(1.0, a))  

return earth_radius * 2 * math.atan2(  
    math.sqrt(a),  
    math.sqrt(1 - a)  
)

============================================================

GOOGLE MAPS LINK

============================================================

def google_maps_link(name, latitude, longitude):

query = urllib.parse.quote_plus(  
    f"{name} near {latitude},{longitude}"  
)  

return (  
    "https://www.google.com/maps/search/"  
    "?api=1&query="  
    + query  
)

def google_maps_specialty_link(specialty, latitude, longitude):

query = urllib.parse.quote_plus(  
    f"{specialty} near {latitude},{longitude}"  
)  

return (  
    "https://www.google.com/maps/search/"  
    "?api=1&query="  
    + query  
)

============================================================

REAL NEARBY HEALTHCARE SEARCH

============================================================

def find_nearby_healthcare(latitude, longitude, radius):

query = f"""  
[out:json][timeout:25];  

(  
  nwr(around:{radius},{latitude},{longitude})["amenity"="hospital"];  

  nwr(around:{radius},{latitude},{longitude})["amenity"="clinic"];  

  nwr(around:{radius},{latitude},{longitude})["amenity"="doctors"];  

  nwr(around:{radius},{latitude},{longitude})["healthcare"="hospital"];  

  nwr(around:{radius},{latitude},{longitude})["healthcare"="clinic"];  

  nwr(around:{radius},{latitude},{longitude})["healthcare"="centre"];  
);  

out center tags;  
"""  

try:  

    response = requests.post(  
        "https://overpass-api.de/api/interpreter",  
        data=query,  
        headers={"User-Agent": USER_AGENT},  
        timeout=35  
    )  

    response.raise_for_status()  

    data = response.json()  

except Exception:  

    return []  

elements = data.get("elements", [])  

hospitals = []  

seen = set()  

for element in elements:  

    tags = element.get("tags", {})  

    name = (  
        tags.get("name")  
        or tags.get("official_name")  
        or ""  
    ).strip()  

    if not name:  
        continue  

    if "lat" in element and "lon" in element:  

        h_lat = float(element["lat"])  
        h_lon = float(element["lon"])  

    elif "center" in element:  

        center = element["center"]  

        if "lat" not in center or "lon" not in center:  
            continue  

        h_lat = float(center["lat"])  
        h_lon = float(center["lon"])  

    else:  
        continue  

    unique_key = (  
        name.lower(),  
        round(h_lat, 5),  
        round(h_lon, 5)  
    )  

    if unique_key in seen:  
        continue  

    seen.add(unique_key)  

    healthcare_type = (  
        tags.get("amenity")  
        or tags.get("healthcare")  
        or "healthcare"  
    )  

    phone = (  
        tags.get("phone")  
        or tags.get("contact:phone")  
        or ""  
    )  

    street = tags.get("addr:street", "")  
    city = tags.get("addr:city", "")  

    address_parts = []  

    if street:  
        address_parts.append(street)  

    if city:  
        address_parts.append(city)  

    address = ", ".join(address_parts)  

    distance = calculate_distance(  
        latitude,  
        longitude,  
        h_lat,  
        h_lon  
    )  

    hospitals.append(  
        {  
            "name": name,  
            "type": healthcare_type,  
            "latitude": h_lat,  
            "longitude": h_lon,  
            "distance": distance,  
            "phone": phone,  
            "address": address  
        }  
    )  

hospitals.sort(  
    key=lambda item: item["distance"]  
)  

return hospitals[:15]

============================================================

SPECIALTY RECOMMENDATION

============================================================

def recommend_specialty(symptoms):

text = (symptoms or "").lower()  

rules = [  

    (  
        [  
            "chest pain",  
            "chest pressure",  
            "heart pain"  
        ],  
        "Emergency Care / General Physician"  
    ),  

    (  
        [  
            "breathing",  
            "difficulty breathing",  
            "shortness of breath"  
        ],  
        "Emergency Care / General Physician"  
    ),  

    (  
        [  
            "headache",  
            "head pain",  
            "migraine",  
            "dizziness",  
            "forehead"  
        ],  
        "General Physician / Neurology"  
    ),  

    (  
        [  
            "rash",  
            "skin",  
            "itch",  
            "acne",  
            "swelling",  
            "allergy"  
        ],  
        "Dermatology / General Physician"  
    ),  

    (  
        [  
            "stomach",  
            "abdomen",  
            "vomit",  
            "vomiting",  
            "diarrhea",  
            "gastric"  
        ],  
        "General Physician / Gastroenterology"  
    ),  

    (  
        [  
            "back pain",  
            "neck pain",  
            "joint",  
            "knee",  
            "bone",  
            "sprain"  
        ],  
        "Orthopedics / General Physician"  
    ),  

    (  
        [  
            "tooth",  
            "teeth",  
            "gum",  
            "dental"  
        ],  
        "Dentistry"  
    ),  

    (  
        [  
            "eye",  
            "vision",  
            "red eye"  
        ],  
        "Ophthalmology"  
    ),  

    (  
        [  
            "ear",  
            "hearing",  
            "throat",  
            "sore throat"  
        ],  
        "ENT / General Physician"  
    ),  

    (  
        [  
            "urine",  
            "urinary",  
            "kidney"  
        ],  
        "Urology / General Physician"  
    ),  

    (  
        [  
            "pregnancy",  
            "pregnant"  
        ],  
        "Obstetrics & Gynecology"  
    )  
]  

for words, specialty in rules:  

    for word in words:  

        if word in text:  
            return specialty  

return "General Physician"

============================================================

PRECAUTIONS

============================================================

def generate_precautions(
symptoms,
severity,
worsening,
other_history
):

text = (  
    (symptoms or "")  
    + " "  
    + (other_history or "")  
).lower()  

precautions = [  

    "Rest and monitor the symptoms.",  

    "Stay hydrated unless a healthcare professional has advised fluid restriction.",  

    "Do not start, stop, or change prescription medicines without professional advice.",  

    "Keep a record of symptoms, duration, medicines and allergies for the doctor."  
]  

if any(  
    word in text  
    for word in [  
        "rash",  
        "skin",  
        "itch",  
        "allergy"  
    ]  
):  

    precautions.extend(  
        [  
            "Avoid scratching the affected area.",  
            "Avoid unknown creams, chemicals or unverified home remedies."  
        ]  
    )  

if any(  
    word in text  
    for word in [  
        "vomit",  
        "vomiting",  
        "diarrhea"  
    ]  
):  

    precautions.append(  
        "Watch for signs of dehydration."  
    )  

if any(  
    word in text  
    for word in [  
        "back pain",  
        "joint",  
        "knee",  
        "sprain"  
    ]  
):  

    precautions.append(  
        "Avoid activities that clearly increase the pain until assessed."  
    )  

if severity == "Severe":  

    precautions.append(  
        "Because the symptoms are severe, arrange prompt medical assessment."  
    )  

if worsening == "Yes":  

    precautions.append(  
        "Because symptoms are getting worse, arrange prompt medical assessment."  
    )  

return precautions

============================================================

DARK UI

============================================================

CSS = """

<style>  
  
.care-root {  
    font-family: Arial, sans-serif;  
    background: #151719;  
    color: #f5f7f8;  
    padding: 14px;  
    border-radius: 16px;  
}  
  
.care-card {  
    background: #22272a;  
    border: 1px solid #455158;  
    border-radius: 16px;  
    padding: 18px;  
    margin: 12px 0;  
}  
  
.care-title {  
    color: #66e6b5;  
    font-size: 30px;  
    font-weight: 800;  
}  
  
.care-heading {  
    color: #66e6b5;  
    font-size: 23px;  
    font-weight: 800;  
    margin-bottom: 10px;  
}  
  
.care-text {  
    color: #f1f5f6;  
    font-size: 16px;  
    line-height: 1.55;  
}  
  
.care-hospital {  
    background: #2a3034;  
    border: 1px solid #4d595f;  
    border-radius: 13px;  
    padding: 14px;  
    margin: 10px 0;  
}  
  
.care-name {  
    color: #ffffff;  
    font-size: 19px;  
    font-weight: 800;  
}  
  
.care-rating {  
    color: #ffd166;  
    font-weight: 800;  
    margin-top: 5px;  
}  
  
.care-button {  
    display: inline-block;  
    background: #0d9aa8;  
    color: #ffffff !important;  
    padding: 11px 15px;  
    border-radius: 9px;  
    text-decoration: none !important;  
    font-weight: 800;  
    margin-top: 9px;  
}  
  
.care-warning {  
    background: #3b3018;  
    border: 1px solid #b18a22;  
    color: #fff0a8;  
    border-radius: 13px;  
    padding: 14px;  
    margin-top: 12px;  
}  
  
.care-success {  
    color: #69f0ae;  
    font-weight: 800;  
}  
  
</style>  """

============================================================

INPUT WIDGETS

============================================================

area_input = widgets.Text(
description="Area:",
placeholder="City / locality / PIN code",
layout=widgets.Layout(width="100%")
)

patient_input = widgets.Text(
description="Patient:",
placeholder="Patient name",
layout=widgets.Layout(width="100%")
)

age_input = widgets.IntText(
value=0,
min=0,
max=130,
description="Age:",
layout=widgets.Layout(width="100%")
)

sex_input = widgets.Dropdown(
options=[
"Prefer not to say",
"Female",
"Male",
"Other"
],
value="Prefer not to say",
description="Sex:",
layout=widgets.Layout(width="100%")
)

symptoms_input = widgets.Textarea(
description="Symptoms:",
placeholder=(
"Enter ALL symptoms and conditions here..."
),
layout=widgets.Layout(
width="100%",
height="100px"
)
)

duration_input = widgets.Text(
description="Duration:",
placeholder="Example: 2 days / 1 week",
layout=widgets.Layout(width="100%")
)

severity_input = widgets.Dropdown(
options=[
"Mild",
"Moderate",
"Severe"
],
value="Mild",
description="Severity:",
layout=widgets.Layout(width="100%")
)

worsening_input = widgets.Dropdown(
options=[
"No",
"Yes",
"Not sure"
],
value="No",
description="Worsening:",
layout=widgets.Layout(width="100%")
)

other_input = widgets.Textarea(
description="Other:",
placeholder=(
"Medical conditions, medicines, allergies, "
"pregnancy, previous history, etc."
),
layout=widgets.Layout(
width="100%",
height="110px"
)
)

radius_input = widgets.Dropdown(
options=[
("5 km", 5000),
("10 km", 10000),
("15 km", 15000),
("25 km", 25000)
],
value=15000,
description="Radius:",
layout=widgets.Layout(width="100%")
)

find_button = widgets.Button(
description="ASSESS + FIND NEARBY HEALTHCARE",
button_style="success",
layout=widgets.Layout(
width="100%",
height="50px"
)
)

output = widgets.Output()

============================================================

MAIN APPLICATION

============================================================

def run_carenear(_):

with output:  

    clear_output(wait=True)  

    print(  
        "Searching the real map database..."  
    )  

try:  

    area = area_input.value.strip()  

    if not area:  

        raise ValueError(  
            "Please enter an area, city, locality or PIN code."  
        )  

    location = geocode_area(area)  

    if location is None:  

        raise ValueError(  
            "Area was not found. Try a more specific locality, city or PIN code."  
        )  

    latitude, longitude, resolved_area = location  

    healthcare = find_nearby_healthcare(  
        latitude,  
        longitude,  
        radius_input.value  
    )  

    specialty = recommend_specialty(  
        symptoms_input.value  
    )  

    precaution_list = generate_precautions(  
        symptoms_input.value,  
        severity_input.value,  
        worsening_input.value,  
        other_input.value  
    )  

    precaution_html = ""  

    for item in precaution_list:  

        precaution_html += (  
            "<li>"  
            + esc(item)  
            + "</li>"  
        )  

    hospital_html = ""  

    if healthcare:  

        for index, hospital in enumerate(  
            healthcare,  
            start=1  
        ):  

            hospital_map = google_maps_link(  
                hospital["name"],  
                hospital["latitude"],  
                hospital["longitude"]  
            )  

            phone_html = ""  

            if hospital["phone"]:  

                phone_html = (  
                    "<div class='care-text'>"  
                    "☎️ "  
                    + esc(hospital["phone"])  
                    + "</div>"  
                )  

            address_html = ""  

            if hospital["address"]:  

                address_html = (  
                    "<div class='care-text'>"  
                    "📍 "  
                    + esc(hospital["address"])  
                    + "</div>"  
                )  

            hospital_html += f"""  

            <div class="care-hospital">  

                <div class="care-name">  
                    {index}. {esc(hospital["name"])}  
                </div>  

                <div class="care-text">  
                    🏥 {esc(hospital["type"])}  
                    &nbsp; • &nbsp;  
                    📏 {hospital["distance"]:.1f} km away  
                </div>  

                <div class="care-rating">  
                    ⭐ Current rating/reviews:  
                    Open Google Maps  
                </div>  

                {phone_html}  

                {address_html}  

                <a  
                    class="care-button"  
                    href="{esc(hospital_map)}"  
                    target="_blank"  
                >  
                    📍 OPEN IN GOOGLE MAPS  
                </a>  

            </div>  

            """  

    else:  

        hospital_html = """  

        <div class="care-warning">  

            No mapped healthcare facility was returned  
            inside the selected radius.  

            <br><br>  

            This does NOT mean there are no hospitals.  

            Use Google Maps below for the current local  
            healthcare listings.  

        </div>  

        """  

    doctor_map = google_maps_specialty_link(  
        specialty,  
        latitude,  
        longitude  
    )  

    patient_name = (  
        patient_input.value.strip()  
        or "Not provided"  
    )  

    patient_age = (  
        str(age_input.value)  
        if age_input.value > 0  
        else "Not provided"  
    )  

    symptoms = (  
        symptoms_input.value.strip()  
        or "Not provided"  
    )  

    duration = (  
        duration_input.value.strip()  
        or "Not provided"  
    )  

    other_history = (  
        other_input.value.strip()  
        or "None provided"  
    )  

    result_html = f"""  

    {CSS}  

    <div class="care-root">  

        <div class="care-card">  

            <div class="care-title">  
                🌿 CareNear AI  
            </div>  

            <div class="care-text">  

                Healthcare navigation for any area  

            </div>  

            <br>  

            <div class="care-text">  

                <b>Resolved location:</b>  
                {esc(resolved_area)}  

            </div>  

            <div class="care-text">  

                <b>Coordinates:</b>  
                {latitude:.6f},  
                {longitude:.6f}  

            </div>  

        </div>  


        <div class="care-card">  

            <div class="care-heading">  
                🩺 Complete Patient Assessment  
            </div>  

            <div class="care-text">  
                <b>Patient:</b>  
                {esc(patient_name)}  
            </div>  

            <div class="care-text">  
                <b>Age:</b>  
                {esc(patient_age)}  
            </div>  

            <div class="care-text">  
                <b>Sex:</b>  
                {esc(sex_input.value)}  
            </div>  

            <div class="care-text">  
                <b>Symptoms:</b>  
                {esc(symptoms)}  
            </div>  

            <div class="care-text">  
                <b>Duration:</b>  
                {esc(duration)}  
            </div>  

            <div class="care-text">  
                <b>Severity:</b>  
                {esc(severity_input.value)}  
            </div>  

            <div class="care-text">  
                <b>Worsening:</b>  
                {esc(worsening_input.value)}  
            </div>  

            <div class="care-text">  
                <b>Other medical history:</b>  
                {esc(other_history)}  
            </div>  

        </div>  

        <div class="care-card">  

            <div class="care-heading">  
                ⚠️ Precautions & Advice  
            </div>  

            <ul class="care-text">  
                {precaution_html}  
            </ul>  

        </div>  

        <div class="care-card">  

            <div class="care-heading">  
                🏥 Nearby Healthcare Facilities  
            </div>  

            {hospital_html}  

        </div>  

        <div class="care-card">  

            <div class="care-heading">  
                👩‍⚕️ Find Doctors by Specialty  
            </div>  

            <div class="care-text">  
                The recommended specialty for the entered  
                symptoms is <b>{esc(specialty)}</b>.  
            </div>  

            <br>  

            <a  
                class="care-button"  
                href="{esc(
