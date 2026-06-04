import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from datetime import date

# ─────────────────────────────────────────────────────────────────
# 1. PAGE CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="🌍 Global Supply Chain Shock Intelligence Platform",
    layout="wide",
    page_icon="🌍"
)

# ─────────────────────────────────────────────────────────────────
# 2. GLOBAL CSS
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
    background-color: #0d1117 !important;
    color: #e6edf3 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #161b22 !important;
    border-right: 1px solid #30363d !important;
}
section[data-testid="stSidebar"] * { color: #e6edf3 !important; }

/* Tabs */
button[data-baseweb="tab"] {
    background: #161b22 !important;
    border-radius: 8px 8px 0 0 !important;
    color: #8b949e !important;
    font-weight: 600 !important;
    border: 1px solid #30363d !important;
    border-bottom: none !important;
    padding: 10px 22px !important;
    margin-right: 3px !important;
    transition: all 0.2s ease !important;
}
button[data-baseweb="tab"]:hover { color: #e6edf3 !important; background: #21262d !important; }
button[data-baseweb="tab"][aria-selected="true"] {
    background: #21262d !important;
    color: #58a6ff !important;
    border-top: 2px solid #58a6ff !important;
}

/* Metrics */
[data-testid="metric-container"] {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 12px !important;
    padding: 20px 24px !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 24px rgba(88, 166, 255, 0.12) !important;
}
[data-testid="stMetricLabel"] { color: #8b949e !important; font-size: 0.8rem !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stMetricValue"] { color: #e6edf3 !important; font-size: 2rem !important; font-weight: 800 !important; }

/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 10px !important; border: 1px solid #30363d !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #238636, #2ea043) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    padding: 10px 24px !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px) !important; }

/* Download button */
[data-testid="stDownloadButton"] > button {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    color: #58a6ff !important;
}

/* Selectbox / Slider */
.stSelectbox > div > div, .stSlider { background: transparent !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# 3. SHARED CHART LAYOUT DEFAULTS
# ─────────────────────────────────────────────────────────────────
DARK_LAYOUT = dict(
    paper_bgcolor="#0d1117",
    plot_bgcolor="#161b22",
    font=dict(family="Inter, sans-serif", color="#e6edf3"),
    margin=dict(l=20, r=20, t=50, b=20),
)

def apply_dark(fig, height=420, title=None):
    updates = dict(**DARK_LAYOUT, height=height)
    if title:
        updates["title"] = dict(text=title, font=dict(size=16, color="#e6edf3"), x=0.01)
    fig.update_layout(**updates)
    fig.update_xaxes(gridcolor="#21262d", zerolinecolor="#30363d", color="#8b949e")
    fig.update_yaxes(gridcolor="#21262d", zerolinecolor="#30363d", color="#8b949e")
    return fig

# ─────────────────────────────────────────────────────────────────
# 4. DATA DEFINITIONS
# ─────────────────────────────────────────────────────────────────
SHOCK_OPTS = [
    "Oil Price Shock (+35%)"
]

# --- TAB 1 : Simulator data ---
SIM_DATA = {
    "Oil Price Shock (+35%)": {
        "metrics": ("6 Sectors", "-12.0%", "18–24 Mos"),
        "industries": pd.DataFrame({
            "Industry":          ["Petrochemicals","Airlines","Logistics","Automotive","Agriculture","FMCG"],
            "Revenue Impact":    [-22, -18, -14, -12, -10, -8],
            "Risk Level":        ["High","High","Medium","Medium","Low","Low"],
            "Recovery Timeline": ["12–18 Mos","18–24 Mos","9–12 Mos","6–9 Mos","3–6 Mos","1–3 Mos"],
        }),
        "suppliers": [
            ("⛽ Energy & Petrochemical Suppliers",
             "Saudi Aramco partners, Kuwait refiners, Iranian feedstock traders — delivery reliability drops 40% as spot prices spike."),
            ("✈️ Aviation & Logistics Networks",
             "Delta Air Cargo, FedEx, DB Schenker — surcharge clauses trigger; Tier-2 freight forwarders face liquidity crunches."),
            ("🌾 Agricultural Input Suppliers",
             "Fertilizer majors (Yara, CF Industries) pass 28% cost hike to farmers; tractor & machinery OEMs delay deliveries."),
        ],
        "countries": pd.DataFrame({
            "Country":       ["India","Japan","South Korea","Germany","Pakistan","Bangladesh"],
            "Exposure Level":["Critical","High","High","High","Severe","Severe"],
            "Primary Reason":["85% crude import reliance","97% energy import dependency","Energy-intensive export economy","Industrial gas dependency","Low FX reserves + fuel imports","Diesel-powered garment sector"],
        }),
    },
    "Semiconductor Supply Disruption (-40%)": {
        "metrics": ("6 Sectors", "-21.3%", "24–36 Mos"),
        "industries": pd.DataFrame({
            "Industry":          ["Consumer Electronics","Automotive","Industrial Equipment","Telecom","Defense","Medical Devices"],
            "Revenue Impact":    [-35, -28, -18, -20, -15, -12],
            "Risk Level":        ["High","High","Medium","Medium","Medium","Low"],
            "Recovery Timeline": ["18–24 Mos","12–18 Mos","9–12 Mos","9–12 Mos","6–9 Mos","3–6 Mos"],
        }),
        "suppliers": [
            ("🇹🇼 Taiwanese Foundry Network",
             "TSMC, UMC, ASE Group — 92-day lead times extend to 28+ months; allocation ratios enforced at 40% of normal volumes."),
            ("🔬 Equipment & Materials Suppliers",
             "ASML (lithography), Tokyo Electron (etch tools), Shin-Etsu (wafers) — equipment delivery windows shift 18 months out."),
            ("📦 EMS & PCB Assembly Partners",
             "Foxconn, Flex, Jabil — component shortages cascade into 30–50% lower assembly throughput across all product lines."),
        ],
        "countries": pd.DataFrame({
            "Country":       ["Taiwan","USA","Japan","South Korea","Germany","Vietnam"],
            "Exposure Level":["Epicenter","Critical","High","High","High","Medium"],
            "Primary Reason":["90% of advanced chip production","Largest chip consumer economy","Equipment & materials dependency","Memory/display chip exposure","Auto & industrial chip reliance","Electronics assembly hub exposure"],
        }),
    },
    "Rare Earth Export Restriction": {
        "metrics": ("6 Sectors", "-27.5%", "12–30 Mos"),
        "industries": pd.DataFrame({
            "Industry":          ["EV Batteries","Defense Systems","Wind Turbines","Smartphones","Semiconductors","Catalytic Converters"],
            "Revenue Impact":    [-40, -35, -30, -25, -20, -15],
            "Risk Level":        ["High","High","High","High","Medium","Medium"],
            "Recovery Timeline": ["24+ Mos","18–24 Mos","12–18 Mos","9–12 Mos","12–15 Mos","6–9 Mos"],
        }),
        "suppliers": [
            ("🇨🇳 Chinese Rare Earth Processors",
             "Lynas, MP Materials lose primary feedstock; China controls 85% of neodymium/dysprosium processing globally."),
            ("⚡ Battery & Magnet Manufacturers",
             "Panasonic, CATL, Shin-Etsu Magnetics — NdFeB magnet output collapses 60%; motor manufacturers halt production lines."),
            ("🛡️ Defense Procurement Chains",
             "Lockheed, BAE, Thales — rare earth quotas enforced; F-35 and missile guidance components face 24-month sourcing gaps."),
        ],
        "countries": pd.DataFrame({
            "Country":       ["USA","Japan","Germany","South Korea","France","Australia"],
            "Exposure Level":["Critical","Critical","Critical","High","High","Medium"],
            "Primary Reason":["EV & defense dependency","Motor & electronics reliance","Auto & industrial magnets","EV battery production","Wind turbine manufacture","Mining but no processing capacity"],
        }),
    },
}

# --- TAB 2 : Risk Map data ---
MAP_DATA = {
    "Oil Price Shock (+35%)": {
        "title": "🗺️ Global Supply Chain Risk — Oil Price Shock Impact",
        "countries": pd.DataFrame({
            "Country":          ["India","Japan","South Korea","Germany","France","Italy","Spain","Turkey","Pakistan","Bangladesh","Saudi Arabia","United Arab Emirates","Russia","Norway","Canada"],
            "Risk Score":       [90,85,82,78,72,70,65,60,55,50,15,18,20,12,25],
            "Primary Dependency":["Crude imports 85%","Energy imports 97%","Energy-intensive exports","Industrial gas use","Aviation & logistics","Refining & imports","Transport logistics","Energy imports + FX","Fuel imports + reserves","Diesel for garments","Net crude exporter","Net crude exporter","Net crude exporter","North Sea exporter","Oil sands producer"],
            "Most Affected Sector":["Automotive & FMCG","Auto & Electronics","Semiconductors","Chemicals & Mfg","Aviation & Tourism","Mfg & Agribusiness","Agriculture & Dist.","Textiles & Constr.","Agriculture & Logs","Garments & Agri","Energy (beneficiary)","Ports & Energy","Oil & Gas","Offshore Oil & Gas","Oil Sands & Mining"],
            "Est. GDP Impact %": [-2.1,-1.8,-1.9,-1.5,-1.2,-1.4,-1.1,-2.5,-3.2,-2.8,+5.4,+4.2,+3.8,+3.5,+1.2],
        }),
    },
    "Semiconductor Supply Disruption (-40%)": {
        "title": "🗺️ Global Supply Chain Risk — Semiconductor Disruption Impact",
        "countries": pd.DataFrame({
            "Country":          ["United States","Japan","South Korea","Germany","Taiwan","China","Netherlands","Vietnam","Malaysia","India"],
            "Risk Score":       [85,90,88,75,95,70,65,60,55,50],
            "Primary Dependency":["Largest chip consumer","Equipment & materials","Memory/display chips","Auto & industrial ICs","90% advanced chip mfg","Consumer electronics","ASML equipment hub","Electronics assembly","PCB & assembly hub","IT services & assembly"],
            "Most Affected Sector":["Consumer Tech & Auto","Auto & Electronics","Semiconductors","Automotive","Chip Fabrication","Consumer Electronics","Chip Mfg Equipment","Electronics Mfg","Assembly & PCB","IT & Electronics"],
            "Est. GDP Impact %": [-1.6,-2.1,-2.4,-1.3,-4.2,-0.9,-1.1,-1.4,-1.2,-0.7],
        }),
    },
    "Rare Earth Export Restriction": {
        "title": "🗺️ Global Supply Chain Risk — Rare Earth Export Restriction Impact",
        "countries": pd.DataFrame({
            "Country":          ["United States","Japan","Germany","South Korea","France","United Kingdom","Australia","Canada","China","Russia"],
            "Risk Score":       [88,85,90,82,78,72,65,70,10,20],
            "Primary Dependency":["EV & defense magnets","Motor & elec. magnets","Auto & industrial magnets","EV battery production","Wind turbine magnets","Defense & clean energy","Mining but no processing","Mining + refining","Controls 85% processing","Secondary supplier"],
            "Most Affected Sector":["EV & Defense","Motors & Electronics","Automotive & Wind","EV Batteries","Wind Energy","Defense Systems","Raw Mining Only","Mining & Refining","Rare Earth (beneficiary)","Secondary Metals"],
            "Est. GDP Impact %": [-1.9,-2.0,-2.3,-1.8,-1.5,-1.3,-0.5,-0.3,+6.1,+1.2],
        }),
    },
}

# --- TAB 3 : Consumer Impact data ---
CONSUMER_DATA = {
    "Oil Price Shock (+35%)": {
        "products": ["Gasoline & Fuel","Airfare","Shipping & Delivery","Plastics & Synthetics","Groceries"],
        "hikes":    [25.7, 18.9, 12.9, 10.3, 5.1],
        "timeline": {
            "Gasoline":  [20, 25, 25.7, 26, 26, 25.5, 25, 24.8],
            "Airfare":   [5, 12, 18.9, 19.5, 20, 19, 18, 17.5],
            "Food":      [0, 2, 5, 8, 10.3, 11, 11.5, 12],
            "Plastics":  [3, 7, 10, 12, 12.9, 13, 13.2, 13.5],
        },
        "summary": "The Oil Price Shock propagates rapidly through fuel-dependent supply chains. Transport surcharges compound at every supply chain tier, driving consumer inflation across essentials.",
    },
    "Semiconductor Supply Disruption (-40%)": {
        "products": ["Smartphones","Laptops & PCs","Automobiles","Home Appliances","Medical Equipment"],
        "hikes":    [35, 28, 22, 18, 15],
        "timeline": {
            "Smartphones":  [5, 12, 20, 28, 33, 35, 35, 34],
            "Laptops":      [3, 8, 16, 22, 26, 28, 28, 27],
            "Automobiles":  [1, 5, 10, 16, 20, 22, 22, 21],
            "Appliances":   [2, 6, 11, 15, 17, 18, 18, 17],
        },
        "summary": "Semiconductor scarcity drives up prices of all chip-dependent goods. Automotive and consumer tech face the steepest price hikes as inventory buffers drain within 90 days.",
    },
    "Rare Earth Export Restriction": {
        "products": ["Electric Vehicles","Defense Equipment","Wind Energy Cost","Smartphone Batteries","Industrial Motors"],
        "hikes":    [40, 35, 30, 25, 20],
        "timeline": {
            "EVs":          [5, 12, 22, 30, 36, 40, 40, 39],
            "Defense":      [4, 10, 18, 26, 32, 35, 35, 34],
            "Wind Energy":  [2, 7, 14, 21, 27, 30, 30, 29],
            "Batteries":    [3, 8, 15, 20, 23, 25, 25, 24],
        },
        "summary": "Rare earth restrictions create acute shortages in magnet and battery materials. EV production costs surge 40% as neodymium and dysprosium availability collapses globally.",
    },
}

# --- TAB 4 : Investment data ---
INVEST_DATA = {
    "Oil Price Shock (+35%)": {
        "buy":  ["Oil & Gas Stocks","Renewable Energy ETFs","Coal Companies","Defense Sector","Domestic Agriculture"],
        "hold": ["Banking Sector","Healthcare","IT Services","Telecom","Real Estate"],
        "exit": ["Airlines","Logistics Companies","Auto Manufacturers","FMCG Exporters","Chemical Industries"],
        "equity": pd.DataFrame({
            "Sector":   ["Oil & Gas","Renewables","Coal","Airlines","Logistics","Auto Mfg","Petrochemicals","Agri Input"],
            "Impact %": [+28, +18, +15, -22, -16, -12, -25, -8],
        }),
        "matrix": pd.DataFrame({
            "Sector":             ["Oil & Gas","Renewables","Coal","Airlines","Logistics","Auto Mfg","Agri","Retail"],
            "Risk Score":         [20, 30, 35, 90, 75, 70, 55, 50],
            "Opportunity Score":  [85, 78, 60, 10, 15, 20, 40, 35],
            "Recommended Action": ["BUY","BUY","BUY","EXIT","EXIT","REDUCE","HOLD","HOLD"],
            "One-line Reason":    [
                "Direct pricing power beneficiary",
                "Demand pull from fuel alternatives",
                "Short-term fuel mix substitution",
                "Fuel is 35% of operating costs",
                "Surcharges erode thin margins",
                "Input cost inflation compresses margins",
                "Fertilizer cost hike offsets gains",
                "Consumer wallet squeezed by fuel bills",
            ],
        }),
    },
    "Semiconductor Supply Disruption (-40%)": {
        "buy":  ["Chip Equipment Makers","Legacy Foundries","Recycling Tech","Defense Tech","Industrial Automation"],
        "hold": ["Software Companies","Cloud Providers","Healthcare IT","Telecom Infrastructure","Banking Sector"],
        "exit": ["Consumer Electronics","Automotive OEMs","EV Manufacturers","Consumer Appliances","PC & Laptop Brands"],
        "equity": pd.DataFrame({
            "Sector":   ["Fab Equipment","Legacy Foundries","Recycling Tech","Consumer Tech","Automotive","Cloud","EV Mfg","Appliances"],
            "Impact %": [+32, +24, +14, -30, -22, -12, -18, -15],
        }),
        "matrix": pd.DataFrame({
            "Sector":             ["Fab Equipment","Legacy Foundries","Recycling","Consumer Tech","Automotive","Cloud","EVs","Telecom"],
            "Risk Score":         [15, 25, 30, 88, 80, 40, 75, 45],
            "Opportunity Score":  [90, 80, 70, 8, 12, 60, 15, 55],
            "Recommended Action": ["BUY","BUY","BUY","EXIT","EXIT","HOLD","REDUCE","HOLD"],
            "One-line Reason":    [
                "ASML & TEL see multi-year order surge",
                "Legacy nodes face demand surge",
                "Reclaimed silicon commands premium",
                "Inventory rundown imminent",
                "JIT manufacturing halts loom",
                "Software unaffected short-term",
                "Battery & chip shortage double hit",
                "Infrastructure needs intact",
            ],
        }),
    },
    "Rare Earth Export Restriction": {
        "buy":  ["Rare Earth Miners (ex-China)","Battery Recyclers","Alternative Magnet R&D","Defense Contractors","Uranium & Nuclear"],
        "hold": ["Software & SaaS","Financial Services","Healthcare Pharma","Oil & Gas","Food & Beverage"],
        "exit": ["EV Manufacturers","Wind Turbine OEMs","Consumer Electronics","Defense Supply Chain","Industrial Motor Mfg"],
        "equity": pd.DataFrame({
            "Sector":   ["RE Miners","Battery Recycling","Alt Magnets","Defense","EV Mfg","Wind OEMs","Consumer Elec","Industrial Motors"],
            "Impact %": [+38, +25, +18, +12, -35, -25, -18, -20],
        }),
        "matrix": pd.DataFrame({
            "Sector":             ["RE Miners","Battery Recycling","Alt Magnets","Defense","EV Mfg","Wind OEMs","Consumer Elec","Industrial Motors"],
            "Risk Score":         [10, 20, 25, 30, 92, 85, 70, 75],
            "Opportunity Score":  [92, 85, 75, 65, 8, 10, 18, 15],
            "Recommended Action": ["BUY","BUY","BUY","BUY","EXIT","EXIT","REDUCE","REDUCE"],
            "One-line Reason":    [
                "Supply scarcity drives 3-5x price premium",
                "Reclaimed neodymium commands premium pricing",
                "Patent value surges as alternatives sought",
                "Approved budgets buffer procurement shock",
                "Battery and magnet cost doubles",
                "NdFeB magnet shortage halts production",
                "Smartphone battery costs surge 25%",
                "Permanent magnet motor supply collapses",
            ],
        }),
    },
}

# --- TAB 5 : Fallback reports ---
FALLBACK_REPORTS = {
    "Oil Price Shock (+35%)": """EXECUTIVE BRIEFING — SUPPLY CHAIN SHOCK ALERT
Date: {date}
Classification: URGENT — BOARD LEVEL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SITUATION SUMMARY
A sustained Oil Price Shock at {intensity}% intensity has materially disrupted global energy markets. Brent crude has surged, triggering cost escalation across 6 critical industries. Immediate procurement and logistics exposure must be assessed within 72 hours.

2. INDUSTRIES MOST AFFECTED
• Petrochemicals: -22% revenue impact; feedstock costs untenable at spot rates
• Airlines: -18% impact; fuel represents 35% of total operating costs
• Logistics & Freight: -14% margins; surcharges cascading to all customers
• Automotive: -12% impact; plastics and transport input inflation
• Agriculture: -10%; fertilizer and diesel machinery cost pressures
• FMCG: -8%; packaging and last-mile delivery cost spikes

3. CONSUMER IMPACT
• Gasoline & Fuel: +25.7% retail price increase within 30 days
• Airfare: +18.9% average ticket price increase
• Shipping & Delivery: +12.9% logistics surcharges passed to consumers
• Groceries: +5.1% food inflation from transport and packaging costs

4. INVESTMENT IMPLICATIONS
• BUY: Oil & Gas stocks, Renewable Energy ETFs, Coal, Defense
• HOLD: Banking, Healthcare, IT Services, Telecom
• AVOID/EXIT: Airlines, Logistics, Auto Manufacturers, FMCG Exporters

5. GEOGRAPHIC RISK ZONES
• CRITICAL: India (90), Japan (85), South Korea (82), Germany (78)
• HIGH: France (72), Italy (70), Spain (65), Turkey (60)
• BENEFITING: Saudi Arabia, UAE, Russia, Norway, Canada

6. IMMEDIATE RECOMMENDATIONS
1. Activate fuel hedging contracts and lock in 6-month forward rates immediately
2. Audit all tier-1 supplier contracts for fuel surcharge pass-through clauses
3. Accelerate fleet electrification and multi-modal logistics route optimization

7. 30-DAY OUTLOOK
Energy price volatility is expected to persist for 8–12 weeks pending OPEC+ response. Consumer inflation will peak in weeks 4–6 before partial demand destruction moderates prices.""",

    "Semiconductor Supply Disruption (-40%)": """EXECUTIVE BRIEFING — SUPPLY CHAIN SHOCK ALERT
Date: {date}
Classification: URGENT — BOARD LEVEL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SITUATION SUMMARY
A Semiconductor Supply Disruption at {intensity}% intensity has triggered critical shortages across chip-dependent manufacturing sectors. Advanced node wafer availability has collapsed, impacting 6 major industries. Board-level intervention is required to manage inventory and customer commitments.

2. INDUSTRIES MOST AFFECTED
• Consumer Electronics: -35%; smartphone and PC production halted
• Automotive: -28%; JIT assembly lines shutting within 45 days
• Industrial Equipment: -18%; PLC and controller lead times extend 28 months
• Telecom: -20%; network equipment rollout delays of 12–18 months
• Defense: -15%; tactical systems procurement faces allocation ratios
• Medical Devices: -12%; regulatory fast-tracks required for alternate sourcing

3. CONSUMER IMPACT
• Smartphones: +35% average selling price inflation
• Laptops & PCs: +28% retail price increase
• Automobiles: +22% new vehicle sticker price surge
• Home Appliances: +18% price increase across smart appliances

4. INVESTMENT IMPLICATIONS
• BUY: Fab Equipment makers, Legacy Foundries, Recycling Tech
• HOLD: Cloud Providers, Healthcare IT, Telecom Infrastructure
• AVOID/EXIT: Consumer Electronics brands, Automotive OEMs, EV Manufacturers

5. GEOGRAPHIC RISK ZONES
• CRITICAL: Taiwan (95), Japan (90), South Korea (88), USA (85)
• HIGH: Germany (75), China (70)
• MODERATE: Netherlands (65), Vietnam (60), Malaysia (55)

6. IMMEDIATE RECOMMENDATIONS
1. Establish dual-foundry sourcing agreements across Taiwan, US, and European fabs immediately
2. Enforce minimum 6-month component safety stock for all tier-1 critical ICs
3. Initiate hardware re-engineering to qualify legacy-node alternatives within 90 days

7. 30-DAY OUTLOOK
Chip allocation ratios will tighten further as Q4 holiday production demands escalate. Recovery timeline of 24–36 months assumes no further geopolitical escalation in the Taiwan Strait.""",

    "Rare Earth Export Restriction": """EXECUTIVE BRIEFING — SUPPLY CHAIN SHOCK ALERT
Date: {date}
Classification: URGENT — BOARD LEVEL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SITUATION SUMMARY
A Rare Earth Export Restriction at {intensity}% intensity has created acute material shortages for the global clean energy and defense industrial base. China's 85% control of rare earth processing creates a near-monopoly choke point. Immediate material substitution and recycling programs must be activated.

2. INDUSTRIES MOST AFFECTED
• EV Batteries: -40%; neodymium and dysprosium motor magnet collapse
• Defense Systems: -35%; missile guidance and radar component shortfalls
• Wind Turbines: -30%; NdFeB permanent magnet generator production halted
• Smartphones: -25%; battery and vibration motor component shortages
• Semiconductors: -20%; rare earth polishing compounds depleted
• Catalytic Converters: -15%; cerium and lanthanum supply disruption

3. CONSUMER IMPACT
• Electric Vehicles: +40% price increase as motor and battery costs surge
• Defense Equipment: +35% procurement cost escalation
• Wind Energy Tariffs: +30% project cost inflation
• Smartphone Batteries: +25% component cost pass-through

4. INVESTMENT IMPLICATIONS
• BUY: Rare Earth Miners (ex-China), Battery Recyclers, Alt Magnet R&D, Defense
• HOLD: Software, Financial Services, Oil & Gas
• AVOID/EXIT: EV Manufacturers, Wind Turbine OEMs, Consumer Electronics

5. GEOGRAPHIC RISK ZONES
• CRITICAL: USA (88), Germany (90), Japan (85), South Korea (82)
• HIGH: France (78), UK (72), Canada (70)
• BENEFITING: China (10 — exporter control), Russia (20)

6. IMMEDIATE RECOMMENDATIONS
1. Fund closed-loop rare earth recycling partnerships to recover neodymium and dysprosium internally
2. Initiate offtake agreements with alternative extraction sites in Canada and Australia
3. Accelerate R&D into magnet-free motor designs (induction, switched reluctance) as long-term hedge

7. 30-DAY OUTLOOK
Rare earth spot prices are expected to increase 200–400% within 60 days as panic buying accelerates. Recovery requires 18–30 months to establish alternative processing capacity outside China.""",
}

RISK_TAKEAWAYS = {
    "Oil Price Shock (+35%)": [
        "⚠️ **Fuel Surcharge Cascade:** Expect fuel-related surcharges to rise 25–30% across all transport routes within 45 days — audit all supplier contracts immediately.",
        "⚠️ **Petrochemical Margin Collapse:** Feedstock costs at current oil prices will compress petrochemical operating margins to near-zero for Tier-2 manufacturers.",
        "⚠️ **Consumer Demand Destruction:** If fuel inflation exceeds 25%, expect 8–12% demand destruction in air travel and 5–7% in consumer discretionary spending within 60 days.",
    ],
    "Semiconductor Supply Disruption (-40%)": [
        "⚠️ **JIT Manufacturing Failure:** Just-In-Time automotive lines will halt within 45 days as safety stock depletes — production shutdowns across 3+ OEMs are imminent.",
        "⚠️ **Product Launch Delays:** Consumer electronics launches (smartphones, PCs, gaming) will be delayed 9–18 months, eroding $240B+ in planned Q4 revenue.",
        "⚠️ **Defense Readiness Risk:** Tactical communication and guidance system backlogs will expand 40%+ — government procurement offices must activate emergency allocation protocols.",
    ],
    "Rare Earth Export Restriction": [
        "⚠️ **EV Production Collapse:** Battery-grade neodymium and dysprosium shortages will cut global EV output by 30–40% within 6 months — OEM targets are unachievable.",
        "⚠️ **Wind Energy CapEx Inflation:** Offshore wind project costs will surge 30%+ as NdFeB permanent magnet generator prices spike — 2025 capacity targets will not be met.",
        "⚠️ **Defense Vulnerability Window:** A 24-month sourcing gap for rare earth alloys in F-35 and next-gen missile components creates a strategic national security risk.",
    ],
}

# ─────────────────────────────────────────────────────────────────
# 5. SIDEBAR
# ─────────────────────────────────────────────────────────────────
st.sidebar.markdown("""
<div style="text-align:center; padding:16px 0 8px 0;">
    <div style="font-size:2rem;">🌍</div>
    <div style="font-size:1.1rem; font-weight:800; color:#58a6ff; letter-spacing:-0.5px;">SHOCK CONTROL</div>
    <div style="font-size:0.78rem; color:#8b949e; margin-top:4px;">Configure Macroeconomic Stressors</div>
</div>
<hr style="border-color:#30363d; margin:12px 0;">
""", unsafe_allow_html=True)

shock_type = st.sidebar.selectbox(
    "Select Shock Type", 
    SHOCK_OPTS,
    format_func=lambda x: "Oil Price Shock (+35%) — Middle East Conflict"
)
intensity   = st.sidebar.slider("Shock Intensity %", 10, 100, 35, step=5)
run_sim     = st.sidebar.button("▶ Run Simulation", use_container_width=True)

st.sidebar.markdown(f"""
<div style="margin-top:20px; padding:12px; background:#161b22; border:1px solid #30363d; border-radius:10px;">
    <div style="font-size:0.72rem; color:#8b949e; text-transform:uppercase; letter-spacing:0.06em;">Active Scenario</div>
    <div style="font-size:0.9rem; font-weight:700; color:#f78166; margin-top:4px;">{shock_type}</div>
    <div style="font-size:0.78rem; color:#8b949e; margin-top:4px;">Intensity: <span style="color:#58a6ff; font-weight:600;">{intensity}%</span></div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# 6. HEADER
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:28px 0 8px 0; border-bottom:1px solid #21262d; margin-bottom:28px;">
    <h1 style="margin:0; font-size:2.2rem; font-weight:900; background:linear-gradient(135deg,#58a6ff,#79c0ff,#a5d6ff);
               -webkit-background-clip:text; -webkit-text-fill-color:transparent; letter-spacing:-1px;">
        🌍 Global Supply Chain Shock Intelligence Platform
    </h1>
    <p style="margin:8px 0 0 2px; color:#8b949e; font-size:1.05rem; font-weight:500; letter-spacing:0.02em;">
        Simulate. Analyze. Act Before the Damage.
    </p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# 7. TABS
# ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "⚡ Shock Simulator",
    "🗺️ Supply Chain Risk Map",
    "🛒 Consumer Impact",
    "📈 Investment Intelligence",
    "📋 Executive Summary",
])

scale = intensity / 35.0   # scaling factor relative to base 35%
sim   = SIM_DATA[shock_type]
cdata = CONSUMER_DATA[shock_type]
inv   = INVEST_DATA[shock_type]
mdata = MAP_DATA[shock_type]

# ═══════════════════════════════════════════════════════════════════
# TAB 1 — SHOCK SIMULATOR
# ═══════════════════════════════════════════════════════════════════
with tab1:
    st.markdown(f"<h3 style='color:#e6edf3; font-weight:700; margin-bottom:4px;'>Impact Analysis — {shock_type} @ {intensity}% Intensity</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; margin-bottom:20px;'>Sector-level revenue impact model scaled to current shock intensity.</p>", unsafe_allow_html=True)

    # ---- Metrics ----
    mv_ind, mv_avg, mv_rec = sim["metrics"]
    # Scale avg impact with intensity
    base_avg = float(mv_avg.replace("%",""))
    scaled_avg = f"{base_avg * scale:.1f}%"

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("🏭 Industries Affected", mv_ind)
    col_m2.metric("📉 Avg Revenue Impact %", scaled_avg, delta=f"{(base_avg*(scale-1)):.1f}% vs base")
    col_m3.metric("⏱️ Recovery Timeline", mv_rec)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ---- Bar chart ----
    df_ind = sim["industries"].copy()
    df_ind["Scaled Impact"] = (df_ind["Revenue Impact"] * scale).round(1)
    color_map = {"High": "#f85149", "Medium": "#d29922", "Low": "#3fb950"}

    df_sorted = df_ind.sort_values("Scaled Impact", ascending=True)
    fig_bar = px.bar(
        df_sorted,
        x="Scaled Impact", y="Industry", orientation="h",
        color="Risk Level", color_discrete_map=color_map,
        text="Scaled Impact",
        category_orders={"Risk Level": ["High","Medium","Low"]},
    )
    fig_bar.update_traces(
        texttemplate="%{text:.1f}%", textposition="outside",
        hovertemplate="<b>%{y}</b><br>Impact: %{x:.1f}%<extra></extra>"
    )
    fig_bar.update_xaxes(range=[df_sorted["Scaled Impact"].min() - 5, 0], ticksuffix="%", title="Revenue Impact %")
    fig_bar.update_yaxes(title="")
    apply_dark(fig_bar, 380, "Revenue Loss Profile By Industry")
    fig_bar.update_layout(legend=dict(orientation="h", y=1.08, x=0, title=None))
    st.plotly_chart(fig_bar, use_container_width=True)

    # ---- Data table ----
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    st.markdown("#### 📊 Simulation Data Table")
    df_show = df_ind[["Industry","Scaled Impact","Risk Level","Recovery Timeline"]].copy()
    df_show.columns = ["Industry","Revenue Impact (%)","Risk Level","Recovery Timeline"]
    st.dataframe(df_show, use_container_width=True, hide_index=True)

    # ---- Risky Suppliers ----
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown("### ⚠️ Which Suppliers Become Risky?")
    sup_cols = st.columns(3)
    for i, (title, desc) in enumerate(sim["suppliers"]):
        with sup_cols[i]:
            st.markdown(f"""
            <div style="background:#161b22; border:1px solid #f85149; border-radius:10px; padding:16px; height:100%;">
                <div style="font-size:0.95rem; font-weight:700; color:#f85149; margin-bottom:8px;">{title}</div>
                <div style="font-size:0.82rem; color:#8b949e; line-height:1.5;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    # ---- Country Exposure ----
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.markdown("### 🌏 Which Countries Are Most Affected?")
    st.dataframe(sim["countries"], use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 2 — SUPPLY CHAIN RISK MAP
# ═══════════════════════════════════════════════════════════════════
with tab2:
    st.markdown(f"<h3 style='color:#e6edf3; font-weight:700;'>{mdata['title']}</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; margin-bottom:16px;'>Country-level risk exposure. High score = high vulnerability. Green scores indicate net beneficiaries.</p>", unsafe_allow_html=True)

    df_map = mdata["countries"].copy()

    fig_map = px.choropleth(
        df_map,
        locations="Country",
        locationmode="country names",
        color="Risk Score",
        hover_name="Country",
        hover_data={"Risk Score": True, "Primary Dependency": True, "Most Affected Sector": True, "Est. GDP Impact %": True},
        color_continuous_scale=[
            [0.0, "#1a7f37"],   # green - benefiting
            [0.25, "#2ea043"],
            [0.4, "#e3b341"],   # yellow - medium
            [0.6, "#d29922"],
            [0.75, "#da3633"],  # red - high
            [1.0, "#8b0000"],   # dark red - critical
        ],
        range_color=[0, 100],
        labels={"Risk Score": "Risk Score"},
    )
    fig_map.update_geos(
        showframe=False, showcoastlines=True,
        projection_type="equirectangular",
        coastlinecolor="rgba(255,255,255,0.15)",
        showland=True, landcolor="#1c2128",
        showocean=True, oceancolor="#0d1117",
        showlakes=True, lakecolor="#0d1117",
        showcountries=True, countrycolor="rgba(255,255,255,0.1)",
    )
    fig_map.update_layout(
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        font=dict(family="Inter, sans-serif", color="#e6edf3"),
        height=550,
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(
            title="Risk Score", thickness=14, len=0.6,
            tickvals=[10, 50, 90],
            ticktext=["Low / Benefiting", "Medium Risk", "High Risk"],
            tickfont=dict(color="#e6edf3"),
            title_font=dict(color="#e6edf3"),
        )
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # ---- Detail table ----
    st.markdown("#### 📋 Country Risk Assessment Table")
    st.dataframe(df_map.sort_values("Risk Score", ascending=False), use_container_width=True, hide_index=True)

    # ---- Top-10 bar chart ----
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    df_top10 = df_map.sort_values("Risk Score", ascending=False).head(10).sort_values("Risk Score", ascending=True)
    colors_top10 = ["#f85149" if s >= 75 else "#d29922" if s >= 50 else "#3fb950" for s in df_top10["Risk Score"]]

    fig_top = go.Figure(go.Bar(
        x=df_top10["Risk Score"], y=df_top10["Country"],
        orientation="h",
        marker_color=colors_top10,
        text=df_top10["Risk Score"],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Risk Score: %{x}<extra></extra>",
    ))
    apply_dark(fig_top, 400, "🏆 Top 10 Most At-Risk Countries")
    fig_top.update_xaxes(range=[0, 110], title="Risk Score")
    fig_top.update_yaxes(title="")
    st.plotly_chart(fig_top, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 3 — CONSUMER IMPACT
# ═══════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("<h3 style='color:#e6edf3; font-weight:700;'>🛒 Downstream Consumer Price Inflation Projections</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; margin-bottom:20px;'>How the shock translates into retail price increases across consumer segments.</p>", unsafe_allow_html=True)

    scaled_hikes = [round(h * scale, 1) for h in cdata["hikes"]]
    avg_inflation = round(sum(scaled_hikes) / len(scaled_hikes), 1)

    col_cpi, col_box = st.columns([6, 4])

    with col_cpi:
        fig_cpi = px.bar(
            x=cdata["products"], y=scaled_hikes,
            text=[f"+{h}%" for h in scaled_hikes],
            color=scaled_hikes,
            color_continuous_scale=[[0, "#2ea043"], [0.4, "#e3b341"], [1.0, "#f85149"]],
        )
        fig_cpi.update_traces(
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Price Increase: +%{y:.1f}%<extra></extra>"
        )
        fig_cpi.update_yaxes(ticksuffix="%", title="Projected Price Increase %", range=[0, max(scaled_hikes) + 8])
        fig_cpi.update_xaxes(title="")
        apply_dark(fig_cpi, 380, "CPI Surge % By Consumer Product Group")
        fig_cpi.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_cpi, use_container_width=True)

    with col_box:
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; border-radius:12px; padding:24px; margin-top:10px;">
            <div style="font-size:0.75rem; color:#8b949e; text-transform:uppercase; letter-spacing:0.08em; font-weight:600;">
                Average Consumer Inflation Estimate
            </div>
            <div style="font-size:3.5rem; font-weight:900; color:#f85149; margin:12px 0; letter-spacing:-2px;">
                +{avg_inflation}%
            </div>
            <div style="font-size:0.85rem; color:#8b949e; line-height:1.6;">
                {cdata["summary"]}
            </div>
            <hr style="border-color:#30363d; margin:16px 0;">
            <div style="font-size:0.75rem; color:#8b949e; text-transform:uppercase; font-weight:600; letter-spacing:0.06em;">Hardest Hit Product</div>
            <div style="font-size:1.05rem; font-weight:700; color:#e6edf3; margin-top:6px;">
                {cdata["products"][scaled_hikes.index(max(scaled_hikes))]} &nbsp;
                <span style="color:#f85149;">+{max(scaled_hikes)}%</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ---- Week-by-week timeline ----
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    weeks = [f"Wk {i}" for i in range(1, 9)]
    tl = cdata["timeline"]
    fig_line = go.Figure()
    palette = ["#58a6ff","#f85149","#3fb950","#d29922"]
    for i, (cat, vals) in enumerate(tl.items()):
        scaled_vals = [round(v * scale, 1) for v in vals]
        fig_line.add_trace(go.Scatter(
            x=weeks, y=scaled_vals, name=cat, mode="lines+markers",
            line=dict(color=palette[i % 4], width=2.5),
            marker=dict(size=7, color=palette[i % 4]),
            hovertemplate=f"<b>{cat}</b><br>Week: %{{x}}<br>+%{{y:.1f}}%<extra></extra>"
        ))
    apply_dark(fig_line, 360, "📈 Price Impact Timeline — Week by Week")
    fig_line.update_yaxes(ticksuffix="%", title="Price Increase %")
    fig_line.update_xaxes(title="")
    fig_line.update_layout(legend=dict(orientation="h", y=-0.18, x=0))
    st.plotly_chart(fig_line, use_container_width=True)

    # ---- Who Gets Hit Hardest ----
    st.markdown("### 💔 Who Gets Hit Hardest?")
    hardest = pd.DataFrame({
        "Segment":               ["Low Income Households","Small Businesses","Farmers"],
        "Impact":                ["Fuel & food up 28% of monthly income","Logistics costs up 22%","Fertilizer costs up 28%"],
        "Severity":              ["🔴 Severe","🟠 High","🔴 Severe"],
        "Recommended Response":  ["Government subsidy schemes, food assistance","Fuel hedging, route consolidation","Subsidy programs, alternative suppliers"],
    })
    st.dataframe(hardest, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 4 — INVESTMENT INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("<h3 style='color:#e6edf3; font-weight:700;'>📈 Investment Vulnerability & Strategic Positioning</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; margin-bottom:20px;'>Equity sector positioning intelligence for the current shock scenario.</p>", unsafe_allow_html=True)

    # ---- BUY / HOLD / EXIT cards ----
    col_buy, col_hold, col_exit = st.columns(3)

    def render_invest_card(col, bg, border, title, items):
        bullets = "".join(f"<li style='margin:5px 0; color:#e6edf3; font-size:0.88rem;'>{it}</li>" for it in items)
        col.markdown(f"""
        <div style="background:{bg}; border:1px solid {border}; border-radius:12px; padding:20px; height:100%;">
            <div style="font-size:1rem; font-weight:800; color:{border}; margin-bottom:12px;">{title}</div>
            <ul style="margin:0; padding-left:18px; list-style-type:disc;">{bullets}</ul>
        </div>
        """, unsafe_allow_html=True)

    render_invest_card(col_buy,  "#0d2818", "#2ea043", "🟢 BUY Opportunities",        inv["buy"])
    render_invest_card(col_hold, "#2d2000", "#d29922", "🟡 HOLD Positions",            inv["hold"])
    render_invest_card(col_exit, "#2d0e0e", "#f85149", "🔴 HIGH RISK — Consider Exit", inv["exit"])

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    # ---- Equity valuation bar chart ----
    df_eq = inv["equity"].copy()
    df_eq["Scaled Impact"] = (df_eq["Impact %"] * scale).round(1)
    df_eq["color"] = df_eq["Scaled Impact"].apply(lambda x: "#3fb950" if x > 0 else "#f85149")
    df_eq_sorted = df_eq.sort_values("Scaled Impact")

    fig_eq = go.Figure(go.Bar(
        x=df_eq_sorted["Scaled Impact"],
        y=df_eq_sorted["Sector"],
        orientation="h",
        marker_color=df_eq_sorted["color"],
        text=[f"{v:+.1f}%" for v in df_eq_sorted["Scaled Impact"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Impact: %{x:+.1f}%<extra></extra>",
    ))
    apply_dark(fig_eq, 420, "Projected Equity Valuation Impact By Sector")
    fig_eq.update_xaxes(ticksuffix="%", title="Projected Valuation Change %")
    fig_eq.update_yaxes(title="")
    st.plotly_chart(fig_eq, use_container_width=True)

    # ---- Risk vs Opportunity scatter ----
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    df_mat = inv["matrix"].copy()
    df_mat["bubble_color"] = df_mat["Opportunity Score"].apply(lambda x: "#3fb950" if x > 50 else "#f85149")
    df_mat["bubble_size"]  = 20

    fig_scatter = go.Figure()
    for _, row in df_mat.iterrows():
        fig_scatter.add_trace(go.Scatter(
            x=[row["Risk Score"]], y=[row["Opportunity Score"]],
            mode="markers+text",
            text=[row["Sector"]],
            textposition="top center",
            textfont=dict(size=10, color="#e6edf3"),
            marker=dict(size=18, color=row["bubble_color"], opacity=0.85, line=dict(color="#30363d", width=1)),
            name=row["Sector"],
            hovertemplate=f"<b>{row['Sector']}</b><br>Risk: {row['Risk Score']}<br>Opportunity: {row['Opportunity Score']}<br>Action: {row['Recommended Action']}<extra></extra>",
        ))

    # Add quadrant lines
    fig_scatter.add_hline(y=50, line_color="#30363d", line_dash="dash", line_width=1)
    fig_scatter.add_vline(x=50, line_color="#30363d", line_dash="dash", line_width=1)

    apply_dark(fig_scatter, 440, "⚡ Risk vs Opportunity Matrix")
    fig_scatter.update_xaxes(range=[0, 105], title="Risk Score →", dtick=20)
    fig_scatter.update_yaxes(range=[0, 105], title="Opportunity Score →", dtick=20)
    fig_scatter.update_layout(showlegend=False)

    # Quadrant labels
    for txt, x, y in [("HIGH OPPORTUNITY\nLOW RISK", 10, 95), ("HIGH OPPORTUNITY\nHIGH RISK", 80, 95),
                       ("LOW OPPORTUNITY\nLOW RISK", 10, 5), ("LOW OPPORTUNITY\nHIGH RISK", 80, 5)]:
        fig_scatter.add_annotation(x=x, y=y, text=txt.replace("\n","<br>"), showarrow=False,
                                   font=dict(size=8, color="#484f58"), xanchor="left" if x < 50 else "right")
    st.plotly_chart(fig_scatter, use_container_width=True)

    # ---- Full matrix table ----
    st.markdown("#### 🗂️ Full Sector Intelligence Table")
    st.dataframe(df_mat[["Sector","Risk Score","Opportunity Score","Recommended Action","One-line Reason"]],
                 use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 5 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════
with tab5:
    st.markdown("<h3 style='color:#e6edf3; font-weight:700;'>📋 Executive Dashboard & Intelligence Briefing</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; margin-bottom:20px;'>Board-level supply chain resilience overview and AI-generated executive briefing.</p>", unsafe_allow_html=True)

    gauge_vals = {
        "Oil Price Shock (+35%)": 32,
        "Semiconductor Supply Disruption (-40%)": 28,
        "Rare Earth Export Restriction": 25,
    }
    resilience_val = gauge_vals[shock_type]

    col_gauge, col_takeaways = st.columns([1, 1])

    with col_gauge:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=resilience_val,
            delta={"reference": 60, "suffix": " vs healthy", "valueformat": ".0f"},
            title={"text": "Supply Chain Resilience Index", "font": {"size": 15, "family": "Inter, sans-serif", "color": "#8b949e"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#8b949e", "tickfont": {"color": "#8b949e"}},
                "bar": {"color": "#58a6ff", "thickness": 0.25},
                "bgcolor": "#161b22",
                "borderwidth": 1,
                "bordercolor": "#30363d",
                "steps": [
                    {"range": [0, 40],  "color": "rgba(248,81,73,0.15)"},
                    {"range": [40, 70], "color": "rgba(210,153,34,0.12)"},
                    {"range": [70, 100],"color": "rgba(63,185,80,0.12)"},
                ],
                "threshold": {"line": {"color": "#f85149", "width": 3}, "thickness": 0.8, "value": resilience_val},
            }
        ))
        fig_gauge.update_layout(
            paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
            font={"color": "#e6edf3", "family": "Inter, sans-serif"},
            height=300, margin=dict(l=30, r=30, t=40, b=10),
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

        if resilience_val < 40:
            st.markdown("""
            <div style="background:#2d0e0e; border:1px solid #f85149; border-radius:8px; padding:12px; text-align:center;">
                <span style="color:#f85149; font-weight:700; font-size:0.9rem;">🔴 CRITICAL — Supply chain resilience severely compromised. Immediate board action required.</span>
            </div>
            """, unsafe_allow_html=True)

    with col_takeaways:
        st.markdown("### ⚠️ Critical Risk Takeaways")
        for bullet in RISK_TAKEAWAYS[shock_type]:
            st.markdown(f"""
            <div style="background:#161b22; border-left:3px solid #f85149; border-radius:0 8px 8px 0;
                        padding:12px 16px; margin-bottom:10px;">
                <span style="font-size:0.88rem; color:#e6edf3; line-height:1.5;">{bullet}</span>
            </div>
            """, unsafe_allow_html=True)

    # ─── AI Executive Briefing ───────────────────────────────────
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.markdown("<hr style='border-color:#21262d;'>", unsafe_allow_html=True)
    st.markdown("<h4 style='color:#e6edf3; font-weight:700; margin-bottom:6px;'>🤖 AI-Powered Executive Briefing</h4>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8b949e; font-size:0.88rem; margin-bottom:16px;'>Click below to generate a formal CEO-level briefing using Gemini AI, tailored to the current shock scenario and intensity.</p>", unsafe_allow_html=True)

    if st.button("🤖 Generate AI Executive Briefing (Powered by Gemini)", use_container_width=False):
        todays_date = date.today().strftime("%B %d, %Y")
        report_text = ""

        with st.spinner("⏳ Generating your CEO briefing — please wait..."):
            try:
                GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
                payload = {
                    "contents": [{
                        "parts": [{
                            "text": (
                                f"Write a formal CEO executive briefing report for this scenario: "
                                f"{shock_type} has occurred at {intensity}% intensity. "
                                f"Structure it exactly as: "
                                f"EXECUTIVE BRIEFING — SUPPLY CHAIN SHOCK ALERT | "
                                f"Date: {todays_date} | "
                                f"Classification: URGENT — BOARD LEVEL | "
                                f"1. SITUATION SUMMARY (3 sentences) | "
                                f"2. INDUSTRIES MOST AFFECTED (bullet points with % impact) | "
                                f"3. CONSUMER IMPACT (bullet points with price increases) | "
                                f"4. INVESTMENT IMPLICATIONS (bullet points — buy, hold, avoid) | "
                                f"5. GEOGRAPHIC RISK ZONES (bullet points by country) | "
                                f"6. IMMEDIATE RECOMMENDATIONS (exactly 3 action points) | "
                                f"7. 30-DAY OUTLOOK (2 sentences). "
                                f"Use formal business language. Be specific with numbers and percentages."
                            )
                        }]
                    }]
                }
                response = requests.post(url, json=payload, timeout=30)
                result   = response.json()
                report_text = result["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                report_text = FALLBACK_REPORTS[shock_type].format(date=date.today().strftime("%B %d, %Y"), intensity=intensity)

        # Display report
        report_html = report_text.replace("\n", "<br>")
        st.markdown(f"""
        <div style="background:#161b22; border:1px solid #30363d; border-radius:12px; padding:28px;
                    font-family:'Courier New', Courier, monospace; font-size:0.82rem; color:#e6edf3;
                    line-height:1.7; margin-top:16px; white-space:pre-wrap;">
            {report_html}
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.download_button(
            label="📥 Download Executive Briefing (.txt)",
            data=report_text,
            file_name=f"executive_briefing_{shock_type.replace(' ','_').replace('(','').replace(')','').replace('%','pct')}_{intensity}pct.txt",
            mime="text/plain",
            use_container_width=False,
        )

    # ─── Key Performance Summary ────────────────────────────────
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.markdown("<hr style='border-color:#21262d;'>", unsafe_allow_html=True)
    st.markdown("### 📊 Quick Intelligence Summary")

    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.metric("Resilience Score",        f"{resilience_val}/100",   delta=f"{resilience_val-60} vs threshold")
    sc2.metric("Industries at High Risk", str(sum(1 for r in sim["industries"]["Risk Level"] if r == "High")))
    sc3.metric("Avg Consumer Inflation",  f"+{round(sum(cdata['hikes'])/len(cdata['hikes']),1)}%")
    sc4.metric("Shock Intensity",         f"{intensity}%",            delta=f"{intensity-35:+d}% vs base")
